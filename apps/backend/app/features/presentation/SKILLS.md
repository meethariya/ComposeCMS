# Presentation Domain Skill

## Domain

A presentation is a read-only GraphQL projection of an item's route, effective
field groups, effective layout placeholders, and authored rendering placements.
It is assembled from item, template, layout, rendering, and placement data; it
does not have its own persisted model.

## Agent Guidance

This file describes the Presentation domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Presentation is exposed as the `presentation` field on an item, not as a
  standalone root query. Preserve that GraphQL contract and obtain services
  through `info.context.services`.
- A missing item raises `NotFoundError`. An item whose template has no effective
  layout returns `None` for its presentation; preserve the distinction.
- Context field groups come from the item's effective template fields. Resolve
  them through `ItemUtil` rather than assembling only directly authored
  template definitions.
- Root presentation placeholders come from the item's effective layout.
  Rendering placements are fetched for each placeholder in placement sort
  order; preserve the repository's ordering.
- Nested placeholders are derived from the placed rendering's configured
  placeholders. Build their dynamic keys with `PlacementUtil` and fetch
  placements for the same item; recurse to preserve the authored tree.
- Include the placement's datasource and params in its presentation rendering.
  The GraphQL `rendering` field resolves rendering details by component name
  through the rendering service and raises `NotFoundError` if it cannot find
  the rendering.
- Keep this feature read-only. It composes existing item, layout, rendering,
  placeholder, and placement behavior; validation and placement authoring rules
  remain owned by those domains.

## Source of Truth

- Presentation composition and recursive placeholder traversal: `service.py`
- GraphQL output types and rendering-field resolution: `graphql.py`
- Item GraphQL field exposing presentation: `../items/graphql.py`
- Effective item fields and layout: `../items/util.py`, `../templates`
- Dynamic placeholder keys and placement ordering: `../placement`
- Related domain rules: `items`, `layout`, `placement`, and `rendering` skills

## Recent Change Guidance

- Presentation JSON is also the composition shape stored for published pages.
  Keep route, context, placeholders, components, datasources, params, nested
  placeholders, and field values aligned with the edge delivery contract.
