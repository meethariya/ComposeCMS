import copy
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core.exceptions import NotFoundError, ValidationError
from app.core.validators import DYNAMIC_PLACEHOLDER_SEPARATOR, PLACEMENT_SORT_GAP
from app.features.placeholder.models import Placeholder

from .graphql import CreatePlacementInput, PlacementOrder, PlacementPosition, UpdatePlacementInput
from .models import Placement
from .repository import PlacementRepository

if TYPE_CHECKING:
    from app.features.items.models import Item
    from app.features.items.repository import ItemRepository
    from app.features.layout.repository import LayoutRepository
    from app.features.placeholder.repository import PlaceholderRepository
    from app.features.rendering.models import Rendering
    from app.features.rendering.repository import RenderingRepository
    from app.features.templates.repository import TemplateRepository


class PlacementUtil:
    def __init__(
        self,
        placement_repository: PlacementRepository,
        item_repository: ItemRepository,
        rendering_repository: RenderingRepository,
        placeholder_repository: PlaceholderRepository,
        layout_repository: LayoutRepository,
        template_repository: TemplateRepository,
    ) -> None:
        self.placement_repository = placement_repository
        self.item_repository = item_repository
        self.rendering_repository = rendering_repository
        self.placeholder_repository = placeholder_repository
        self.layout_repository = layout_repository
        self.template_repository = template_repository

    async def _validate_placeholder(self, placeholder_key: str, item: Item, rendering: Rendering):
        p_key, parent_placement_id = self.key_with_id(placeholder_key)

        placeholder = await self.placeholder_repository.get_by_key(
            p_key, selectinload(Placeholder.allowed_renderings)
        )
        if placeholder is None:
            raise NotFoundError("Placeholder not found", field=p_key)

        # validate the allowed renderings of the placeholder compared for new rendering
        allowed_rendering_ids = set(map(lambda ar: ar.id, placeholder.allowed_renderings))
        if len(allowed_rendering_ids) != 0 and rendering.id not in allowed_rendering_ids:
            raise ValidationError(
                f"Rendering: {rendering.component_name} is not allowed in "
                f"Placeholder: {placeholder.key}"
            )

        if parent_placement_id is None:
            # p_key is of the item's layout
            layout = await self.template_repository.get_effective_layout(item.template_id)
            if layout is None:
                raise ValidationError(f"Item: {item.node.display_name} does not have a layout.")
            layout_placeholder_keys = set(map(lambda p: p.key, layout.placeholders))
            if p_key not in layout_placeholder_keys:
                raise ValidationError(
                    f"Placeholder: {p_key} is not part of the "
                    f"{item.node.display_name}'s layout: {layout.node.display_name}."
                )
        else:
            # p_key is dynamic rendering placeholder

            # check the existence of the parent placement
            parent_placement = await self.placement_repository.get_by_id(
                parent_placement_id, selectinload(Placement.rendering)
            )
            if parent_placement is None:
                raise ValidationError("Parent rendering not authored in the presentation")

            if parent_placement.item_id != item.id:
                raise ValidationError("Parent rendering is not authored on the same item.")

            # verify the parent's rendering's placeholder with input
            parent_placeholder = await self.rendering_repository.placeholder_by_id_and_rendering_id(
                placeholder.id, parent_placement.rendering_id
            )
            if parent_placeholder is None:
                raise ValidationError(
                    f"Placeholder: {placeholder.key} does not belong to Rendering: "
                    f"{parent_placement.rendering.component_name}."
                )

        return placeholder_key

    async def _validate_datasource(
        self, datasource_id: UUID | None, rendering: Rendering
    ) -> Item | None:
        if datasource_id is None and rendering.datasource_template_id is None:
            return None

        if datasource_id is None and rendering.datasource_template_id is not None:
            raise ValidationError(f"Rendering: {rendering.component_name} requires a datasource.")

        if datasource_id is not None and rendering.datasource_template_id is None:
            raise ValidationError(
                "No datasource template has been set for the rendering: "
                f"{rendering.component_name}.",
                field=f"{datasource_id}",
            )

        if datasource_id is not None and rendering.datasource_template_id is not None:
            datasource = await self.item_repository.get_by_id(datasource_id)
            if datasource is None:
                datasource = await self.item_repository.get_by_node_id(datasource_id)
                if datasource is None:
                    raise NotFoundError("Datasource not found", field=f"{datasource_id}")

            # validate rendering's DS template ID and datasource template ID
            if not await self.template_repository.is_inherited(
                datasource.template_id, rendering.datasource_template_id
            ):
                raise ValidationError(
                    f"Datasource {datasource.node.display_name} is not valid "
                    f"for the rendering {rendering.component_name}."
                )

            return datasource

    async def _validate_rendering(self, rendering_id: UUID) -> Rendering:
        rendering = await self.rendering_repository.get_by_id(rendering_id)
        if rendering is None:
            rendering = await self.rendering_repository.get_by_node_id(rendering_id)
            if rendering is None:
                raise NotFoundError("Rendering not found", field="Rendering")

        return rendering

    async def validate_item(self, item_id: UUID) -> Item:
        item = await self.item_repository.get_by_id(item_id)
        if item is None:
            item = await self.item_repository.get_by_node_id(item_id)
            if item is None:
                raise NotFoundError("Item not found", field="Item")
        return item

    async def _calculate_sort_order(
        self,
        order_position: PlacementOrder,
        item: Item,
        placeholder_key: str,
        placement_id: UUID | None = None,
    ) -> int:
        if order_position.position == PlacementPosition.AFTER:
            if order_position.anchor_placement is None or order_position.anchor_placement is UNSET:
                raise ValidationError(
                    "Invalid input. Anchor placement ID is required for positional insert."
                )

            if placement_id is not None and placement_id == order_position.anchor_placement:
                raise ValidationError(
                    "Invalid input. Anchor placement ID cannot be same as the placement to be moved"
                )

            anchor_placement = await self.placement_repository.get_by_id(
                order_position.anchor_placement
            )

            if anchor_placement is None:
                raise NotFoundError(
                    "Anchor placement not found.", field=f"{order_position.anchor_placement}"
                )
            if anchor_placement.item_id != item.id:
                raise ValidationError("Anchor placement does not belong to the same presentation")
            if anchor_placement.placeholder_key != placeholder_key:
                raise ValidationError("Anchor placement does not belong to the same placeholder")

            next_placement = await self.placement_repository.get_first_after_sort_order(
                item.id, placeholder_key, anchor_placement.sort_order
            )

            if next_placement is None:
                # insert at last
                current_max = anchor_placement.sort_order
                next_sort_order = ((current_max // PLACEMENT_SORT_GAP) + 1) * PLACEMENT_SORT_GAP
                return next_sort_order

            if placement_id is not None and next_placement.id == placement_id:
                return next_placement.sort_order

            if (next_placement.sort_order - anchor_placement.sort_order) <= 1:
                # rearrange all placements in the group and recall this function.
                all_placements = await self.placement_repository.rebalance(item.id, placeholder_key)
                anchor_placement_index = next(
                    (
                        i
                        for i, p in enumerate(all_placements)
                        if p.id == order_position.anchor_placement
                    ),
                    None,
                )

                if anchor_placement_index is None:
                    raise NotFoundError(
                        "Anchor placement not found.", field=f"{order_position.anchor_placement}"
                    )

                anchor_placement = all_placements[anchor_placement_index]
                next_placement = all_placements[
                    anchor_placement_index + 1
                ]  # won't throw index out of range, since we know next exists

            return (anchor_placement.sort_order + next_placement.sort_order) // 2

        elif order_position.position == PlacementPosition.FIRST:
            first_placement = await self.placement_repository.get_by_item_id_and_key(
                item.id, placeholder_key, False
            )

            if first_placement is None:
                return PLACEMENT_SORT_GAP

            if placement_id is not None and first_placement.id == placement_id:
                return first_placement.sort_order

            current_min = first_placement.sort_order
            if current_min <= 1:
                # rearrange all placements in the group and recall this function.
                await self.placement_repository.rebalance(item.id, placeholder_key)

                return PLACEMENT_SORT_GAP // 2
            else:
                return current_min // 2
        else:
            last_placement = await self.placement_repository.get_by_item_id_and_key(
                item.id, placeholder_key, True
            )

            if last_placement is None:
                return PLACEMENT_SORT_GAP

            if placement_id is not None and last_placement.id == placement_id:
                return last_placement.sort_order

            next_sort_order = (
                (last_placement.sort_order // PLACEMENT_SORT_GAP) + 1
            ) * PLACEMENT_SORT_GAP
            return next_sort_order

    async def create(self, input: CreatePlacementInput) -> Placement:

        item = await self.validate_item(input.item_id)
        item_id = item.id

        rendering = await self._validate_rendering(input.rendering_id)
        rendering_id = rendering.id

        placeholder_key = await self._validate_placeholder(input.placeholder_key, item, rendering)

        datasource_id = input.datasource_id if input.datasource_id is not UNSET else None
        datasource = await self._validate_datasource(datasource_id, rendering)
        datasource_id = datasource.id if datasource else None

        sort_order = await self._calculate_sort_order(input.order, item, placeholder_key)

        placement = Placement(
            item_id=item_id,
            rendering_id=rendering_id,
            placeholder_key=placeholder_key,
            datasource_id=datasource_id,
            sort_order=sort_order,
        )

        placement = await self.placement_repository.create(placement)

        return placement

    async def update(self, id: UUID, input: UpdatePlacementInput) -> Placement:
        placement = await self.placement_repository.get_by_id(
            id, selectinload(Placement.rendering), selectinload(Placement.item)
        )
        if placement is None:
            raise NotFoundError("Placement not found", field=f"{id}")

        item_changed = input.item_id is not UNSET and input.item_id is not None
        rendering_changed = input.rendering_id is not UNSET and input.rendering_id is not None
        placeholder_changed = (
            input.placeholder_key is not UNSET and input.placeholder_key is not None
        )
        sort_order_changed = input.order is not UNSET and input.order is not None

        if item_changed and (not placeholder_changed or not sort_order_changed):
            raise ValidationError("Placeholder key and order is required, when changing item")

        if placeholder_changed and not sort_order_changed:
            raise ValidationError("Order is required, when changing placeholder.")

        item = placement.item
        if input.item_id is not UNSET and input.item_id is not None:
            item = await self.validate_item(input.item_id)

        rendering = placement.rendering
        if input.rendering_id is not UNSET and input.rendering_id is not None:
            rendering = await self._validate_rendering(input.rendering_id)

        placeholder_key = placement.placeholder_key
        if input.placeholder_key is not UNSET and input.placeholder_key is not None:
            placeholder_key = input.placeholder_key
        if item_changed or rendering_changed or placeholder_changed:
            placeholder_key = await self._validate_placeholder(placeholder_key, item, rendering)

        datasource_id = (
            input.datasource_id if input.datasource_id is not UNSET else placement.datasource_id
        )
        datasource = None
        if input.datasource_id is not UNSET or rendering_changed:
            datasource = await self._validate_datasource(datasource_id, rendering)

        sort_order = placement.sort_order
        if item_changed or placeholder_changed or sort_order_changed:
            if input.order is UNSET or input.order is None:
                raise ValidationError("Order is required, when changing item or placeholder")
            sort_order = await self._calculate_sort_order(
                input.order, item, placeholder_key, placement.id
            )

        placement.item_id = item.id
        placement.rendering_id = rendering.id
        placement.placeholder_key = placeholder_key
        placement.datasource_id = datasource.id if datasource else datasource_id
        placement.sort_order = sort_order

        placement = await self.placement_repository.update(placement)

        return placement

    async def copy(
        self, id: UUID, placeholder_key: str, item_id: UUID, order: PlacementOrder
    ) -> Placement:
        original_placement = await self.placement_repository.get_by_id(
            id, selectinload(Placement.rendering)
        )
        if original_placement is None:
            raise NotFoundError("Placement not found", field=f"{id}")

        item = await self.validate_item(item_id)
        item_id = item.id

        placeholder_key = await self._validate_placeholder(
            placeholder_key, item, original_placement.rendering
        )

        sort_order = await self._calculate_sort_order(order, item, placeholder_key)

        placement = Placement(
            item_id=item_id,
            rendering_id=original_placement.rendering_id,
            placeholder_key=placeholder_key,
            datasource_id=original_placement.datasource_id,
            sort_order=sort_order,
            params=copy.deepcopy(original_placement.params),
        )

        placement = await self.placement_repository.create(placement)

        return placement

    @staticmethod
    def is_dynamic_placeholder(key: str) -> bool:
        if DYNAMIC_PLACEHOLDER_SEPARATOR not in key:
            return False

        try:
            _, uuid_part = key.split(
                DYNAMIC_PLACEHOLDER_SEPARATOR,
                maxsplit=1,
            )

            UUID(uuid_part)
            return True
        except ValueError:
            return False

    @staticmethod
    def base_placeholder_key(key: str) -> str:
        if not PlacementUtil.is_dynamic_placeholder(key):
            return key

        return key.split(
            DYNAMIC_PLACEHOLDER_SEPARATOR,
            maxsplit=1,
        )[0]

    @staticmethod
    def key_with_id(key: str) -> tuple[str, UUID | None]:
        if not PlacementUtil.is_dynamic_placeholder(key):
            return key, None

        try:
            key, uuid_part = key.split(
                DYNAMIC_PLACEHOLDER_SEPARATOR,
                maxsplit=1,
            )

            id = UUID(uuid_part)
            return key, id
        except ValueError as err:
            raise ValidationError("Invalid placeholder key") from err

    @staticmethod
    def build_dynamic_placeholder_key(key: str, id: UUID) -> str:
        return f"{key}{DYNAMIC_PLACEHOLDER_SEPARATOR}{id}"

    @staticmethod
    def extract_dynamic_placeholder_id(key: str) -> UUID | None:
        if not PlacementUtil.is_dynamic_placeholder(key):
            return None

        uuid = key.split(DYNAMIC_PLACEHOLDER_SEPARATOR, maxsplit=1)[1]

        try:
            uuid = UUID(uuid)
            return uuid
        except ValueError:
            return None
