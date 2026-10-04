from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

if TYPE_CHECKING:
    from app.graphql.context import Context

from .graphql import CreateFieldTypeInput, FieldTypeType, UpdateFieldTypeInput


@strawberry.type
class FieldTypeQuery:
    @strawberry.field
    async def field_types(self, info: Info["Context"]) -> list["FieldTypeType"]:
        return await info.context.services.field_types.get_all()

    @strawberry.field
    async def field_type(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> "FieldTypeType | None":
        return await info.context.services.field_types.get_by_id(id)


@strawberry.type
class FieldTypeMutation:
    @strawberry.mutation
    async def create_field_type(
        self,
        info: Info["Context"],
        input: "CreateFieldTypeInput",
    ) -> "FieldTypeType":
        return await info.context.services.field_types.create(input)

    @strawberry.mutation
    async def update_field_type(
        self,
        info: Info["Context"],
        id: UUID,
        input: "UpdateFieldTypeInput",
    ) -> "FieldTypeType | None":
        return await info.context.services.field_types.update(id, input)

    @strawberry.mutation
    async def delete_field_type(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> bool:
        return await info.context.services.field_types.delete(id)
