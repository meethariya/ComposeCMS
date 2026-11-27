# Sites Domain Skill

## Domain

A Site is a content-tree entity backed by a `Site` record linked one-to-one
with a `Node` whose type is `SITE`. It establishes the site context for
content items and publishing. A site has one required default locale and may
have additional locales associated through `SiteLocale` records.

The default locale and additional locales are deliberately separate concepts:
`Site.default_locale_id` stores the required default locale directly, while
the `SiteLocale` association stores only additional site locales.

## Agent Guidance

This file describes the Site domain and its intended invariants. It does not
replace the implementation. Inspect the current service, repository, models,
GraphQL contract, and tests before changing site behavior. If implementation and
this document disagree, investigate the discrepancy rather than silently
assuming either is correct.

Site behavior crosses the `nodes` and `language` features. Read those skills
when changing site creation, node hierarchy, locale behavior, or publishing
context.

## Invariants

- A site is represented by a `Node` of type `SITE` plus a `Site` record.
  Preserve the one-to-one uniqueness of `Site.node_id`.
- Site nodes can be created only beneath folders. The shared parent/child rule
  lives in `NodeUtil.ALLOWED_PARENT_TYPES`; do not bypass it in site resolvers.
- A site cannot be nested beneath another site. Preserve ancestor-site
  validation when creating a site and inspect the recursive ancestor lookup in
  `NodeRepository.get_ancestor_site` when changing tree behavior.
- Creating a SITE node through `NodeService.create` also creates its Site
  record. Its default locale prefers locale code `en-en`, falls back to the
  first available locale, and fails when no locales exist. Keep the node and
  feature record in the same transaction.
- The explicit `create_site` mutation accepts a `default_locale_id`; validate
  that the locale exists before persisting the site.
- Every site has exactly one required default locale. It is stored on
  `Site.default_locale_id` with a restrictive locale foreign key. Do not treat
  the default locale as an implicit `SiteLocale` association.
- `Site.locales` and the GraphQL `locales` field represent additional locales
  stored in `SiteLocale`. Adding an additional locale validates both records
  and rejects an existing association with `ConflictError`.
- Removing an additional locale removes only its `SiteLocale` association; it
  does not change the site's default locale. Default-locale changes go through
  the site update operation and cannot set the value to null.
- Site updates preserve Strawberry `UNSET` semantics: omitted fields remain
  unchanged, while an explicitly null default locale is rejected.
- Site copy is allowed only into a folder. It preserves the default locale and
  copies the additional `SiteLocale` associations to the new site.
- Site deletion goes through `NodeUtil.delete` for its node and relies on the
  configured database relationships/cascades for the Site records. The service
  owns the commit.
- Publishing a page requires an ancestor site. The publisher snapshots the
  site's default locale into the published page context; additional site
  locales are not substituted for that default.

## Source of Truth

- Site and SiteLocale models, foreign keys, and uniqueness: `models.py`
- Site GraphQL types and inputs: `graphql.py`
- Site lookup and association queries: `repository.py`
- CRUD, locale associations, default-locale selection, and copy: `service.py`
- Model-to-GraphQL mapping: `mapper.py`
- GraphQL entry points: `resolvers.py`
- SITE node creation and default-locale selection: `../nodes/service.py`
- Parent legality and ancestor-site lookup: `../nodes/util.py`,
  `../nodes/repository.py`
- Language/locale constraints: `../language`
- Published site context: `../publisher/service.py` and `../edge/pydantic_models.py`

## Recent Change Guidance

- Site service tests cover creation, ID/node/path lookup, invalid parents and
  locales, partial updates, deletion, and copy behavior. Preserve these
  contracts when changing the domain.
- Node-level SITE creation has separate tests for the `en-en` preference and
  first-locale fallback. Keep this behavior aligned with the seeder's locale
  setup.
- When changing locale associations, verify both the default-locale fields and
  the additional-locale list. They are not the same collection.
- When changing site ancestry or path behavior, verify that content items still
  resolve their ancestor site and that publishing uses the correct site context.
