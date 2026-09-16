from uuid import UUID

import strawberry
from strawberry.types import Info
from typing import TYPE_CHECKING

from app.core.exceptions import ValidationError

from .graphql import CreateMediaInput, MediaType, UpdateMediaInput, UploadSignature

if TYPE_CHECKING:
    from app.graphql import Context

@strawberry.type
class MediaQuery:

    @strawberry.field
    async def media(
        self,
        info: Info["Context"],
        node_id: UUID | None = None,
        id: UUID | None = None,
        path: str | None = None
    ) -> MediaType | None:
        if node_id is None and path is None and id is None:
            raise ValidationError("Either Node ID or Path or ID must be provided.")
        if node_id is not None and path is not None and id is None:
            raise ValidationError("Provide either Node ID, Path or ID only, not all.")

        if node_id is not None and path is not None:
            raise ValidationError("Provide either Node ID or Path only, not both.")
        if node_id is not None and id is not None:
            raise ValidationError("Provide either Node ID or ID only, not both.")
        if id is not None and path is not None:
            raise ValidationError("Provide either ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.media.get_by_node_id(node_id)
        elif id is not None:
            return await info.context.services.media.get_by_id(id)
        elif path is not None:
            return await info.context.services.media.get_by_path(path)
        else:
            return None


@strawberry.type
class MediaMutation:

    @strawberry.mutation
    async def create_media_upload_signature(self, info: Info["Context"]) -> UploadSignature:
        return await info.context.services.media.create_upload_signature()

    @strawberry.mutation
    async def update_media_upload_signature(
        self,
        info: Info["Context"],
        id: UUID | None = None,
        node_id: UUID | None = None
    ) -> UploadSignature:
        if id is None and node_id is None:
            raise ValidationError("Either Node ID or ID must be provided.")
        if id is not None and node_id is not None:
            raise ValidationError("Provide either Node ID or ID only, not both.")

        if node_id is not None:
            return await info.context.services.media.update_upload_signature_by_node_id(node_id)
        elif id is not None:
            return await info.context.services.media.update_upload_signature_by_id(id)
        else:
            raise ValidationError("Invalid input")

    @strawberry.mutation
    async def create_media(self, info: Info["Context"], input: CreateMediaInput) -> MediaType:
        return await info.context.services.media.create_media(input)

    @strawberry.mutation
    async def update_media(self, info: Info["Context"], input: UpdateMediaInput) -> MediaType:
        return await info.context.services.media.update_media(input)

    @strawberry.mutation
    async def delete_media(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.media.delete(id)
