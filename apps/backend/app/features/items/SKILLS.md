# Items Domain Skill

## Domain

An item is a content-tree node backed by an `Item` record and a required template.
Its authored values are stored as `ItemField` records keyed by the item and
template field.

## Agent Guidance

This file describes the Item domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Use `NodeUtil` for item node creation, updates, copy, and deletion.
- An item has one template. Its effective groups and fields come from
  `TemplateUtil`; do not treat only the item's direct template fields as its
  complete schema.
- Validate authored values against the referenced template field's field type
  and validation settings using the shared core validator.
- An item field is unique per `(item_id, template_field_id)`. Keep field updates
  and creation consistent with that constraint.
- Effective field output combines inherited template definitions with any
  authored item value. Preserve current behavior for unset values and defaults;
  verify mapping and resolver behavior before changing it.
- The item GraphQL type exposes effective `groups`, `layout`, and `presentation`.
  Presentation context reuses the item's effective groups, while its
  placeholders come from the effective layout; preserve the distinction that
  presentation is `None` when no effective layout exists. See the `presentation`
  skill before changing this composition or its GraphQL contract.
- Item copying creates a new node/item and copies authored item-field records.
  Preserve transaction handling and do not mutate the source item.

## Source of Truth

- Models and uniqueness: `models.py`
- Create/update/effective fields/copy: `service.py`
- GraphQL contract and mapping: `graphql.py`, `resolvers.py`, `mapper.py`
- Template inheritance and value rules: `templates` and `field_types` skills
- Presentation field groups and effective layout use: `presentation` skill
- Placement datasource and validation rules: `placement` skill

## Recent Change Guidance

- Effective template-field resolution must preserve template-field node IDs when
  inherited or resolved fields are mapped to GraphQL or presentation output.
- Add regression coverage when template inheritance, field identity, or
  presentation mapping changes.
