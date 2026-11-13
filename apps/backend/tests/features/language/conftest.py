from collections.abc import AsyncIterator, Awaitable, Callable
from string import ascii_lowercase
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.language.graphql import (
    CreateLanguageInput,
    CreateLocaleInput,
    LanguageType,
    LocaleType,
)
from app.features.language.repository import LanguageRepository, LocaleRepository
from app.features.language.service import LanguageService, LocaleService

LanguageFactory = Callable[[], Awaitable[LanguageType]]
LocaleFactory = Callable[[UUID], Awaitable[LocaleType]]
LanguageCodeFactory = Callable[[], Awaitable[str]]


@pytest.fixture
def language_repository(db_session: AsyncSession) -> LanguageRepository:
    return LanguageRepository(db_session)


@pytest.fixture
def locale_repository(db_session: AsyncSession) -> LocaleRepository:
    return LocaleRepository(db_session)


@pytest.fixture
def language_service(language_repository: LanguageRepository) -> LanguageService:
    return LanguageService(language_repository)


@pytest.fixture
def locale_service(
    locale_repository: LocaleRepository, language_repository: LanguageRepository
) -> LocaleService:
    return LocaleService(locale_repository, language_repository)


@pytest.fixture
def unused_language_code(language_service: LanguageService) -> LanguageCodeFactory:
    async def create() -> str:
        start = uuid4().int % (len(ascii_lowercase) ** 2)
        for offset in range(len(ascii_lowercase) ** 2):
            value = (start + offset) % (len(ascii_lowercase) ** 2)
            code = (
                ascii_lowercase[value // len(ascii_lowercase)]
                + ascii_lowercase[value % len(ascii_lowercase)]
            )
            if await language_service.get_by_code(code) is None:
                return code
        raise RuntimeError("No unused two-letter language codes remain")

    return create


@pytest.fixture
async def create_language(
    db_session: AsyncSession,
    language_repository: LanguageRepository,
    language_service: LanguageService,
    unused_language_code: LanguageCodeFactory,
) -> AsyncIterator[LanguageFactory]:
    created_ids: list[UUID] = []

    async def create() -> LanguageType:
        language = await language_service.create(
            CreateLanguageInput(
                name=f"Test language {uuid4().hex}",
                native_name=f"Native language {uuid4().hex}",
                code=await unused_language_code(),
            )
        )
        created_ids.append(language.id)
        return language

    yield create

    for language_id in created_ids:
        language = await language_repository.get_by_id(language_id)
        if language is not None:
            await language_service.delete(language_id)
    await db_session.commit()


@pytest.fixture
async def create_locale(
    db_session: AsyncSession,
    create_language: LanguageFactory,
    locale_repository: LocaleRepository,
    locale_service: LocaleService,
) -> AsyncIterator[LocaleFactory]:
    del create_language
    created_ids: list[UUID] = []

    async def create(language_id: UUID) -> LocaleType:
        locale = await locale_service.create(
            CreateLocaleInput(
                language_id=language_id,
                code=f"l-{uuid4().hex}",
                name=f"Test locale {uuid4().hex}",
            )
        )
        created_ids.append(locale.id)
        return locale

    yield create

    for locale_id in created_ids:
        locale = await locale_repository.get_by_id(locale_id)
        if locale is not None:
            await locale_service.delete(locale_id)
    await db_session.commit()
