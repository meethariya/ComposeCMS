from collections.abc import Iterator
from uuid import UUID

from .graphql import (
    Component,
    ItemDatasource,
    ItemField,
    Page,
    PageContext,
    PagePlaceholder,
    PageRoute,
    PageSite,
    PageTemplate,
)
from .models import PublishedItem, PublishedPage
from .pydantic_models import (
    ComponentModel,
    ItemDatasourceModel,
    PagePlaceholderModel,
)
from .repository import PublishedItemRepository, PublishedPageRepository


class PublishedPageService:
    def __init__(
        self,
        published_page_repo: PublishedPageRepository,
        published_item_repo: PublishedItemRepository,
    ):
        self.published_page_repo = published_page_repo
        self.published_item_repo = published_item_repo

    @classmethod
    def _iter_components(cls, placeholders: list[PagePlaceholderModel]) -> Iterator[ComponentModel]:
        for placeholder in placeholders:
            for component in placeholder.components:
                yield component
                yield from cls._iter_components(component.placeholders)

    @classmethod
    def _component_graphql_type(
        cls, component: ComponentModel, published_items_by_id: dict[UUID, PublishedItem]
    ) -> Component:
        item = (
            published_items_by_id.get(component.datasource_id)
            if component.datasource_id is not None
            else None
        )
        datasource: ItemDatasource | None = None
        if item is not None:
            datasource_model = ItemDatasourceModel(
                id=item.item_id,
                name=item.name,
                fields=item.fields or [],
            )
            datasource = ItemDatasource.from_pydantic(
                datasource_model,
                extra={"published_at": item.published_at},
            )

        return Component(
            id=component.id,
            name=component.component_name,
            datasource=datasource,
            params=component.params,
            order=component.sort_order,
            placeholders=[
                cls._placeholder_graphql_type(placeholder, published_items_by_id)
                for placeholder in component.placeholders
            ],
        )

    @classmethod
    def _placeholder_graphql_type(
        cls,
        placeholder: PagePlaceholderModel,
        published_items_by_id: dict[UUID, PublishedItem],
    ) -> PagePlaceholder:
        return PagePlaceholder(
            key=placeholder.key,
            components=[
                cls._component_graphql_type(component, published_items_by_id)
                for component in placeholder.components
            ],
        )

    async def _generate_page_data(self, page_model: PublishedPage) -> Page:
        datasource_ids = list(
            dict.fromkeys(
                component.datasource_id
                for component in self._iter_components(page_model.presentation.placeholders)
                if component.datasource_id is not None
            )
        )

        datasource_ids.append(page_model.item_id)

        published_items = (
            await self.published_item_repo.get_all_by_item_ids(datasource_ids)
            if datasource_ids
            else []
        )
        published_items_by_id = {item.item_id: item for item in published_items if item is not None}

        current_page_item = published_items_by_id.get(page_model.item_id)

        page = Page(
            route=PageRoute.from_pydantic(page_model.presentation.route),
            context=PageContext(
                id=page_model.presentation.context.id,
                name=page_model.presentation.context.name,
                displayName=page_model.presentation.context.display_name,
                description=page_model.presentation.context.description,
                template=PageTemplate.from_pydantic(page_model.presentation.context.template),
                layoutName=page_model.presentation.context.layout_name,
                fields=[ItemField.from_pydantic(field) for field in current_page_item.fields]
                if current_page_item and current_page_item.fields
                else [],
                site=PageSite.from_pydantic(page_model.presentation.context.site),
            ),
            publishedAt=page_model.published_at,
            placeholders=[
                self._placeholder_graphql_type(
                    placeholder,
                    published_items_by_id,
                )
                for placeholder in page_model.presentation.placeholders
            ],
        )

        return page

    async def get_by_id(self, id: UUID) -> Page | None:
        page_model = await self.published_page_repo.get_by_id(id)

        if page_model is None:
            return None

        return await self._generate_page_data(page_model)

    async def get_by_path(self, path: str) -> Page | None:
        page_model = await self.published_page_repo.get_by_path(path)
        print(path)

        if page_model is None:
            return None

        return await self._generate_page_data(page_model)


class PublishedItemService:
    def __init__(self, published_item_repo: PublishedItemRepository):
        self.published_item_repo = published_item_repo
