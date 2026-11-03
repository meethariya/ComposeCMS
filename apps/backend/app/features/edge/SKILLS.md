# Edge Delivery Domain Skill

## Domain

The edge feature exposes already-published content from the independent edge
database. It contains snapshot models for published pages and items plus the
GraphQL document served to delivery applications.

## Invariants

- Read delivery content from edge repositories and published models, never from
  authoring Node, Item, or presentation services.
- `layout` accepts exactly one lookup: `id` or `path`. Validation belongs in the resolver.
- Published pages snapshot their complete presentation JSON. Published items
  provide fields and datasource metadata for page components.
- Datasource IDs are collected from nested placeholders before page GraphQL is
  assembled so they can be resolved in one repository query.
- Preserve route/context, placeholder/component, params, datasource, nested
  placeholder, field, and `publishedAt` serialization contracts.
- JSONB custom types validate values with their Pydantic models on read and write.
- Edge database changes require the edge Alembic environment and EdgeBase models.

## Source of Truth

- Models and typed JSONB fields: `models.py`, `pydantic_models.py`
- Edge queries: `repository.py`
- Page assembly and datasource hydration: `service.py`
- GraphQL delivery contract: `graphql.py`, `resolvers.py`

## Cross-feature Rules

- Publishing from authoring presentation data is owned by `../publisher`.
- Delivery output must remain compatible with
  `packages/nextjs/src/graphql/documents/getPage.graphql`.