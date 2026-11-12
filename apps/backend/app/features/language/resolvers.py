from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.core.exceptions import ValidationError

if TYPE_CHECKING:
    from app.graphql.context import Context

from .graphql import (
    CreateLanguageInput,
    CreateLocaleInput,
    LanguageType,
    LocaleType,
    UpdateLanguageInput,
    UpdateLocaleInput,
)


@strawberry.type
class LanguageQuery:
    @strawberry.field
    async def languages(self, info: Info["Context"]) -> list["LanguageType"]:
        return await info.context.services.language.get_all()

    @strawberry.field
    async def language(
        self,
        info: Info["Context"],
        id: UUID | None = strawberry.UNSET,
        code: str | None = strawberry.UNSET,
    ) -> "LanguageType | None":
        if id:
            return await info.context.services.language.get_by_id(id)
        if code:
            return await info.context.services.language.get_by_code(code)
        else:
            raise ValidationError("Provide either ID or Code")


@strawberry.type
class LanguageMutation:
    @strawberry.mutation
    async def create_language(
        self,
        info: Info["Context"],
        input: "CreateLanguageInput",
    ) -> "LanguageType":
        return await info.context.services.language.create(input)

    @strawberry.mutation
    async def update_language(
        self,
        info: Info["Context"],
        id: UUID,
        input: "UpdateLanguageInput",
    ) -> "LanguageType | None":
        return await info.context.services.language.update(id, input)

    @strawberry.mutation
    async def delete_language(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> bool:
        return await info.context.services.language.delete(id)


@strawberry.type
class LocaleQuery:
    @strawberry.field
    async def locales(self, info: Info["Context"]) -> list["LocaleType"]:
        return await info.context.services.locale.get_all()

    @strawberry.field
    async def locale(
        self,
        info: Info["Context"],
        id: UUID | None = strawberry.UNSET,
        code: str | None = strawberry.UNSET,
    ) -> "LocaleType | None":
        if id:
            return await info.context.services.locale.get_by_id(id)
        if code:
            return await info.context.services.locale.get_by_code(code)
        else:
            raise ValidationError("Provide either ID or Code")


@strawberry.type
class LocaleMutation:
    @strawberry.mutation
    async def create_locale(
        self,
        info: Info["Context"],
        input: "CreateLocaleInput",
    ) -> "LocaleType":
        return await info.context.services.locale.create(input)

    @strawberry.mutation
    async def update_locale(
        self,
        info: Info["Context"],
        id: UUID,
        input: "UpdateLocaleInput",
    ) -> "LocaleType | None":
        return await info.context.services.locale.update(id, input)

    @strawberry.mutation
    async def delete_locale(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> bool:
        return await info.context.services.locale.delete(id)
