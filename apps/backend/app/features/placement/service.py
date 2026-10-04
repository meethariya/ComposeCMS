from uuid import UUID

from .graphql import CopyPlacementInput, CreatePlacementInput, PlacementType, UpdatePlacementInput
from .mapper import placement_model_to_type
from .repository import PlacementRepository
from .util import PlacementUtil


class PlacementService:
    def __init__(
        self, placement_repository: PlacementRepository, placement_util: PlacementUtil
    ) -> None:
        self.placement_repository = placement_repository
        self.placement_util = placement_util

    async def create(self, input: CreatePlacementInput) -> PlacementType:
        placement = await self.placement_util.create(input)
        await self.placement_repository.db.commit()
        return placement_model_to_type(placement)

    async def get_by_id(self, id: UUID) -> PlacementType | None:
        placement = await self.placement_repository.get_by_id(id)
        if placement is None:
            return None
        return placement_model_to_type(placement)

    async def get_by_item_id(self, item_id: UUID) -> list[PlacementType]:
        placements = await self.placement_repository.get_by_item_id(item_id)

        return [placement_model_to_type(placement) for placement in placements]

    async def get_by_item_id_and_placeholder(
        self, item_id: UUID, placeholder_key: str
    ) -> list[PlacementType]:
        placements = await self.placement_repository.get_all_by_item_id_and_key(
            item_id, placeholder_key
        )

        return [placement_model_to_type(placement) for placement in placements]

    async def update(self, id: UUID, input: UpdatePlacementInput) -> PlacementType:
        placement = await self.placement_util.update(id, input)
        await self.placement_repository.db.commit()
        return placement_model_to_type(placement)

    async def copy(self, id: UUID, input: CopyPlacementInput) -> PlacementType:
        placement = await self.placement_util.copy(
            id, input.placeholder_key, input.item_id, input.order
        )
        await self.placement_repository.db.commit()
        return placement_model_to_type(placement)

    async def delete(self, id: UUID) -> bool:
        placement = await self.placement_repository.get_by_id(id)
        if placement is None:
            return False
        await self.placement_repository.delete(placement)

        await self.placement_repository.db.commit()
        return True
