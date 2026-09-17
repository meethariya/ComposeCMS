import time
from typing import override
import cloudinary
from uuid import UUID

from app.core.config import settings
from app.core.field_types.base import NodeType
from app.core.exceptions import ConflictError, NotFoundError
from app.core.CopyableService import CopyableService, CopyContext
from app.features.nodes.util import NodeUtil
from app.features.nodes.mapper import create_input_to_model

from .models import Media
from .graphql import MediaType, UpdateMediaInput, UploadSignature, CreateMediaInput
from .repository import MediaRepository
from .mapper import media_model_to_type

class MediaService(CopyableService):
    node_types = frozenset({NodeType.MEDIA})

    def __init__(self, media_repository: MediaRepository, node_util: NodeUtil):
        self.media_repository = media_repository
        self.node_util = node_util

    async def _get_by_node_id_helper(self, node_id: UUID) -> Media:
        """Gets an media by its node id."""
        node_model = await self.node_util.get_by_id(node_id)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node = node_model[0]

        media = await self.media_repository.get_by_node_id(node.id)
        if not media:
            raise NotFoundError("Media not found", field="Media")

        return media

    async def _generate_update_signature(self, media: Media) -> UploadSignature:
        timestamp = int(time.time())
        folder = "composecms/images"
        params = {
            "timestamp": timestamp,
            "public_id": media.public_id,
            "overwrite": True,
            "invalidate": True,
        }
        signature = cloudinary.utils.api_sign_request(
            params,
            settings.cloudinary_api_secret,
        )
        return UploadSignature(
            timestamp=timestamp,
            signature=signature,
            api_key=settings.cloudinary_api_key,
            cloud_name=settings.cloudinary_cloud_name,
            folder=folder,
        )

    async def create_upload_signature(self) -> UploadSignature:
        """Create signature of signed upload of the image to cloudinary"""
        timestamp = int(time.time())
        folder = "composecms/images"
        signature = cloudinary.utils.api_sign_request(
            {
                "timestamp": timestamp,
                "folder": folder,
            },
            settings.cloudinary_api_secret,
        )
        return UploadSignature(
            timestamp=timestamp,
            signature=signature,
            api_key=settings.cloudinary_api_key,
            cloud_name=settings.cloudinary_cloud_name,
            folder=folder,
        )

    async def update_upload_signature_by_node_id(self, node_id: UUID) -> UploadSignature:
        media = await self._get_by_node_id_helper(node_id)

        return await self._generate_update_signature(media)

    async def update_upload_signature_by_id(self, id: UUID) -> UploadSignature:
        media = await self.media_repository.get_by_id(id)
        if not media:
            raise NotFoundError("Media not found", field="Media")

        return await self._generate_update_signature(media)

    async def create_media(self, input: CreateMediaInput) -> MediaType:
        """Create media node"""

        # create the node
        node_model = create_input_to_model(input.node)
        node_model.node_type = NodeType.MEDIA
        node = await self.node_util.create_node(node_model)

        media_model = Media(
            node=node,
            node_id = node.id,
            asset_id=input.asset_id,
            public_id=input.public_id,
            secure_url=input.secure_url,
            version=input.version
        )

        media_model = await self.media_repository.create(media_model)

        await self.media_repository.db.commit()

        return media_model_to_type(media_model)

    async def get_by_id(self, id: UUID) -> MediaType | None:
        """Gets an media by its id."""
        media = await self.media_repository.get_by_id(id)

        if not media:
            return None

        return media_model_to_type(media)

    async def get_by_node_id(self, node_id: UUID) -> MediaType | None:
        return media_model_to_type(await self._get_by_node_id_helper(node_id))

    async def get_by_path(self, path: str) -> MediaType | None:
        """Gets an media by path."""
        node_model = await self.node_util.get_by_path(path)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node = node_model[0]

        media = await self.media_repository.get_by_node_id(node.id)
        if not media:
            raise NotFoundError("Media not found", field="Media")

        return media_model_to_type(media)

    async def update_media(self, input: UpdateMediaInput) -> MediaType:
        """Updates media node"""
        media = await self.media_repository.get_by_id(input.id)
        if not media:
            raise NotFoundError("Media not found", field="Media")

        if input.node:
            node = await self.node_util.update_node(media.node, input.node)
            media.node = node[0]

        if input.asset_id:
            media.asset_id = input.asset_id

        if input.public_id:
            media.public_id = input.public_id

        if input.secure_url:
            media.secure_url = input.secure_url

        if input.version:
            media.version = input.version

        media = await self.media_repository.update(media)
        await self.media_repository.db.commit()

        return media_model_to_type(media)

    async def delete(self, id: UUID) -> bool:
        """Deletes media."""
        media = await self.media_repository.get_by_id(id)

        if not media:
            return False

        await self.node_util.delete(media.node)

        await self.media_repository.db.commit()
        return True

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copy a media node"""

        # ensure the parent is a Folder only.
        parent_node = await self.node_util.get_by_id(context.parent_node_id)
        if not parent_node or parent_node[0].node_type != NodeType.FOLDER:
            raise ConflictError("Can copy a media inside folder only.")

        media_model = await self._get_by_node_id_helper(context.original_node_id)

        if not media_model:
            raise NotFoundError("Media not found", field="Media")

        # create new Media object
        new_media = self.node_util.clone_model_instance(media_model, set([
            "id",
            "created_at",
            "updated_at",
            "node_id"
            ])
        )

        # update new node details
        new_media.node_id = context.new_node.id

        # save in DB to get UUID.
        await self.media_repository.create(new_media)
