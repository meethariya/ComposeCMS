from uuid import UUID

from app.features.publisher.util import (
    generate_page_data,
    item_datasource_to_graphql,
    iter_page_components,
)

from .graphql import Page
from .models import PublishedPage
from .repository import PublishedItemRepository, PublishedPageRepository


class PublishedPageService:
    def __init__(
        self,
        published_page_repo: PublishedPageRepository,
        published_item_repo: PublishedItemRepository,
    ):
        self.published_page_repo = published_page_repo
        self.published_item_repo = published_item_repo

    async def _generate_page_data(self, page_model: PublishedPage) -> Page:
        datasource_ids = list(
            dict.fromkeys(
                component.datasource_id
                for component in iter_page_components(page_model.presentation.placeholders)
                if component.datasource_id is not None
            )
        )

        datasource_ids.append(page_model.item_id)

        published_items = (
            await self.published_item_repo.get_all_by_item_ids(datasource_ids)
            if datasource_ids
            else []
        )
        datasources_by_id = {
            item.item_id: item_datasource_to_graphql(
                item.item_id,
                item.name,
                item.fields,
                item.published_at,
            )
            for item in published_items
            if item is not None
        }
        return generate_page_data(
            page_model.presentation,
            datasources_by_id,
            page_model.published_at,
        )

    async def get_by_id(self, id: UUID) -> Page | None:
        page_model = await self.published_page_repo.get_by_id(id)

        if page_model is None:
            return None

        return await self._generate_page_data(page_model)

    async def get_by_path(self, path: str) -> Page | None:
        page_model = await self.published_page_repo.get_by_path(path)

        if page_model is None:
            return None

        return await self._generate_page_data(page_model)


class PublishedItemService:
    def __init__(self, published_item_repo: PublishedItemRepository):
        self.published_item_repo = published_item_repo
