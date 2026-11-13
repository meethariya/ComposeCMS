from collections.abc import Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from strawberry import UNSET

from app.core.exceptions import NotFoundError
from app.features.language.graphql import (
    CreateLocaleInput,
    LanguageType,
    LocaleType,
    UpdateLanguageInput,
    UpdateLocaleInput,
)
from app.features.language.service import LanguageService, LocaleService

LanguageFactory = Callable[[], Awaitable[LanguageType]]
LocaleFactory = Callable[[UUID], Awaitable[LocaleType]]
LanguageCodeFactory = Callable[[], Awaitable[str]]


class TestLanguageService:
    async def test_create_and_get_by_id_and_code(
        self,
        language_service: LanguageService,
        create_language: LanguageFactory,
    ) -> None:
        created = await create_language()

        by_id = await language_service.get_by_id(created.id)
        by_code = await language_service.get_by_code(created.code)

        assert by_id is not None
        assert by_id.id == created.id
        assert by_code is not None
        assert by_code.id == created.id
        assert by_code.name == created.name
        assert by_code.native_name == created.native_name

    async def test_get_all_includes_created_languages(
        self,
        language_service: LanguageService,
        create_language: LanguageFactory,
    ) -> None:
        first = await create_language()
        second = await create_language()

        languages = await language_service.get_all()

        assert {language.id for language in languages} >= {first.id, second.id}

    async def test_get_by_id_and_code_return_none_for_missing_records(
        self,
        language_service: LanguageService,
        unused_language_code: LanguageCodeFactory,
    ) -> None:
        assert await language_service.get_by_id(uuid4()) is None
        assert await language_service.get_by_code(await unused_language_code()) is None

    async def test_update_changes_fields_and_preserves_omitted_or_empty_values(
        self,
        language_service: LanguageService,
        create_language: LanguageFactory,
        unused_language_code: LanguageCodeFactory,
    ) -> None:
        language = await create_language()
        new_code = await unused_language_code()

        updated = await language_service.update(
            language.id,
            UpdateLanguageInput(
                name="  Updated name  ", native_name="Updated native", code=new_code
            ),
        )

        assert updated is not None
        assert updated.name == "Updated name"
        assert updated.native_name == "Updated native"
        assert updated.code == new_code

        unchanged_input = UpdateLanguageInput(name=UNSET, native_name=UNSET, code=None)
        unchanged_input.code = UNSET
        unchanged = await language_service.update(language.id, unchanged_input)
        assert unchanged is not None
        assert unchanged.name == "Updated name"
        assert unchanged.native_name == "Updated native"
        assert unchanged.code == new_code

        nullable = await language_service.update(
            language.id, UpdateLanguageInput(name=None, native_name=None, code=None)
        )
        assert nullable is not None
        assert nullable.name == "Updated name"
        assert nullable.native_name is None
        assert nullable.code == new_code

    async def test_update_returns_none_for_missing_language(
        self, language_service: LanguageService
    ) -> None:
        assert await language_service.update(uuid4(), UpdateLanguageInput(code=None)) is None

    async def test_delete_returns_false_for_missing_and_deletes_existing_language(
        self,
        language_service: LanguageService,
        create_language: LanguageFactory,
    ) -> None:
        assert await language_service.delete(uuid4()) is False

        language = await create_language()
        assert await language_service.delete(language.id) is True
        assert await language_service.get_by_id(language.id) is None


class TestLocaleService:
    async def test_create_and_get_by_id_and_code(
        self,
        locale_service: LocaleService,
        create_language: LanguageFactory,
        create_locale: LocaleFactory,
    ) -> None:
        language = await create_language()
        created = await create_locale(language.id)

        by_id = await locale_service.get_by_id(created.id)
        by_code = await locale_service.get_by_code(created.code)

        assert by_id is not None
        assert by_id.id == created.id
        assert by_id.language_id == language.id
        assert by_id.language.id == language.id
        assert by_code is not None
        assert by_code.id == created.id
        assert by_code.name == created.name

    async def test_create_raises_not_found_for_missing_language(
        self, locale_service: LocaleService
    ) -> None:
        with pytest.raises(NotFoundError) as error:
            await locale_service.create(
                CreateLocaleInput(language_id=uuid4(), code=f"l-{uuid4().hex}", name="Missing")
            )

        assert error.value.message == "Language not found"

    async def test_get_all_includes_created_locales(
        self,
        locale_service: LocaleService,
        create_language: LanguageFactory,
        create_locale: LocaleFactory,
    ) -> None:
        language = await create_language()
        first = await create_locale(language.id)
        second = await create_locale(language.id)

        locales = await locale_service.get_all()

        assert {locale.id for locale in locales} >= {first.id, second.id}

    async def test_get_by_id_and_code_return_none_for_missing_records(
        self, locale_service: LocaleService
    ) -> None:
        assert await locale_service.get_by_id(uuid4()) is None
        assert await locale_service.get_by_code(f"missing-{uuid4().hex}") is None

    async def test_update_changes_fields_and_preserves_omitted_or_empty_values(
        self,
        locale_service: LocaleService,
        create_language: LanguageFactory,
        create_locale: LocaleFactory,
    ) -> None:
        language = await create_language()
        other_language = await create_language()
        locale = await create_locale(language.id)
        new_code = f"u-{uuid4().hex}"

        updated = await locale_service.update(
            locale.id,
            UpdateLocaleInput(
                name="  Updated locale  ",
                language_id=other_language.id,
                code=new_code,
            ),
        )

        assert updated is not None
        assert updated.name == "Updated locale"
        assert updated.language_id == other_language.id
        assert updated.code == new_code

        unchanged = await locale_service.update(
            locale.id,
            UpdateLocaleInput(name="   ", language_id=UNSET, code=UNSET),
        )
        assert unchanged is not None
        assert unchanged.name == "Updated locale"
        assert unchanged.language_id == other_language.id
        assert unchanged.code == new_code

        nullable = await locale_service.update(
            locale.id,
            UpdateLocaleInput(name=None, language_id=None, code=None),
        )
        assert nullable is not None
        assert nullable.name == "Updated locale"
        assert nullable.language_id == other_language.id
        assert nullable.code == new_code

    async def test_update_raises_not_found_for_missing_language(
        self,
        locale_service: LocaleService,
        create_language: LanguageFactory,
        create_locale: LocaleFactory,
    ) -> None:
        language = await create_language()
        locale = await create_locale(language.id)
        missing_language_id = uuid4()

        with pytest.raises(NotFoundError) as error:
            await locale_service.update(
                locale.id, UpdateLocaleInput(language_id=missing_language_id)
            )

        assert error.value.message == "Language not found"
        assert error.value.extensions is not None
        assert error.value.extensions["id"] == str(missing_language_id)

    async def test_update_returns_none_for_missing_locale(
        self, locale_service: LocaleService
    ) -> None:
        assert await locale_service.update(uuid4(), UpdateLocaleInput()) is None

    async def test_delete_returns_false_for_missing_and_deletes_existing_locale(
        self,
        locale_service: LocaleService,
        create_language: LanguageFactory,
        create_locale: LocaleFactory,
    ) -> None:
        assert await locale_service.delete(uuid4()) is False

        language = await create_language()
        locale = await create_locale(language.id)
        assert await locale_service.delete(locale.id) is True
        assert await locale_service.get_by_id(locale.id) is None
