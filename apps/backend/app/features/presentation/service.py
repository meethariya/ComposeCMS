from typing import TYPE_CHECKING
from uuid import UUID
from sqlalchemy.orm import joinedload

from app.core.exceptions import NotFoundError
from app.features.nodes.mapper import model_to_schema
from app.features.placement.models import Placement
from app.features.rendering.models import Rendering
from app.features.items.mapper import item_to_schema
from app.features.placement.util import PlacementUtil

from .graphql import Presentation, PresentationContext, PresentationPlaceholder, PresentationRendering, PresentationRoute

if TYPE_CHECKING:
    from app.features.items.util import ItemUtil
    from app.features.placement.repository import PlacementRepository

class PresentationService:
    def __init__(
        self,
        item_util: "ItemUtil",
        placement_repository: "PlacementRepository"
    ) -> None:
        self.item_util = item_util
        self.placement_repository = placement_repository

    async def _build_renderings(
        self,
        item_id: UUID,
        placements: list[Placement]
    ) -> list[PresentationRendering]:
        renderings: list[PresentationRendering] = []

        for placement in placements:
            rendering = PresentationRendering(
                id=placement.id,
                component_name=placement.rendering.component_name,
                datasource=item_to_schema(placement.datasource, False) if placement.datasource else None,
                params=placement.params,
                placeholders=[]
            )

            for child_placeholder in placement.rendering.placeholders:
                dynamic_key = PlacementUtil.build_dynamic_placeholder_key(
                    child_placeholder.key,
                    placement.id
                )
                dynamic_placements = await self.placement_repository.get_all_by_item_id_and_key(
                    item_id,
                    dynamic_key,
                    joinedload(Placement.datasource),
                    joinedload(Placement.rendering)
                    .joinedload(Rendering.placeholders)
                )
                rendering.placeholders.append(PresentationPlaceholder(
                    id=child_placeholder.id,
                    key=child_placeholder.key,
                    renderings=await self._build_renderings(item_id, dynamic_placements)
                ))

            renderings.append(rendering)

        return renderings

    async def get_by_item_id(self, item_id: UUID) -> Presentation | None:
        item = await self.item_util.item_repository.get_by_id(item_id)
        if item is None:
            raise NotFoundError("Item not found", field=f"{item_id}")

        layout = await self.item_util.get_effective_layout(item.template_id)
        if layout is None:
            return None


        item_groups = await self.item_util.get_effective_field_groups(item.id)

        context = PresentationContext(
            id=item.id,
            groups=item_groups,
            node=model_to_schema(item.node)
        )

        route = PresentationRoute(
            id=item.id,
            display_name=item.node.display_name,
            name=item.node.name,
            path=item.node.path
        )

        placeholders: list["PresentationPlaceholder"] = []

        for placeholder in layout.placeholders:
            placements = (
                await self
                    .placement_repository
                    .get_all_by_item_id_and_key(
                        item_id,
                        placeholder.key,
                        joinedload(Placement.datasource),
                        joinedload(Placement.rendering)
                        .joinedload(Rendering.placeholders)
                    )
            )
            presentation_placeholder = PresentationPlaceholder(
                id = placeholder.id,
                key = placeholder.key,
                renderings = await self._build_renderings(item_id, placements)
            )

            placeholders.append(presentation_placeholder)

        return Presentation(
            route=route,
            context=context,
            placeholders=placeholders
        )

