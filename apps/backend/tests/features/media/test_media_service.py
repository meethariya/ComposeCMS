from collections.abc import Awaitable, Callable
from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest

from app.core.config import settings
from app.core.CopyableService import CopyContext
from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.features.media.graphql import CreateMediaInput, MediaType, UpdateMediaInput
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.graphql.services import ServiceFactory

MediaFactory = Callable[[UUID], Awaitable[MediaType]]


class TestCreateMedia:
    async def test_creates_media_node_and_persists_asset_metadata(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        created = await create_media(media_workspace.id)
        persisted = await services.media.get_by_id(created.id)

        assert persisted is not None
        assert persisted.id == created.id
        assert persisted.asset_id == created.asset_id
        assert persisted.public_id == created.public_id
        assert persisted.secure_url == created.secure_url
        assert persisted.version == created.version
        persisted_model = await services.media.media_repository.get_by_id(created.id)
        assert persisted_model is not None
        assert persisted_model.height == 1080
        assert persisted_model.width == 1920
        assert persisted.node.node_type == NodeType.MEDIA
        assert persisted.node.parent_id == media_workspace.id
        assert persisted.node.path == f"{media_workspace.path}/{persisted.node.name}"

    async def test_rejects_media_under_non_folder_parent(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        parent_media = await create_media(media_workspace.id)

        with pytest.raises(ConflictError):
            await services.media.create_media(
                CreateMediaInput(
                    node=CreateNodeInput(
                        name=f"nested-{uuid4().hex}",
                        parent_id=parent_media.node.id,
                        node_type=NodeType.MEDIA,
                    ),
                    asset_id="asset",
                    public_id="public",
                    secure_url="https://example.com/image.jpg",
                    version=1,
                    height=480,
                    width=640,
                )
            )


class TestGetMedia:
    async def test_gets_media_by_id_node_id_and_path(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        created = await create_media(media_workspace.id)

        by_id = await services.media.get_by_id(created.id)
        by_node_id = await services.media.get_by_node_id(created.node.id)
        by_path = await services.media.get_by_path(created.node.path)

        assert by_id is not None and by_id.id == created.id
        assert by_node_id is not None and by_node_id.id == created.id
        assert by_path is not None and by_path.id == created.id
        assert await services.media.get_by_id(uuid4()) is None

    async def test_missing_node_and_non_media_path_raise_not_found(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
    ) -> None:
        with pytest.raises(NotFoundError, match="Node not found"):
            await services.media.get_by_node_id(uuid4())
        with pytest.raises(NotFoundError, match="Node not found"):
            await services.media.get_by_path(f"/missing-{uuid4().hex}")
        with pytest.raises(NotFoundError, match="Media not found"):
            await services.media.get_by_node_id(media_workspace.id)
        with pytest.raises(NotFoundError, match="Media not found"):
            await services.media.get_by_path(media_workspace.path)


class TestUpdateMedia:
    async def test_updates_metadata_and_node_fields(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        media = await create_media(media_workspace.id)
        new_name = f"renamed-{uuid4().hex}"

        updated = await services.media.update_media(
            UpdateMediaInput(
                id=media.id,
                node=UpdateNodeInput(name=new_name, display_name="Hero image"),
                asset_id="updated-asset",
                public_id="updated-public-id",
                secure_url="https://example.com/updated.jpg",
                version=456,
                height=720,
                width=1280,
            )
        )

        assert updated.id == media.id
        assert updated.asset_id == "updated-asset"
        assert updated.public_id == "updated-public-id"
        assert updated.secure_url == "https://example.com/updated.jpg"
        assert updated.version == 456
        updated_model = await services.media.media_repository.get_by_id(media.id)
        assert updated_model is not None
        assert updated_model.height == 720
        assert updated_model.width == 1280
        assert updated.node.name == new_name
        assert updated.node.display_name == "Hero image"
        assert updated.node.path == f"{media_workspace.path}/{new_name}"

    async def test_preserves_unsupplied_media_and_node_fields(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        media = await create_media(media_workspace.id)

        updated = await services.media.update_media(UpdateMediaInput(id=media.id))

        assert updated.asset_id == media.asset_id
        assert updated.public_id == media.public_id
        assert updated.secure_url == media.secure_url
        assert updated.version == media.version
        persisted_model = await services.media.media_repository.get_by_id(media.id)
        assert persisted_model is not None
        assert persisted_model.height == 1080
        assert persisted_model.width == 1920
        assert updated.node.name == media.node.name
        assert updated.node.path == media.node.path

    async def test_raises_not_found_for_missing_media(
        self,
        services: ServiceFactory,
    ) -> None:
        with pytest.raises(NotFoundError, match="Media not found"):
            await services.media.update_media(UpdateMediaInput(id=uuid4()))


class TestUploadSignatures:
    async def test_creates_upload_signature_with_folder_and_timestamp(
        self,
        services: ServiceFactory,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        signed = Mock(return_value="signed-create")
        monkeypatch.setattr("app.features.media.service.time.time", lambda: 1234.9)
        monkeypatch.setattr("app.features.media.service.cloudinary.utils.api_sign_request", signed)

        result = await services.media.create_upload_signature()

        signed.assert_called_once_with(
            {"timestamp": 1234, "folder": "composecms/images"},
            settings.cloudinary_api_secret,
        )
        assert result.timestamp == 1234
        assert result.signature == "signed-create"
        assert result.api_key == settings.cloudinary_api_key
        assert result.cloud_name == settings.cloudinary_cloud_name
        assert result.folder == "composecms/images"

    async def test_creates_update_signatures_by_id_and_node_id(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        media = await create_media(media_workspace.id)
        signed = Mock(return_value="signed-update")
        monkeypatch.setattr("app.features.media.service.time.time", lambda: 5678.9)
        monkeypatch.setattr("app.features.media.service.cloudinary.utils.api_sign_request", signed)

        by_id = await services.media.update_upload_signature_by_id(media.id)
        by_node_id = await services.media.update_upload_signature_by_node_id(media.node.id)

        expected_params = {
            "timestamp": 5678,
            "public_id": media.public_id,
            "overwrite": True,
            "invalidate": True,
        }
        assert signed.call_count == 2
        assert signed.call_args_list[0].args == (expected_params, settings.cloudinary_api_secret)
        assert signed.call_args_list[1].args == (expected_params, settings.cloudinary_api_secret)
        for result in (by_id, by_node_id):
            assert result.timestamp == 5678
            assert result.signature == "signed-update"
            assert result.api_key == settings.cloudinary_api_key
            assert result.cloud_name == settings.cloudinary_cloud_name
            assert result.folder == "composecms/images"

    async def test_update_signature_lookups_raise_for_missing_media_or_node(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
    ) -> None:
        with pytest.raises(NotFoundError, match="Media not found"):
            await services.media.update_upload_signature_by_id(uuid4())
        with pytest.raises(NotFoundError, match="Node not found"):
            await services.media.update_upload_signature_by_node_id(uuid4())
        with pytest.raises(NotFoundError, match="Media not found"):
            await services.media.update_upload_signature_by_node_id(media_workspace.id)


class TestDeleteAndCopyMedia:
    @pytest.mark.parametrize("cloudinary_result", ["ok", "not found"])
    async def test_deletes_media_when_cloudinary_reports_success_or_missing_asset(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
        monkeypatch: pytest.MonkeyPatch,
        cloudinary_result: str,
    ) -> None:
        media = await create_media(media_workspace.id)
        destroy = Mock(return_value={"result": cloudinary_result})
        monkeypatch.setattr("app.features.nodes.util.uploader.destroy", destroy)

        assert await services.media.delete(media.id) is True

        destroy.assert_called_once_with(media.public_id, invalidate=True)
        assert await services.media.get_by_id(media.id) is None
        assert await services.nodes.get_by_id(media.node.id) is None
        assert await services.media.delete(media.id) is False

    async def test_surfaces_cloudinary_transport_errors_without_deleting_media(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        media = await create_media(media_workspace.id)
        destroy = Mock(side_effect=RuntimeError("Cloudinary unavailable"))
        monkeypatch.setattr("app.features.nodes.util.uploader.destroy", destroy)

        with pytest.raises(RuntimeError, match="Cloudinary unavailable"):
            await services.media.delete(media.id)

        assert await services.media.get_by_id(media.id) is not None
        assert await services.nodes.get_by_id(media.node.id) is not None

    async def test_keeps_media_when_cloudinary_deletion_fails(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        media = await create_media(media_workspace.id)
        monkeypatch.setattr(
            "app.features.nodes.util.uploader.destroy",
            Mock(return_value={"result": "error"}),
        )

        with pytest.raises(ConflictError, match="Cloudinary asset could not be deleted"):
            await services.media.delete(media.id)

        assert await services.media.get_by_id(media.id) is not None
        assert await services.nodes.get_by_id(media.node.id) is not None

    async def test_copies_media_metadata_to_a_new_node(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        source = await create_media(media_workspace.id)

        copied_node = await services.copy.copy(source.node.id, media_workspace.id)
        copied = await services.media.get_by_node_id(copied_node.id)

        assert copied is not None
        assert copied.id != source.id
        assert copied.node.id != source.node.id
        assert copied.node.name == f"copy-of-{source.node.name}"
        assert copied.asset_id == source.asset_id
        assert copied.public_id == source.public_id
        assert copied.secure_url == source.secure_url
        assert copied.version == source.version
        copied_model = await services.media.media_repository.get_by_id(copied.id)
        assert copied_model is not None
        assert copied_model.height == 1080
        assert copied_model.width == 1920

    async def test_rejects_copying_media_into_non_folder_parent(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        source = await create_media(media_workspace.id)

        other_media = await create_media(media_workspace.id)

        with pytest.raises(ConflictError, match="cannot be created under"):
            await services.copy.copy(source.node.id, other_media.node.id)

    async def test_media_copy_service_rejects_missing_or_non_folder_parent(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
        create_media: MediaFactory,
    ) -> None:
        media = await create_media(media_workspace.id)
        parent_media = await create_media(media_workspace.id)
        parent_node = await services.nodes.node_repository.get_by_id(parent_media.node.id)
        assert parent_node is not None

        with pytest.raises(ConflictError, match="folder only"):
            await services.media.copy(
                CopyContext(
                    original_node_id=media.node.id,
                    new_node=parent_node,
                    parent_node_id=parent_node.id,
                )
            )
        with pytest.raises(ConflictError, match="folder only"):
            await services.media.copy(
                CopyContext(
                    original_node_id=media.node.id,
                    new_node=parent_node,
                    parent_node_id=uuid4(),
                )
            )

    async def test_media_copy_service_raises_for_missing_source_node(
        self,
        services: ServiceFactory,
        media_workspace: NodeTypeType,
    ) -> None:
        parent_node = await services.nodes.node_repository.get_by_id(media_workspace.id)
        assert parent_node is not None

        with pytest.raises(NotFoundError, match="Node not found"):
            await services.media.copy(
                CopyContext(
                    original_node_id=uuid4(),
                    new_node=parent_node,
                    parent_node_id=parent_node.id,
                )
            )
