from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import joinedload

from app.core.exceptions import NotFoundError
from app.features.placeholder.models import Placeholder
from app.features.placement.models import Placement
from app.features.placement.util import PlacementUtil
from app.features.rendering.models import Rendering

from .models import (
    PresentationModel,
    PresentationPlaceholderModel,
    PresentationPlacementDatasourceModel,
    PresentationPlacementModel,
    PresentationRenderingModel,
)

if TYPE_CHECKING:
    from app.features.items.util import ItemUtil
    from app.features.placement.repository import PlacementRepository


class PresentationService:
    def __init__(self, item_util: ItemUtil, placement_repository: PlacementRepository) -> None:
        self.item_util = item_util
        self.placement_repository = placement_repository

    async def _build_placements(
        self, item_id: UUID, placements: list[Placement]
    ) -> list[PresentationPlacementModel]:
        presentation_placements: list[PresentationPlacementModel] = []

        for placement in placements:
            presentation_placement = PresentationPlacementModel(
                id=placement.id,
                params=placement.params,
                placeholders=[],
                rendering=PresentationRenderingModel(
                    id=placement.rendering_id,
                    node_id=placement.rendering.node_id,
                    component_name=placement.rendering.component_name,
                    datasource_template_id=placement.rendering.datasource_template_id,
                    parameters_template_id=placement.rendering.parameters_template_id,
                ),
                datasource=PresentationPlacementDatasourceModel(
                    id=placement.datasource.id,
                    node_id=placement.datasource.node_id,
                    display_name=placement.datasource.node.display_name,
                    path=placement.datasource.node.path,
                )
                if placement.datasource
                else None,
            )

            for child_placeholder in placement.rendering.placeholders:
                dynamic_key = PlacementUtil.build_dynamic_placeholder_key(
                    child_placeholder.key, placement.id
                )
                dynamic_placements = await self.placement_repository.get_all_by_item_id_and_key(
                    item_id,
                    dynamic_key,
                    joinedload(Placement.datasource),
                    joinedload(Placement.rendering).joinedload(Rendering.placeholders),
                )
                presentation_placement.placeholders.append(
                    PresentationPlaceholderModel(
                        id=child_placeholder.id,
                        key=dynamic_key,
                        placements=await self._build_placements(item_id, dynamic_placements),
                    )
                )

            presentation_placements.append(presentation_placement)

        return presentation_placements

    async def _build_placeholders(
        self, item_id: UUID, placeholders: list[Placeholder]
    ) -> list[PresentationPlaceholderModel]:
        presentation_placeholders: list[PresentationPlaceholderModel] = []

        for placeholder in placeholders:
            placements = await self.placement_repository.get_all_by_item_id_and_key(
                item_id,
                placeholder.key,
                joinedload(Placement.datasource),
                joinedload(Placement.rendering).joinedload(Rendering.placeholders),
            )
            presentation_placeholder = PresentationPlaceholderModel(
                id=placeholder.id,
                key=placeholder.key,
                placements=await self._build_placements(item_id, placements),
            )

            presentation_placeholders.append(presentation_placeholder)

        return presentation_placeholders

    async def get_by_item_id(self, item_id: UUID) -> PresentationModel | None:
        item = await self.item_util.item_repository.get_by_id(item_id)
        if item is None:
            raise NotFoundError("Item not found", field=f"{item_id}")

        layout = await self.item_util.get_effective_layout(item.template_id)
        if layout is None:
            return None

        presentation = PresentationModel(
            placeholders=await self._build_placeholders(item_id, layout.placeholders),
        )
        return presentation
