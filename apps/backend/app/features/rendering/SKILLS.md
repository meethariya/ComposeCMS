# Renderings Domain Skill

## Domain

A rendering is a content-tree component definition. It has a component name,
optional datasource and parameters templates, and a set of placeholders that it
may expose for nested placements.

## Agent Guidance

This file describes the Rendering domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Component names are validated and unique through `NodeUtil`; preserve that
  validation when creating or updating a rendering.
- Datasource and parameters template references are optional and distinct.
  Placement datasource validation is based on the rendering's datasource
  template, not its parameters template.
- The rendering-placeholder association determines which dynamic placeholders
  may be used beneath an instance of that rendering.
- Placement validation is authoritative for datasource/template compatibility
  and nested placeholder context. Read the `placement` skill before changing
  either contract.
- Copy behavior also creates a component name variant and preserves configured
  template/placeholder associations; inspect `service.py` before changing it.

## Source of Truth

- Model and associations: `models.py`
- Lifecycle and copy behavior: `service.py`
- GraphQL contract: `graphql.py`, `resolvers.py`, `mapper.py`
- Validation and placement use: `nodes` and `placement` skills

## Recent Change Guidance

- Rendering service behavior has focused pytest coverage. Keep component names,
  datasource templates, exposed placeholders, copy behavior, and not-found
  semantics stable.
