from uuid import UUID

from .graphql import ItemDatasource, Page, PageContext, PageRoute, PageTemplate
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
        page = Page(
            context=PageContext(
                id=page_model.item_id,
                description=page_model.description,
                display_name=page_model.display_name,
                name=page_model.name,
                layout=page_model.layout_name,
                template=PageTemplate(
                    id=page_model.template_id,
                    name=page_model.template_name,
                    display_name=page_model.display_name,
                    path=page_model.template_path,
                ),
                fields=None,
                published_at=page_model.published_at,
            ),
            route=PageRoute(path=page_model.path),
            placeholders=page_model.presentation,
        )

        return page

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

    async def get_by_id(self, id: UUID) -> ItemDatasource | None:
        item = await self.published_item_repo.get_by_id(id)

        if item is None:
            return None

        datasource = ItemDatasource(
            id=item.item_id, name=item.name, fields=item.fields, published_at=item.published_at
        )

        return datasource

    async def get_by_path(self, path: str) -> ItemDatasource | None:
        item = await self.published_item_repo.get_by_path(path)

        if item is None:
            return None

        datasource = ItemDatasource(
            id=item.item_id, name=item.name, fields=item.fields, published_at=item.published_at
        )

        return datasource
