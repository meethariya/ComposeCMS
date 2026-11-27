import asyncio
import posixpath
import time
from pathlib import Path
from typing import override
from uuid import UUID

import cloudinary
from cloudinary import uploader
from sqlalchemy import select

from app.core.config import settings
from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.features.nodes.mapper import create_input_to_model
from app.features.nodes.models import Node
from app.features.nodes.util import NodeUtil

from .graphql import CreateMediaInput, MediaType, UpdateMediaInput, UploadSignature
from .mapper import media_model_to_type
from .models import Media
from .repository import MediaRepository


class MediaService(CopyableService):
    node_types = frozenset({NodeType.MEDIA})

    def __init__(self, media_repository: MediaRepository, node_util: NodeUtil):
        self.media_repository = media_repository
        self.node_util = node_util

    async def upload_image_and_create_media_node(self, filename: str) -> NodeTypeType:
        assets_dir = Path(__file__).resolve().parents[3] / "seeder" / "assets"
        if not assets_dir.is_dir():
            raise FileNotFoundError(f"Local image directory not found: {assets_dir}")

        if Path(filename).name != filename or filename in {"", ".", ".."}:
            raise ValueError(f"Image filename is invalid: {filename!r}")

        local_image_path = assets_dir / filename
        if not local_image_path.is_file():
            raise FileNotFoundError(f"Image file not found: {local_image_path}")

        cloudinary.config(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
            secure=True,
        )
        upload_result = await asyncio.to_thread(
            uploader.upload,
            str(local_image_path),
            folder="composecms/images",
        )

        asset_id = upload_result.get("asset_id")
        public_id = upload_result.get("public_id")
        secure_url = upload_result.get("secure_url")
        version = upload_result.get("version")
        height = upload_result.get("height")
        width = upload_result.get("width")
        if (
            not isinstance(asset_id, str)
            or not isinstance(public_id, str)
            or not isinstance(secure_url, str)
            or not isinstance(version, int)
        ):
            raise ValueError("Cloudinary upload response is missing required media metadata")

        media_folder = (
            await self.media_repository.db.execute(
                select(Node).where(Node.path == posixpath.join("/root", "media", "system"))
            )
        ).scalar_one_or_none()
        if media_folder is None:
            raise NotFoundError("Media system folder not found", field="Parent")

        media = await self.create_media(
            CreateMediaInput(
                node=CreateNodeInput(
                    name=local_image_path.stem,
                    display_name=local_image_path.stem,
                    parent_id=media_folder.id,
                    node_type=NodeType.MEDIA,
                    sort_order=0,
                ),
                asset_id=asset_id,
                public_id=public_id,
                secure_url=secure_url,
                version=version,
                height=height,
                width=width,
            )
        )
        return media.node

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
            node_id=node.id,
            asset_id=input.asset_id,
            public_id=input.public_id,
            secure_url=input.secure_url,
            version=input.version,
            height=input.height,
            width=input.width,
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

        if input.height:
            media.height = input.height

        if input.width:
            media.width = input.width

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
        new_media = self.node_util.clone_model_instance(
            media_model, set(["id", "created_at", "updated_at", "node_id"])
        )

        # update new node details
        new_media.node_id = context.new_node.id

        # save in DB to get UUID.
        await self.media_repository.create(new_media)
