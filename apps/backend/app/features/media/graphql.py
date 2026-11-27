from datetime import datetime
from uuid import UUID

import strawberry

from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput


@strawberry.type
class UploadSignature:
    timestamp: int
    signature: str
    api_key: str
    cloud_name: str
    folder: str


@strawberry.input
class CreateMediaInput:
    node: CreateNodeInput

    asset_id: str
    public_id: str
    secure_url: str
    version: int

    height: int
    width: int


@strawberry.input
class UpdateMediaInput:
    id: UUID
    node: UpdateNodeInput | None = strawberry.UNSET

    asset_id: str | None = strawberry.UNSET
    public_id: str | None = strawberry.UNSET
    secure_url: str | None = strawberry.UNSET
    version: int | None = strawberry.UNSET

    height: int | None = strawberry.UNSET
    width: int | None = strawberry.UNSET


@strawberry.type(name="Media")
class MediaType:
    id: UUID
    node: NodeTypeType

    asset_id: str
    public_id: str
    secure_url: str
    version: int

    created_at: datetime
    updated_at: datetime
