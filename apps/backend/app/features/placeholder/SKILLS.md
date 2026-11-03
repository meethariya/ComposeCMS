# Placeholders Domain Skill

## Domain

A placeholder is a globally keyed insertion point. Layouts associate placeholders
with pages, renderings associate placeholders with rendering definitions, and
placements use the key to locate a valid presentation location.

## Agent Guidance

This file describes the Placeholder domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Placeholder keys are unique and validated through `NodeUtil`; changing a key
  affects layout associations and placement lookup semantics.
- An empty allowed-renderings set means there is no allow-list restriction;
  otherwise placement creation must use a rendering in that set.
- A placeholder must belong to the item's effective layout for a root placement.
  For nested placements, the key identifies a placeholder exposed by the parent
  rendering and the parent placement must belong to the same item.
- Copying a placeholder generates and validates a distinct key and carries its
  allowed-rendering associations. Do not assume all references to the original
  key should be rewritten.

## Source of Truth

- Model and allowed-rendering relation: `models.py`
- Key, CRUD, and copy behavior: `service.py`
- GraphQL contract and mapping: `graphql.py`, `resolvers.py`, `mapper.py`
- Layout/rendering membership and placement rules: `layout`, `rendering`, and
  `placement` skills

## Recent Change Guidance

- Placeholder service behavior has focused pytest coverage. Preserve keys,
  allowed-renderings relationships, layout membership, ordering, and nested
  presentation keys.
