
from uuid import UUID

from .repository import PlacementRepository
from .util import PlacementUtil
from .graphql import CreatePlacementInput, PlacementType, UpdatePlacementInput
from .mapper import placement_model_to_type

class PlacementService:
    def __init__(
            self,
            placement_repository: PlacementRepository,
            placement_util: PlacementUtil
        ) -> None:
        self.placement_repository = placement_repository
        self.placement_util = placement_util

    async def create(self, input: CreatePlacementInput) -> PlacementType:
        placement = await self.placement_util.create(input)
        await self.placement_repository.db.commit()
        return placement_model_to_type(placement)

    async def get_by_id(self, id: UUID) ->PlacementType | None:
        placement = await self.placement_repository.get_by_id(id)
        if placement is None:
            return None
        return placement_model_to_type(placement)

    async def get_by_item_id(self, item_id: UUID) -> list[PlacementType]:
        placements = await self.placement_repository.get_by_item_id(item_id)

        return [placement_model_to_type(placement) for placement in placements]

    async def update(self, id: UUID, input: UpdatePlacementInput) -> PlacementType:
        placement = await self.placement_util.update(id, input)
        await self.placement_repository.db.commit()
        return placement_model_to_type(placement)

    async def copy(self, id: UUID, placeholder_key: str, item_id: UUID) -> PlacementType:
        placement = await self.placement_util.copy(id, placeholder_key, item_id)
        await self.placement_repository.db.commit()
        return placement_model_to_type(placement)

    async def delete(self, id: UUID) -> bool:
        placement = await self.placement_repository.get_by_id(id)
        if placement is None:
            return False
        await self.placement_repository.delete(placement)

        await self.placement_repository.db.commit()
        return True

