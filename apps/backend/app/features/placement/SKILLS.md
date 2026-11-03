# Placements Domain Skill

## Domain

A placement is an authored instance of a rendering on an item, at a placeholder
key, with optional datasource/parameters and a position within that item and
placeholder context.

## Agent Guidance

This file describes the Placement domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Validate the item, rendering, placeholder context, datasource, and ordering in
  `PlacementUtil`; do not move these rules into resolvers or bypass the utility.
- Root placeholder keys must be present in the item's effective layout. A
  dynamic/nested key carries parent-placement context; preserve the separator and
  key parsing conventions in `app/core/validators.py`.
- A placeholder's allowed-renderings list restricts placements when non-empty.
  Nested placeholder membership is checked against the parent placement's
  rendering, and the parent placement must be on the same item.
- A rendering with a datasource template requires a datasource; a rendering
  without one rejects a datasource. The datasource item's template must inherit
  from the required datasource template.
- Ordering is scoped by item and placeholder key and uses the existing
  gap-based sort order (`PLACEMENT_SORT_GAP`), with rebalancing when gaps are
  exhausted. Do not replace this with contiguous or independently calculated
  ordering without an explicit design decision.
- Anchor placements for positional insertion must be in the same item and
  placeholder context. Item changes require associated placeholder/order
  details; verify exact update rules in `PlacementUtil`.
- Services own commit boundaries; repositories and utilities do not commit.

## Source of Truth

- Cross-entity validation and ordering: `util.py`
- Persisted constraints and fields: `models.py`
- Public API and transaction boundary: `graphql.py`, `resolvers.py`, `service.py`
- Related domain rules: `items`, `rendering`, `placeholder`, `layout`, and
  `templates` skills

## Recent Change Guidance

- Placement creation and movement support position-aware inserts and nested
  placeholder contexts. Preserve gap ordering, anchor validation, copy behavior,
  and UI GraphQL contracts.
