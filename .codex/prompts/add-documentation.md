# Add ComposeCMS Documentation

Create or improve documentation for the ComposeCMS feature provided as the first argument.

**Feature:** `$1`

Documentation must cover both the backend implementation and the admin implementation when the feature exists in both applications.

## Guidance Layers

Follow repository and application rules in the applicable `AGENTS.md` files. For
a backend feature, read `apps/backend/app/features/$1/SKILLS.md` and the skills
of any directly related backend features. Treat skills as domain context and
verify their claims against current source code.

This prompt is a reusable documentation job, not the repository's rulebook or
the feature's domain reference. Do not copy this prompt into feature skills.
Update a feature skill only when the documentation task reveals durable,
verified domain context that belongs there.

## Objective

Produce accurate documentation describing the feature as it exists today.

The documentation should help another developer or coding agent understand:

- What the feature does
- Why it exists
- How the backend implements it
- How the GraphQL API exposes it
- How the admin consumes it
- Important domain rules
- Important relationships
- How it is tested
- Known limitations or incomplete work

Document the current system, not an imagined future version.

## Before Writing Documentation

First inspect the repository.

For backend features, inspect:

- `apps/backend/app/features/$1/`
- Models
- Repositories
- Services
- Utilities
- GraphQL types
- Queries
- Mutations
- Inputs
- Resolvers
- Mappers
- Related features
- Database migrations

For admin features, inspect:

- Relevant components
- Pages/routes
- Hooks
- Contexts
- Providers
- GraphQL operations
- Generated GraphQL types
- Forms
- Content Tree integration
- `src/utils/nodeTypeConfig.ts`
- Relevant editor/metadata implementations

Also inspect:

- Existing documentation
- Relevant ADRs
- Existing feature documentation
- Existing naming conventions
- Related features that establish the project's patterns

Do not assume a feature exists in both applications. Document the applications that actually contain relevant implementation.

## Documentation Location

Before creating a new document, determine where documentation for this project currently belongs.

Prefer the repository's existing documentation structure.

If no appropriate documentation location exists, recommend the smallest reasonable location rather than creating an elaborate documentation hierarchy.

Do not create duplicate documentation when an existing document should instead be updated.

## Documentation Structure

Use the following structure when applicable.

# Feature Overview

Explain:

- What the feature is
- What problem it solves
- Where it fits within ComposeCMS
- Which application(s) implement it

# Architecture

Explain the high-level flow.

For backend:

```text
GraphQL
  ↓
Resolver
  ↓
Service
  ↓
Repository / Utility
  ↓
SQLAlchemy / PostgreSQL
```

Adapt this to the actual implementation.

For admin:

```text
UI
  ↓
Component / Hook
  ↓
Apollo GraphQL
  ↓
ComposeCMS GraphQL API
```

Again, document the actual implementation rather than forcing this diagram onto the feature.

# Data Model

Document relevant:

- Entities
- Important fields
- Relationships
- Foreign keys
- Unique constraints
- Nullable relationships
- Cascade behavior
- Important indexes

Use diagrams or tables when they make the relationships clearer.

Do not document every column mechanically. Focus on fields that matter to understanding the feature.

# Backend

Document:

- Feature structure
- Service responsibilities
- Repository behavior
- Utility/domain logic
- Transaction boundaries
- Validation rules
- GraphQL API
- Error behavior
- Important database behavior

Remember that ComposeCMS follows the service-layer transaction boundary.

Repositories and reusable utilities should not own commits or rollbacks.

If the actual implementation differs from this architectural convention, document the discrepancy rather than hiding it.

# GraphQL API

Document the actual public GraphQL contract.

Include relevant:

- Queries
- Mutations
- Inputs
- Types
- Arguments
- Important return values
- Important errors

Provide concise examples where they materially help.

Do not invent GraphQL operations that do not exist.

Do not manually reproduce generated GraphQL types when linking to the source implementation is sufficient.

# Admin

If the feature has admin implementation, document:

- Where the feature appears
- Relevant components
- Editors
- Metadata panels
- Content Tree behavior
- Forms
- Apollo operations
- Generated types
- Cache/refetch behavior
- Node type configuration
- User-facing validation

If the feature introduces or changes a node type, document how it participates in:

- Node creation
- Allowed children
- Editor selection
- Metadata selection
- Content Tree behavior

Use the existing `nodeTypeConfig.ts` architecture rather than describing a separate mechanism.

# Business Rules

Explicitly document important rules.

Examples:

- Template inheritance
- Effective values
- Allowed renderings
- Placeholder restrictions
- Datasource requirements
- Placement ordering
- Dynamic placeholder keys
- Node parent/child restrictions
- Copy/move/delete semantics

Only include rules that actually apply to the feature.

Distinguish between:

- Hard validation rules
- Persistence constraints
- UI restrictions
- Architectural conventions

# Examples

Provide small examples when useful.

Examples may include:

- GraphQL queries/mutations
- Example entity relationships
- Example content-tree structure
- Example response payloads
- Example data flow

Keep examples representative and valid.

Do not create examples that imply unsupported behavior.

# Testing

Document the current verification status.

Include:

- Existing automated tests
- Important test scenarios
- Manual GraphQL/Postman verification
- Known untested behavior
- Known failing tests

Do not claim automated coverage that does not exist.

If tests have not been written, say so.

If a test was not executed, do not describe it as passing.

# Limitations and Gaps

Document known:

- Missing functionality
- Incomplete implementation
- Known bugs
- Deferred UX work
- Deferred architectural work
- Missing tests
- Missing documentation
- Differences between ADRs and implementation

Do not silently "clean up" these discrepancies while documenting them.

# Related Architecture

Link or reference relevant ADRs and related features.

Do not duplicate the full contents of an ADR.

The documentation should explain the implementation while the ADR explains the architectural decision and its rationale.

## ADR and Implementation Consistency

This is critical.

If an ADR says:

> X should work this way

but the implementation currently does:

> Y

do not rewrite the documentation to pretend Y is the intended architecture.

Instead:

1. Document the current behavior.
2. Reference the ADR.
3. Clearly identify the discrepancy.
4. Explain what appears incomplete or divergent.
5. Do not modify implementation unless explicitly asked.

Documentation is not a mechanism for resolving architectural disagreements.

## Accuracy Rules

Never invent:

- APIs
- GraphQL fields
- Database columns
- Components
- Configuration
- Validation rules
- Tests
- Features
- ADR decisions

If something cannot be established from the repository, mark it as unknown or investigate further.

Prefer source code over assumptions.

Prefer current implementation over stale documentation when documenting current behavior.

## Writing Style

Documentation should be:

- Technical
- Concise
- Structured
- Searchable
- Developer-oriented
- Explicit about behavior and limitations

Avoid:

- Marketing language
- Excessive prose
- Repeating obvious code
- Copying entire source files
- Documenting implementation details that have no architectural significance

Use tables, diagrams, and code examples where they improve understanding.

## Final Verification

Before finishing:

1. Check that every documented API actually exists.
2. Check that every documented component actually exists.
3. Check that documented database relationships match the models/migrations.
4. Check GraphQL names against the actual schema/generated types.
5. Check examples against the implementation.
6. Check ADR references.
7. Identify implementation/documentation discrepancies.
8. Review the final diff.

Do not modify unrelated documentation.

## Final Report

At the end, provide:

### Documentation Added

List each document created or updated.

### Backend Covered

Summarize the backend behavior documented.

### Admin Covered

Summarize the admin behavior documented.

### ADRs Referenced

List relevant architectural decisions.

### Gaps Found

List important implementation gaps, documentation gaps, or ADR/implementation discrepancies discovered during the work.

### Verification

State what was inspected or executed.

Do not claim the feature is complete merely because it is documented.
