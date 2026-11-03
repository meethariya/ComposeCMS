# Templates Domain Skill

## Domain

Templates define reusable item structure: field groups and fields live in the
content tree, templates may inherit from base templates, and a template may
provide or inherit a layout. Items, renderings, and placement validation consume
these effective definitions.

## Agent Guidance

This file describes the Template domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Use `TemplateUtil` and the template repositories for effective groups, fields,
  layouts, and inheritance checks. Do not replace them with ad-hoc relationship
  queries.
- Field groups and fields are tree nodes in the template hierarchy. A field must
  belong to a valid group; preserve the corresponding `NodeUtil` parent rules.
- Template fields refer to `FieldType`; default values must be validated against
  that type and the field's required/range/length/regex configuration.
- Base-template relationships have a persisted sort order. Preserve ordering and
  inspect effective-resolution code before changing inheritance or conflict
  precedence; do not infer precedence from the relationship alone.
- Template layout selection is consumed as an effective layout by items and
  placement validation. Verify those consumers when changing layout inheritance.

## Source of Truth

- Models and base-template relation: `models.py`
- Effective inheritance and field validation: `util.py`
- Persistence and effective queries: `repository.py`
- GraphQL/service behavior: `graphql.py`, `resolvers.py`, `service.py`
- Consumers: `items`, `rendering`, `placement`, and `layout` skills

## Recent Change Guidance

- Template service ordering is tested and must remain deterministic.
- Keep inherited field node IDs and effective-field resolution aligned with item
  and presentation behavior.
