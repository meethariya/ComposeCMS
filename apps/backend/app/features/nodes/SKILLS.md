# Nodes Domain Skill

## Domain

`Node` is the shared content-tree record for folders and typed CMS entities. It
owns names, display names, parent relationships, paths, and sort order. Feature
records such as items, templates, media, renderings, placeholders, and layouts
refer to their node.

## Agent Guidance

This file describes the Nodes domain and its intended invariants.

It does not replace the implementation. Always inspect the current code
before relying on a rule documented here. If the implementation and this
document disagree, treat the discrepancy as something to investigate rather
than silently assuming either one is correct.

## Invariants

- Use `NodeUtil` for tree creation, name/path validation, rename, move, copy
  naming, and deletion. Do not reimplement tree behavior in a feature resolver.
- Parent/child legality is centralized in `NodeUtil.ALLOWED_PARENT_TYPES`.
  Currently only folders can be roots; items may be children of folders or items,
  and the other registered entity types have their own allowed parents.
- Sibling names are unique. Renaming and moving must update descendant paths;
  moving a root or moving a node below its own descendant is rejected.
- Node-type creation can require creating the corresponding feature model in the
  same operation. Inspect `NodeService.create` and admin
  `src/utils/nodeTypeConfig.ts` before adding or changing a node type.
- Media node deletion also invokes Cloudinary deletion through `NodeUtil.delete`.
  Preserve its explicit error behavior and service transaction boundary.

## Source of Truth

- Tree model and constraints: `models.py`
- Tree and path operations: `util.py`
- GraphQL and service behavior: `graphql.py`, `resolvers.py`, `service.py`
- Feature-model registration and copy: `service.py`, feature services, and
  `app/core/CopyableService.py`
- Cross-application registration: admin `src/utils/nodeTypeConfig.ts`

When tree behavior changes, inspect all callers and affected feature skills;
these are shared domain operations, not node-only behavior.

## Recent Change Guidance

- Presentation and publishing flows must not weaken authoring node validation.
  Inspect publisher, presentation, edge, and admin node registration before
  adding or changing node behavior.
