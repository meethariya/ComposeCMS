# Publishing Domain Skill

## Domain

The publisher feature owns authoring-side publish batches and jobs, converts
authored items and presentation into delivery snapshots, and runs background
workers that write to the separate edge database.

A publish job targets one item. A publish batch groups jobs created by a
multi-item publish request. The edge feature owns the persisted delivery models
and their read API; the publisher owns orchestration and authoring-side job
state.

## Agent Guidance

This file describes the Publishing domain and its intended invariants. It does
not replace the implementation. Inspect the current service, repository, worker,
worker manager, database sessions, and tests before changing publishing
behavior. Treat authoring and edge persistence as separate transaction domains.

For changes to the published page shape, also read the `presentation` and
`edge` skills. For item, datasource, site, or placement changes, read the
corresponding feature skills.

## Invariants

### Job creation and scope

- Publish requests accept an item ID, a node ID, or an item path. Only items and
  folders are publishable targets.
- Publishing a folder requires `include_children=True`; it creates a batch
  containing jobs for descendant items. Publishing an item with
  `include_children=True` also includes its descendant items in the batch.
- A single-item publish without children creates one job without a batch.
- Preserve `include_datasources` on every created job. It controls whether
  datasource items referenced by the item's presentation are also published.
- A page with no effective layout is published as an item/datasource only. A
  page with an effective layout produces a published page snapshot and a
  published item snapshot for the page's own fields.
- Publishing a page requires it to belong to a Site. The page snapshot includes
  route, page context, template/layout metadata, site metadata and the site's
  default locale, plus the recursively composed placeholder/component tree.

### Snapshot composition

- Presentation data comes from the authoring item, effective template fields,
  effective layout, rendering definitions, placeholders, and placements. Do not
  create a second presentation authoring model.
- Preserve placeholder and component ordering, nested dynamic placeholder keys,
  rendering component names, placement IDs, params, and datasource IDs.
- Image field values that reference a CMS media record are enriched with the
  stored Cloudinary delivery metadata during publishing. Keep the media lookup
  and serialized field contract aligned with the edge Pydantic models.
- When `include_datasources` is enabled, publish the datasource items referenced
  by the page's placements as `PublishedItem` snapshots. Do not assume
  datasource snapshots are always refreshed when the flag is false.
- Repeated publishing updates existing published page/item snapshots rather
  than creating duplicate records. Preserve uniqueness by source item and
  published path.

### Worker lifecycle and transactions

- Workers claim queued jobs through the repository's row-locking query using
  `FOR UPDATE SKIP LOCKED`. Preserve atomic claiming so concurrent workers do
  not process the same queued job.
- The claim operation changes the job to `RUNNING`, sets `started_at`, and
  commits the claim before processing.
- Worker count and polling interval are configured through application
  settings. Keep worker startup and shutdown integrated with the FastAPI
  application lifespan.
- The worker uses separate authoring and edge database sessions. Publish
  snapshot writes are committed to the edge database before authoring-side
  publish metadata and final job status are committed. Do not collapse these
  sessions into one transaction.
- A successful job becomes `COMPLETED`, clears its error, and receives
  `completed_at`. A processing error before the edge commit rolls back the
  work and marks the job `FAILED` with its error and completion timestamp.
- If an error occurs after the edge transaction has committed, preserve the
  failure/recovery behavior. Do not mark the job failed as though no delivery
  data was written; inspect the worker's commit-boundary handling before
  changing it.
- On manager startup, previously `RUNNING` jobs are requeued. On graceful
  shutdown, active jobs are cancelled and requeued. Preserve this recovery
  behavior and its transaction boundaries.
- Do not assume `FAILED` jobs are automatically retried. Current automatic
  recovery targets jobs left in `RUNNING`.

### Job monitoring

- Job states are `QUEUED`, `RUNNING`, `COMPLETED`, and `FAILED`.
- Preserve the job/batch/item relationships and the GraphQL contract used by
  the admin job monitor.
- Job queries support filtering by search text, status, and datasource
  inclusion; sorting by status, datasource inclusion, or creation time; and
  cursor-based pagination.
- Pagination cursors are signed and bound to the normalized filter/sort query.
  Preserve cursor validation, stable tie-breaking by job ID, page-size
  validation, and the total-count snapshot carried by the cursor.

## Source of Truth

- Job and batch persistence: `models.py`
- Job/batch GraphQL types, filters, sorting, and pagination inputs: `graphql.py`
- Job creation, snapshot mapping, cursor handling, and orchestration: `service.py`
- Job claiming, requeueing, filtering, sorting, and page queries: `repository.py`
- Worker processing and commit-boundary behavior: `worker.py`
- Worker startup, shutdown, and interrupted-job recovery: `worker_manager.py`
- GraphQL queries and publish mutation: `resolvers.py`
- Published snapshot models and delivery contract: `../edge`
- Authoring presentation composition: `../presentation`

## Recent Change Guidance

- Worker tests cover successful publishing, datasource publication, concurrent
  job claiming, worker lifecycle, and restart behavior. Crash-recovery tests
  exercise process termination at claim and cross-database commit boundaries.
  Preserve these tests when changing worker orchestration.
- Job-list tests and admin integration depend on the filter/sort/pagination
  contract. When changing cursor payloads or query normalization, update
  regression coverage and the admin consumer together.
- When changing the published page shape, verify both the Pydantic snapshot
  model and the edge GraphQL/SDK contract. A publisher-only change is not
  sufficient.
