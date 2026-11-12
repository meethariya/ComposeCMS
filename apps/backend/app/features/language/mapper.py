from .graphql import LanguageType, LocaleType
from .models import Language, Locale


def language_model_to_type(language: Language) -> LanguageType:
    return LanguageType(
        id=language.id,
        code=language.code,
        name=language.name,
        native_name=language.native_name,
        created_at=language.created_at,
        updated_at=language.updated_at,
    )


def locale_model_to_type(locale: Locale) -> LocaleType:
    return LocaleType(
        id=locale.id,
        name=locale.name,
        language_id=locale.language_id,
        language=language_model_to_type(locale.language),
        code=locale.code,
        updated_at=locale.updated_at,
        created_at=locale.created_at,
    )
