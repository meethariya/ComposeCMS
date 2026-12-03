import hashlib
import json
import logging
from collections import defaultdict
from datetime import UTC, datetime
from hmac import compare_digest
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy.orm import joinedload
from strawberry import UNSET
from strawberry.scalars import JSON

from app.core.config import settings
from app.core.cursor import decode_cursor, encode_cursor
from app.core.exceptions import NotFoundError, ValidationError
from app.core.field_types.base import NodeType, PublishStatus
from app.features.edge.models import PublishedItem, PublishedPage
from app.features.edge.pydantic_models import (
    ComponentModel,
    ItemFieldModel,
    PageContextModel,
    PageLanguageModel,
    PageLocaleModel,
    PageModel,
    PagePlaceholderModel,
    PageRouteModel,
    PageSiteModel,
    PageTemplateModel,
)
from app.features.edge.service import PublishedPageService
from app.features.items.graphql import PublishItemInput
from app.features.items.models import Item
from app.features.items.util import ItemUtil
from app.features.layout.models import Layout
from app.features.nodes.util import NodeUtil
from app.features.placeholder.models import Placeholder
from app.features.placement.models import Placement
from app.features.placement.util import PlacementUtil
from app.features.rendering.models import Rendering

from .graphql import PublishJobPageInfo, PublishJobs, PublishJobSortField
from .mapper import published_job_model_to_type
from .models import PublishBatch, PublishJob
from .repository import PublishBatchRepository, PublishJobRepository
from .test_hooks import test_fault_point

if TYPE_CHECKING:
    from app.features.media.repository import MediaRepository

    from .graphql import (
        PublishJobFilterInput,
        PublishJobQueryInput,
        PublishJobType,
    )

logger = logging.getLogger(__name__)


class PublishJobService:
    def __init__(
        self,
        publish_job_repository: "PublishJobRepository",
        publish_batch_repository: "PublishBatchRepository",
        media_repository: "MediaRepository",
        item_util: "ItemUtil",
        node_util: "NodeUtil",
    ) -> None:
        self.publish_job_repository = publish_job_repository
        self.publish_batch_repository = publish_batch_repository
        self.media_repository = media_repository
        self.item_util = item_util
        self.node_util = node_util

    async def create_publish_job(self, input: "PublishItemInput") -> "PublishJobType":
        item: Item | None = None
        items: list[Item] = []

        if input.item_id is not None and input.item_id is not UNSET:
            item = await self.item_util.item_repository.get_by_id(
                input.item_id,
                joinedload(Item.template),
            )
            if item is None:
                raise NotFoundError("Item not found")

            items = [item]

        else:
            if input.node_id is not None and input.node_id is not UNSET:
                node = await self.node_util.get_by_id(input.node_id)
            elif input.path is not None and input.path is not UNSET:
                node = await self.node_util.get_by_path(input.path)
            else:
                raise ValidationError(
                    "Provide either Node ID or Item ID or path of the item to be published"
                )

            if node is None:
                raise NotFoundError("Node not found")

            node = node[0]

            if node.node_type == NodeType.ITEM:
                item = await self.item_util.item_repository.get_by_node_id(
                    node.id,
                    joinedload(Item.template),
                )

                if item is None:
                    raise NotFoundError("Item not found")

                items = [item]

            elif node.node_type == NodeType.FOLDER:
                if not input.include_children:
                    raise ValidationError(
                        "Folders can only be published when include_children is enabled"
                    )

                items = await self.item_util.item_repository.get_descendants(
                    node.path,
                    joinedload(Item.template),
                )

                if not items:
                    raise ValidationError("Folder contains no items to publish")

            else:
                raise ValidationError("Only items or folders can be published")

        if input.include_children and item is not None:
            descendants = await self.item_util.item_repository.get_descendants(
                item.node.path,
                joinedload(Item.template),
            )
            items.extend(descendants)

        if input.include_children:
            batch = await self.publish_batch_repository.create(PublishBatch())

            jobs = [
                PublishJob(
                    item_id=publish_item.id,
                    batch=batch,
                    include_datasources=input.include_datasources,
                )
                for publish_item in items
            ]

            jobs = await self.publish_job_repository.create_all(jobs)
            job = jobs[0]
        else:
            job = await self.publish_job_repository.create(
                PublishJob(
                    item_id=items[0].id,
                    batch_id=None,
                    include_datasources=input.include_datasources,
                )
            )

        await self.publish_job_repository.db.commit()

        return published_job_model_to_type(job)

    async def get_by_id(self, id: UUID) -> "PublishJobType | None":
        job = await self.publish_job_repository.get_by_id(id)
        if job is None:
            return None
        return published_job_model_to_type(job)

    async def get_all(self, input: "PublishJobQueryInput") -> "PublishJobs":
        filters = None if input.filter is UNSET else input.filter
        sort = None if input.sort is UNSET else input.sort
        pagination = None if input.pagination is UNSET else input.pagination
        page_size = pagination.rows_per_page if pagination is not None else 10
        end_cursor = (
            None if pagination is None or pagination.end_cursor is UNSET else pagination.end_cursor
        )

        sort_field = (
            sort.field
            if sort is not None and sort.field is not UNSET and sort.field is not None
            else PublishJobSortField.CREATED_AT
        )
        descending = sort.descending if sort is not None else True
        query_hash = self._publish_jobs_query_hash(filters, sort_field, descending)

        after = None
        if end_cursor is None:
            total_count = await self.publish_job_repository.count_filtered(filters)
        else:
            total_count, after = self._decode_publish_jobs_cursor(
                end_cursor,
                query_hash,
                sort_field,
                descending,
            )

        jobs = await self.publish_job_repository.get_page(
            filters,
            sort,
            after,
            page_size + 1,
        )
        has_next_page = len(jobs) > page_size
        results = jobs[:page_size]
        next_cursor = None
        if results:
            last_job = results[-1]
            next_cursor = encode_cursor(
                {
                    "version": 1,
                    "total_count": total_count,
                    "query_hash": query_hash,
                    "sort": {
                        "field": sort_field.value,
                        "descending": descending,
                    },
                    "last": {
                        "value": self._publish_job_cursor_value(last_job, sort_field),
                        "id": str(last_job.id),
                    },
                },
                settings.publish_cursor_secret.get_secret_value(),
            )

        return PublishJobs(
            total_count=total_count,
            page_info=PublishJobPageInfo(
                has_next_page=has_next_page,
                end_cursor=next_cursor,
            ),
            results=[published_job_model_to_type(job) for job in results],
        )

    @staticmethod
    def _publish_jobs_query_hash(
        filters: "PublishJobFilterInput | None",
        sort_field: "PublishJobSortField",
        descending: bool,
    ) -> str:
        normalized_filters: dict[str, str | bool] = {}
        if filters is not None:
            if (
                filters.search_text is not UNSET
                and filters.search_text is not None
                and filters.search_text.strip()
            ):
                normalized_filters["search_text"] = filters.search_text.strip()
            if filters.status is not UNSET and filters.status is not None:
                normalized_filters["status"] = filters.status.value
            if filters.include_datasources is not UNSET and filters.include_datasources is not None:
                normalized_filters["include_datasources"] = filters.include_datasources

        query = {
            "filter": normalized_filters,
            "sort": {"field": sort_field.value, "descending": descending},
        }
        serialized = json.dumps(query, separators=(",", ":"), sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def _decode_publish_jobs_cursor(
        self,
        cursor: str,
        query_hash: str,
        sort_field: "PublishJobSortField",
        descending: bool,
    ) -> tuple[int, tuple[datetime | bool | PublishStatus, UUID]]:
        try:
            payload = decode_cursor(
                cursor,
                settings.publish_cursor_secret.get_secret_value(),
            )
            if type(payload.get("version")) is not int or payload["version"] != 1:
                raise ValueError("Unsupported cursor version")

            total_count = payload.get("total_count")
            cursor_query_hash = payload.get("query_hash")
            cursor_sort = payload.get("sort")
            last = payload.get("last")
            if type(total_count) is not int or total_count < 0:
                raise ValueError("Invalid cursor total count")
            if not isinstance(cursor_query_hash, str) or not compare_digest(
                cursor_query_hash,
                query_hash,
            ):
                raise ValueError("Cursor does not match the query")
            if (
                not isinstance(cursor_sort, dict)
                or cursor_sort.get("field") != sort_field.value
                or type(cursor_sort.get("descending")) is not bool
                or cursor_sort["descending"] != descending
                or not isinstance(last, dict)
                or not isinstance(last.get("id"), str)
            ):
                raise ValueError("Invalid cursor sort or position")

            cursor_value = last.get("value")
            if sort_field == PublishJobSortField.CREATED_AT:
                if not isinstance(cursor_value, str):
                    raise ValueError("Invalid cursor sort value")
                after_value: datetime | bool | PublishStatus = datetime.fromisoformat(cursor_value)
            elif sort_field == PublishJobSortField.STATUS:
                if not isinstance(cursor_value, str):
                    raise ValueError("Invalid cursor sort value")
                after_value = PublishStatus(cursor_value)
            else:
                if type(cursor_value) is not bool:
                    raise ValueError("Invalid cursor sort value")
                after_value = cursor_value

            return total_count, (after_value, UUID(last["id"]))
        except (ValueError, TypeError, KeyError) as exc:
            raise ValidationError("Invalid pagination cursor.") from exc

    @staticmethod
    def _publish_job_cursor_value(
        job: PublishJob,
        sort_field: "PublishJobSortField",
    ) -> str | bool:
        if sort_field == PublishJobSortField.CREATED_AT:
            return job.created_at.isoformat()
        if sort_field == PublishJobSortField.STATUS:
            return job.status.value
        return job.include_datasources

    async def claim_next_job(self) -> PublishJob | None:
        job = await self.publish_job_repository.get_next_job()
        if job is None:
            return None

        now = datetime.now(UTC)
        job.status = PublishStatus.RUNNING
        job.started_at = now

        job = await self.publish_job_repository.update(job)
        await test_fault_point("claim_before_commit")
        await self.publish_job_repository.db.commit()
        await test_fault_point("claim_after_commit")
        logger.info(f"Claimed job: {job.id} for publishing.")
        return job

    async def _get_placements_by_key(self, item_id: UUID) -> dict[str, list["Placement"]]:
        placements = await self.item_util.placement_repository.get_by_item_id(
            item_id,
            joinedload(Placement.datasource),
            joinedload(Placement.rendering).joinedload(Rendering.placeholders),
        )

        placements_by_key: dict[str, list[Placement]] = defaultdict(list)

        for placement in placements:
            placements_by_key[placement.placeholder_key].append(placement)

        return placements_by_key

    async def _build_components(
        self,
        placements: list["Placement"],
        placements_by_key: "dict[str, list[Placement]]",
        ds_ids: set[UUID],
    ) -> list["ComponentModel"]:

        components: list["ComponentModel"] = []

        for placement in placements:
            if placement.datasource_id:
                ds_ids.add(placement.datasource_id)

            component = ComponentModel(
                id=placement.id,
                component_name=placement.rendering.component_name,
                datasource_id=placement.datasource_id,
                params=placement.params,
                sort_order=placement.sort_order,
                placeholders=[],
            )

            for child_placeholder in placement.rendering.placeholders:
                dynamic_key = PlacementUtil.build_dynamic_placeholder_key(
                    child_placeholder.key, placement.id
                )

                dynamic_placements = sorted(
                    placements_by_key.get(dynamic_key, []), key=lambda p: p.sort_order
                )

                comps = await self._build_components(
                    dynamic_placements,
                    placements_by_key,
                    ds_ids,
                )
                component.placeholders.append(
                    PagePlaceholderModel(
                        key=dynamic_key,
                        components=comps,
                    )
                )

            components.append(component)

        return components

    async def _build_placeholders(
        self,
        item_id: UUID,
        placeholders: "list[Placeholder]",
    ) -> tuple[list["PagePlaceholderModel"], set[UUID]]:
        placements_by_key = await self._get_placements_by_key(item_id)

        page_placeholders: list["PagePlaceholderModel"] = []
        ds_ids = set()

        for placeholder in placeholders:
            placements = placements_by_key.get(placeholder.key, [])
            components = await self._build_components(
                placements,
                placements_by_key,
                ds_ids,
            )

            page_placeholders.append(
                PagePlaceholderModel(
                    key=placeholder.key,
                    components=components,
                )
            )

        return page_placeholders, ds_ids

    async def _build_page_presentation(
        self, item: "Item", layout: "Layout"
    ) -> tuple["PageModel", set[UUID]]:
        placeholders, datasource_ids = await self._build_placeholders(item.id, layout.placeholders)

        site = await self.node_util.get_ancestor_site(item.node_id)
        if site is None:
            raise ValidationError(
                "The above Page is not part of a Site. Move it under a site before publishing"
            )

        page = PageModel(
            context=PageContextModel(
                id=item.id,
                name=item.node.name,
                display_name=item.node.display_name,
                description=item.node.description,
                layout_name=layout.node.name,
                template=PageTemplateModel(
                    id=item.template_id,
                    name=item.template.node.name,
                    display_name=item.template.node.display_name,
                    path=item.template.node.path,
                ),
                site=PageSiteModel(
                    id=site.id,
                    node_id=site.node_id,
                    name=site.node.name,
                    display_name=site.node.display_name,
                    description=site.node.description,
                    default_locale=PageLocaleModel(
                        name=site.default_locale.name,
                        code=site.default_locale.code,
                        language=PageLanguageModel(
                            code=site.default_locale.language.code,
                            name=site.default_locale.language.name,
                            native_name=site.default_locale.language.native_name,
                        ),
                    ),
                    root_node_id=site.root_node_id,
                    root_node_name=site.root_node.name if site.root_node else None,
                    root_node_display_name=site.root_node.display_name if site.root_node else None,
                    root_node_path=site.root_node.path if site.root_node else None,
                ),
            ),
            route=PageRouteModel(path=item.node.path),
            placeholders=placeholders,
        )

        return page, datasource_ids

    async def _publish_datasource(
        self, item: Item, publish_page_service: "PublishedPageService"
    ) -> None:

        data = PublishedItem(item_id=item.id, name=item.node.name, path=item.node.path)

        item_field_models = []
        groups = await self.item_util.get_effective_field_groups(item.id)
        for group in groups:
            for field in group.fields:
                value = field.value
                if (
                    value is not None
                    and field.template_field.field_type.name.lower() == "image"
                    and isinstance(value, dict)
                ):
                    image_value: dict[str, Any] = value
                    if image_value.get("media_id", None) is not None:
                        media = await self.media_repository.get_by_id(image_value.get("media_id"))
                        if media is None:
                            media = await self.media_repository.get_by_node_id(
                                image_value.get("media_id")
                            )
                        if media is not None:
                            image_value["image_url"] = media.secure_url
                            image_value["asset_id"] = media.asset_id
                            image_value["public_id"] = media.public_id
                            image_value["version"] = media.version
                            image_value["width"] = media.width
                            image_value["height"] = media.height
                            value = JSON(image_value)

                item_field_models.append(
                    ItemFieldModel(
                        group_name=group.node.name,
                        id=field.id,
                        name=field.template_field.node.name,
                        field_type_name=field.template_field.field_type.name,
                        field_type_storage=field.template_field.field_type.storage_type,
                        value=value,
                    )
                )
        data.fields = item_field_models
        existing_data = await publish_page_service.published_item_repo.get_by_item_id(item.id)
        if existing_data is None:
            # create new datasource
            data = await publish_page_service.published_item_repo.create(data)
        else:
            # update existing datasource
            existing_data.path = data.path
            existing_data.item_id = data.item_id
            existing_data.fields = data.fields
            existing_data.name = data.name

            data = await publish_page_service.published_item_repo.update(existing_data)

    async def _publish_presentation(
        self,
        item: "Item",
        publish_page_service: "PublishedPageService",
        effective_layout: "Layout",
        include_datasources: bool,
    ) -> None:
        existing_page = await publish_page_service.published_page_repo.get_by_item_id(item.id)
        page = PublishedPage(item_id=item.id, path=item.node.path)
        page.presentation, datasource_uuids = await self._build_page_presentation(
            item, effective_layout
        )
        if existing_page is None:
            # never been publshed before, create new record
            page = await publish_page_service.published_page_repo.create(page)
        else:
            # update the published page
            existing_page.item_id = page.item_id
            existing_page.path = page.path
            existing_page.presentation = page.presentation

            page = await publish_page_service.published_page_repo.update(existing_page)

        # publish current page's fields as well
        await self._publish_datasource(item, publish_page_service)

        if include_datasources:
            datasources = await self.item_util.item_repository.get_all_by_ids(
                list(datasource_uuids), joinedload(Item.template)
            )
            for datasource in datasources:
                if datasource is not None:
                    await self._publish_datasource(datasource, publish_page_service)

    async def process_job(
        self, job: "PublishJob", publish_page_service: "PublishedPageService"
    ) -> None:
        item = await self.item_util.item_repository.get_by_id(
            job.item_id, joinedload(Item.template)
        )
        if item is None:
            logger.error(f"Item not found. JobId: {job.id}. Item ID: {job.item_id}")
            raise NotFoundError(f"Item not found. id: {job.item_id}.")

        effective_layout = await self.item_util.template_util.get_effective_layout(item.template_id)
        if effective_layout is None:
            # no presentation present, just publish as data
            logger.info(
                f"""No layout found, Publishing only as a datasource.
                JobId: {job.id}.
                Item ID: {job.item_id}."""
            )
            await self._publish_datasource(item, publish_page_service)
        else:
            # publish the layout presentation as well
            await self._publish_presentation(
                item, publish_page_service, effective_layout, job.include_datasources
            )

        item.published_at = datetime.now(UTC)
        await self.item_util.item_repository.update(item)
