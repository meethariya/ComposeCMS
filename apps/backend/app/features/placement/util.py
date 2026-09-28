import copy
from typing import TYPE_CHECKING, Tuple
from uuid import UUID
from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core.validators import DYNAMIC_PLACEHOLDER_SEPARATOR
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.features.placeholder.models import Placeholder
from app.features.templates.models import Template

from .repository import PlacementRepository
from .graphql import CreatePlacementInput, UpdatePlacementInput
from .models import Placement

if TYPE_CHECKING:
    from app.features.items.models import Item
    from app.features.items.repository import ItemRepository
    from app.features.rendering.models import Rendering
    from app.features.rendering.repository import RenderingRepository
    from app.features.placeholder.repository import PlaceholderRepository
    from app.features.layout.repository import LayoutRepository
    from app.features.templates.repository import TemplateRepository

class PlacementUtil:

    def __init__(
            self,
            placement_repository: PlacementRepository,
            item_repository: ItemRepository,
            rendering_repository: RenderingRepository,
            placeholder_repository: PlaceholderRepository,
            layout_repository: LayoutRepository,
            template_repository: TemplateRepository
        ) -> None:
        self.placement_repository = placement_repository
        self.item_repository = item_repository
        self.rendering_repository = rendering_repository
        self.placeholder_repository = placeholder_repository
        self.layout_repository = layout_repository
        self.template_repository = template_repository

    async def _validate_placeholder(self, placeholder_key: str, item: "Item", rendering: "Rendering"):
        p_key, parent_placement_id = self.key_with_id(placeholder_key)

        placeholder = await self.placeholder_repository.get_by_key(p_key, selectinload(Placeholder.allowed_renderings))
        if placeholder is None:
            raise NotFoundError("Placeholder not found", field=p_key)

        # validate the allowed renderings of the placeholder compared for new rendering
        allowed_rendering_ids = set(map(lambda ar: ar.id, placeholder.allowed_renderings))
        if len(allowed_rendering_ids) != 0 and rendering.id not in allowed_rendering_ids:
            raise ValidationError(f"Rendering: {rendering.component_name} is not allowed in Placeholder: {placeholder.key}")

        if parent_placement_id is None:
            # p_key is of the item's layout
            layout = await self.template_repository.get_effective_layout(item.template_id)
            if layout is None:
                raise ValidationError(f"Item: {item.node.display_name} does not have a layout.")
            layout_placeholder_keys = set(map(lambda p: p.key, layout.placeholders))
            if p_key not in layout_placeholder_keys:
                raise ValidationError(f"Placeholder: {p_key} is not part of the {item.node.display_name}'s layout: {layout.node.display_name}.")
        else:
            # p_key is dynamic rendering placeholder

            # check the existence of the parent placement
            parent_placement = await self.placement_repository.get_by_id(parent_placement_id, selectinload(Placement.rendering))
            if parent_placement is None:
                raise ValidationError("Parent rendering not authored in the presentation")

            if parent_placement.item_id != item.id:
                raise ValidationError("Parent rendering is not authored on the same item.")

            # verify the parent's rendering's placeholder with input
            parent_placeholder = (
                await self.rendering_repository.placeholder_by_id_and_rendering_id(placeholder.id, parent_placement.rendering_id)
            )
            if parent_placeholder is None:
                raise ValidationError(f"Placeholder: {placeholder.key} does not belong to Rendering: {parent_placement.rendering.component_name}.")

        return placeholder_key

    async def _validate_datasource(self, datasource_id: UUID | None, rendering: "Rendering") -> Item | None:
        if datasource_id is None and rendering.datasource_template_id is None:
            return None

        if datasource_id is None and rendering.datasource_template_id is not None:
            raise ValidationError(f"Rendering: {rendering.component_name} requires a datasource.")

        if datasource_id is not None and rendering.datasource_template_id is None:
            raise ValidationError(f"No datasource template has been set for the rendering: {rendering.component_name}.")

        if datasource_id is not None and rendering.datasource_template_id is not None:
            datasource = await self.item_repository.get_by_id(datasource_id)
            if datasource is None:
                datasource = await self.item_repository.get_by_node_id(datasource_id)
                if datasource is None:
                    raise NotFoundError("Datasource not found", field=datasource_id)

            # validate rendering's DS template ID and datasource template ID
            if not await self.template_repository.is_inherited(datasource.template_id, rendering.datasource_template_id):
                raise ValidationError(f"Datasource {datasource.node.display_name} is not valid for the rendering {rendering.component_name}.")

            return datasource

    async def _validate_rendering(self, rendering_id: UUID) -> "Rendering":
        rendering = await self.rendering_repository.get_by_id(rendering_id)
        if rendering is None:
            rendering = await self.rendering_repository.get_by_node_id(rendering_id)
            if rendering is None:
                raise NotFoundError("Rendering not found", field="Rendering")

        return rendering

    async def validate_item(self, item_id: UUID) -> "Item":
        item = await self.item_repository.get_by_id(item_id)
        if item is None:
            item = await self.item_repository.get_by_node_id(item_id)
            if item is None:
                raise NotFoundError("Item not found", field="Item")
        return item

    async def _validate_sort_order(self, sort_order: int, item: Item, placeholder_key: str, exclude_placement_id: UUID | None = None):
        existing_placement = await (
            self
            .placement_repository
            .get_by_item_id_and_key_and_sort(
                item.id,
                placeholder_key,
                sort_order
            )
        )
        if (existing_placement is not None) and ((exclude_placement_id is None) or (exclude_placement_id != existing_placement.id)):
            raise ConflictError(f"A Rendering already exists on {item.node.display_name} in {self.base_placeholder_key(placeholder_key)} at {sort_order}.")

        return sort_order

    async def create(self, input: CreatePlacementInput) -> Placement:

        item = await self.validate_item(input.item_id)
        item_id = item.id

        rendering = await self._validate_rendering(input.rendering_id)
        rendering_id = rendering.id

        placeholder_key = await self._validate_placeholder(input.placeholder_key, item, rendering)

        datasource = await self._validate_datasource(input.datasource_id, rendering)
        datasource_id = datasource.id if datasource else None

        sort_order = await self._validate_sort_order(input.sort_order, item, placeholder_key)

        placement = Placement(
            item_id=item_id,
            rendering_id = rendering_id,
            placeholder_key = placeholder_key,
            datasource_id = datasource_id,
            sort_order = sort_order
        )

        placement = await self.placement_repository.create(placement)

        return placement

    async def update(self, id: UUID, input: UpdatePlacementInput) -> Placement:
        placement = await self.placement_repository.get_by_id(
            id,
            selectinload(Placement.rendering),
            selectinload(Placement.item)
        )
        if placement is None:
            raise NotFoundError("Placement not found", field=id)

        item_changed = input.item_id is not UNSET and input.item_id is not None
        rendering_changed = input.rendering_id is not UNSET and input.rendering_id is not None
        placeholder_changed = input.placeholder_key is not UNSET and input.placeholder_key is not None
        sort_order_changed = input.sort_order is not UNSET and input.sort_order is not None

        item = placement.item
        if input.item_id is not UNSET and input.item_id is not None:
            item = await self.validate_item(input.item_id)
            placement.item_id = item.id

        rendering = placement.rendering
        if input.rendering_id is not UNSET and input.rendering_id is not None:
            rendering = await self._validate_rendering(input.rendering_id)
            placement.rendering_id = rendering.id

        placeholder_key = placement.placeholder_key
        if input.placeholder_key is not UNSET and input.placeholder_key is not None:
            placeholder_key = input.placeholder_key
        if item_changed or rendering_changed or placeholder_changed:
            placeholder_key = await self._validate_placeholder(placeholder_key, item, rendering)
            placement.placeholder_key = placeholder_key

        datasource_id = input.datasource_id if input.datasource_id is not UNSET else placement.datasource_id
        if input.datasource_id is not UNSET or rendering_changed:
            datasource = await self._validate_datasource(datasource_id, rendering)
            placement.datasource_id = datasource.id if datasource else None

        sort_order = placement.sort_order
        if input.sort_order is not UNSET and input.sort_order is not None:
            sort_order = input.sort_order
        if item_changed or placeholder_changed or sort_order_changed:
            sort_order = await self._validate_sort_order(sort_order, item, placeholder_key, placement.id)
            placement.sort_order = sort_order

        placement = await self.placement_repository.update(placement)

        return placement

    async def copy(self, id: UUID, placeholder_key: str, item_id: UUID) -> Placement:
        original_placement = await self.placement_repository.get_by_id(id, selectinload(Placement.rendering))
        if original_placement is None:
            raise NotFoundError("Placement not found", field=id)

        item = await self.validate_item(item_id)
        item_id = item.id

        placeholder_key = await self._validate_placeholder(placeholder_key, item, original_placement.rendering)

        sort_order = await self._validate_sort_order(original_placement.sort_order, item, placeholder_key)

        placement = Placement(
            item_id=item_id,
            rendering_id = original_placement.rendering_id,
            placeholder_key = placeholder_key,
            datasource_id = original_placement.datasource_id,
            sort_order = sort_order,
            params=copy.deepcopy(original_placement.params)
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
    def key_with_id(key: str) -> Tuple[str, UUID | None]:
        if not PlacementUtil.is_dynamic_placeholder(key):
            return key, None

        try:
            key, uuid_part = key.split(
                DYNAMIC_PLACEHOLDER_SEPARATOR,
                maxsplit=1,
            )

            id = UUID(uuid_part)
            return key, id
        except ValueError:
            raise ValidationError("Invalid placeholder key")

    @staticmethod
    def build_dynamic_placeholder_key(key: str, id: UUID) -> str:
        return f"{key}{DYNAMIC_PLACEHOLDER_SEPARATOR}{id}"

    @staticmethod
    def extract_dynamic_placeholder_id(key: str) -> UUID | None:
        if not PlacementUtil.is_dynamic_placeholder(key):
            return None

        uuid = key.split(
            DYNAMIC_PLACEHOLDER_SEPARATOR,
            maxsplit=1
        )[1]

        try:
            uuid = UUID(uuid)
            return uuid
        except ValueError:
            return None
