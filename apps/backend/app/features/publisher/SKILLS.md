# Publishing Domain Skill

## Domain

The publisher feature owns authoring-side publication jobs and conversion of
authoring pages/items into edge delivery snapshots.

## Invariants

- Publishing jobs and batches are separate persisted records with GraphQL create,
  query, and status operations.
- Publication resolves the selected node/item and generates presentation data
  through authoring presentation services.
- Preserve page paths and published item relationships in edge records.
- Repeated publishing updates/refreshes the existing snapshot safely.
- Jobs retain item and batch context for admin status/detail views.
- Mapper/service/repository boundaries mirror other backend features: services
  own publication orchestration and repositories do not commit.
- Publication data belongs to the edge database and uses edge migrations.

## Source of Truth

- Persistence: `models.py`
- GraphQL jobs and mutations: `graphql.py`, `resolvers.py`
- Authoring-to-edge mapping: `mapper.py`
- Publication orchestration: `service.py`
- Edge writes/queries: `repository.py`

## Cross-feature Rules

- Presentation composition comes from `../presentation`.
- Snapshot consumption belongs to `../edge`.
- Publishing actions from a node context menu must preserve node type and
  authoring GraphQL contracts used by the admin.