# Layouts Domain Skill

## Domain

A layout is a content-tree definition associated with an ordered set of
placeholders. Templates select layouts directly or through effective inheritance;
items use the resulting effective layout when validating their presentation.

## Agent Guidance

This file describes the Layout domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Layout-placeholder membership is persisted as an association with `sort_order`.
  Preserve ordering and use repository behavior when replacing associations.
- Layouts are attached to templates; the effective layout is resolved through
  template domain logic, not by looking only at the direct template's `layout_id`.
- A root placement placeholder must be among the item's effective layout
  placeholders. The `placement` feature enforces this rule.
- Layout copy duplicates the layout record and its placeholder associations for a
  new node. Inspect copy/delete behavior and constraints before changing
  membership semantics.

## Source of Truth

- Layout and ordered association models: `models.py`
- Association persistence and CRUD/copy: `repository.py`, `service.py`
- GraphQL contract: `graphql.py`, `resolvers.py`, `mapper.py`
- Effective layout resolution: `templates` skill and `TemplateUtil`
- Placement validation: `placement` skill

## Recent Change Guidance

- Layout service behavior has focused pytest coverage. Preserve effective layout
  resolution, placeholder ordering, repository replacement, and transactions.
