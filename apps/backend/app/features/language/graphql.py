from datetime import datetime
from uuid import UUID

import strawberry

from app.core.exceptions import ValidationError


@strawberry.type(name="Language")
class LanguageType:
    id: UUID

    name: str
    native_name: str | None
    code: str

    created_at: datetime
    updated_at: datetime


@strawberry.type(name="Locale")
class LocaleType:
    id: UUID

    language_id: UUID
    language: LanguageType

    code: str
    name: str

    created_at: datetime
    updated_at: datetime


@strawberry.input
class CreateLanguageInput:
    name: str
    native_name: str | None = strawberry.UNSET
    code: str

    def __post_init__(self):
        if len(self.code.strip()) != 2:
            raise ValidationError("Language code should be exactly of 2 characters")


@strawberry.input
class CreateLocaleInput:
    language_id: UUID
    code: str
    name: str


@strawberry.input
class UpdateLanguageInput:
    name: str | None = strawberry.UNSET
    native_name: str | None = strawberry.UNSET
    code: str | None = strawberry.UNSET

    def __post_init__(self):
        if self.code is None:
            return

        if len(self.code.strip()) != 2:
            raise ValidationError("Language code should be exactly of 2 characters")


@strawberry.input
class UpdateLocaleInput:
    language_id: UUID | None = strawberry.UNSET
    code: str | None = strawberry.UNSET
    name: str | None = strawberry.UNSET
