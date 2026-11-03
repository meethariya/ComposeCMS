# Field Types Domain Skill

## Domain

Field types define the named value kind and storage representation available to
template fields. Template fields reference a field type; item field values are
validated using that field type and the field's validation configuration.

## Agent Guidance

This file describes the Field Types domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- A field type's `name` is unique, and `storage_type` is a persisted enum. Keep
  both the database constraint and GraphQL input/type contract in view.
- Field value semantics are shared through the core field validation helpers.
  Check `app/core/field_types/` and `app/core/validators.py` before adding or
  changing supported types or storage behavior.
- Template fields reference field types; inspect foreign-key behavior and
  dependent template/item-field paths before changing or deleting field types.
- Do not assume changing a field type's storage type converts existing values.
  Verify and explicitly handle data compatibility if a change requires it.

## Source of Truth

- Persisted definition: `models.py`
- GraphQL contract: `graphql.py`
- CRUD behavior: `service.py`, `repository.py`, `resolvers.py`
- Value validation/storage rules: `app/core/field_types/` and
  `app/core/validators.py`
- Consumers: `templates` and `items` feature skills and implementations

## Recent Change Guidance

- Service behavior has focused pytest coverage. Preserve ordering, create/update
  validation, storage semantics, and not-found behavior.
