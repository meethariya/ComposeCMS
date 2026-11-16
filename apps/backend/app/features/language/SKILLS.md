# Language Domain Skill

## Domain

The Language domain manages languages and their associated locales. A language
represents a language using its two-character code, name, and optional native
name. A locale represents a regional or localized variant associated with a
language through a required foreign key.

Languages and locales are independent authoring entities exposed through
GraphQL. Sites consume locales when configuring the languages/locales supported
by a site.

## Agent Guidance

This file describes the Language domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- A language has a unique, exactly two-character code. Preserve this
  validation in both create and update operations.
- A language has a required name and an optional native name. Preserve the
  distinction between an omitted update field and explicitly setting
  `native_name` to `None`.
- A locale must reference an existing language. Validate the language
  relationship before creating a locale or changing its associated language.
- Locale codes are unique across the locale table. Preserve the database
  uniqueness constraint when creating or updating locales.
- A locale belongs to exactly one language through `language_id`. Its
  `language` relationship is eagerly loaded using the existing joined
  relationship configuration.
- Language and locale lookups support both UUID and code. Preserve the
  existing `None` behavior when a record does not exist.
- Update inputs use Strawberry `UNSET` to distinguish omitted values from
  explicitly provided nullable values. Preserve the existing partial-update
  semantics, including ignoring empty or whitespace-only names.
- Language and locale GraphQL types are mapped from SQLAlchemy models through
  `mapper.py`. Keep model-to-type conversion consistent with the GraphQL
  contract.
- Services own transaction boundaries. Repositories must not commit or
  rollback transactions. Ensure successful create, update, and delete
  operations are persisted through the service layer.
- Deleting a language cascades to its associated locales through the
  database foreign key configured with `ON DELETE CASCADE`. Verify the
  resulting behavior before changing relationship or deletion semantics.

## Source of Truth

- Language and Locale models and relationships: `models.py`
- Input validation and GraphQL types: `graphql.py`
- Persistence and code-based queries: `repository.py`
- CRUD operations and transaction handling: `service.py`
- Model-to-GraphQL conversion: `mapper.py`
- GraphQL query and mutation entry points: `resolvers.py`
- Service registration and dependency wiring: `app/graphql/services.py`
- GraphQL schema composition: `app/graphql/schema.py`
- Service behavior and regression coverage: `apps/backend/tests/features/language/`

## Recent Change Guidance

- Language and locale services have pytest coverage for creation, retrieval,
  updates, missing records, and deletion. Preserve these behaviors when
  modifying the domain.
- Locale creation and reassignment must reject references to nonexistent
  languages using `NotFoundError`.
- Preserve partial-update behavior when working with Strawberry `UNSET`,
  `None`, and empty strings.
- When changing language or locale deletion, verify database persistence and
  cascade behavior. The current service deletion methods do not explicitly
  commit, which should be investigated against the backend transaction
  conventions.
- When changing the GraphQL contract, inspect both the feature resolvers and
  the composed schema to ensure queries and mutations remain registered.
