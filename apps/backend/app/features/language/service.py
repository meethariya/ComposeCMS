from uuid import UUID

from strawberry import UNSET

from app.core.exceptions import NotFoundError

from .graphql import (
    CreateLanguageInput,
    CreateLocaleInput,
    LanguageType,
    LocaleType,
    UpdateLanguageInput,
    UpdateLocaleInput,
)
from .mapper import language_model_to_type, locale_model_to_type
from .models import Language, Locale
from .repository import LanguageRepository, LocaleRepository


class LanguageService:
    def __init__(self, language_repository: LanguageRepository):
        self.language_repository = language_repository

    async def create(self, input: CreateLanguageInput) -> LanguageType:
        language = await self.language_repository.create(
            Language(
                code=input.code,
                name=input.name,
                native_name=input.native_name,
            )
        )
        await self.language_repository.db.commit()
        return language_model_to_type(language)

    async def get_all(self) -> list[LanguageType]:
        languages = await self.language_repository.get_all()
        return [language_model_to_type(language) for language in languages]

    async def get_by_id(self, id: UUID) -> LanguageType | None:
        language = await self.language_repository.get_by_id(id)
        if language is None:
            return language
        return language_model_to_type(language)

    async def get_by_code(self, code: str) -> LanguageType | None:
        language = await self.language_repository.get_by_code(code)
        if language is None:
            return language
        return language_model_to_type(language)

    async def update(self, id: UUID, input: UpdateLanguageInput) -> LanguageType | None:
        language = await self.language_repository.get_by_id(id)
        if language is None:
            return None

        if input.name is not None and input.name is not UNSET and len(input.name.strip()) > 0:
            language.name = input.name.strip()
        if input.native_name is not UNSET:
            language.native_name = input.native_name
        if input.code is not None and input.code is not UNSET:
            language.code = input.code
        language = await self.language_repository.update(language)
        await self.language_repository.db.commit()
        return language_model_to_type(language)

    async def delete(self, id: UUID) -> bool:
        language = await self.language_repository.get_by_id(id)
        if language is None:
            return False
        await self.language_repository.delete(language)
        await self.language_repository.db.commit()
        return True


class LocaleService:
    def __init__(
        self, locale_repository: LocaleRepository, language_repository: LanguageRepository
    ):
        self.locale_repository = locale_repository
        self.language_repository = language_repository

    async def create(self, input: CreateLocaleInput) -> LocaleType:
        language = await self.language_repository.get_by_id(input.language_id)
        if language is None:
            raise NotFoundError("Language not found", id=f"{input.language_id}")
        locale = await self.locale_repository.create(
            Locale(code=input.code, name=input.name, language_id=language.id)
        )
        await self.locale_repository.db.commit()
        return locale_model_to_type(locale)

    async def get_all(self) -> list[LocaleType]:
        locales = await self.locale_repository.get_all()
        return [locale_model_to_type(locale) for locale in locales]

    async def get_by_id(self, id: UUID) -> LocaleType | None:
        locale = await self.locale_repository.get_by_id(id)
        if locale is None:
            return locale
        return locale_model_to_type(locale)

    async def get_by_code(self, code: str) -> LocaleType | None:
        locale = await self.locale_repository.get_by_code(code)
        if locale is None:
            return locale
        return locale_model_to_type(locale)

    async def update(self, id: UUID, input: UpdateLocaleInput) -> LocaleType | None:
        locale = await self.locale_repository.get_by_id(id)
        if locale is None:
            return None

        if input.name is not None and input.name is not UNSET and len(input.name.strip()) > 0:
            locale.name = input.name.strip()
        if input.language_id is not None and input.language_id is not UNSET:
            language = await self.language_repository.get_by_id(input.language_id)
            if language is None:
                raise NotFoundError("Language not found", id=f"{input.language_id}")
            locale.language_id = language.id
        if input.code is not None and input.code is not UNSET:
            locale.code = input.code
        locale = await self.locale_repository.update(locale)
        await self.locale_repository.db.commit()
        return locale_model_to_type(locale)

    async def delete(self, id: UUID) -> bool:
        locale = await self.locale_repository.get_by_id(id)
        if locale is None:
            return False
        await self.locale_repository.delete(locale)
        await self.locale_repository.db.commit()
        return True
