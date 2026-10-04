# Add Backend Tests

Add or improve automated tests for the ComposeCMS backend feature provided as the first argument.

**Feature:** `$1`

## Guidance Layers

Follow repository and application rules in the applicable `AGENTS.md` files.
Read `apps/backend/app/features/$1/SKILLS.md` and the skills of any directly
related backend features before changing backend tests. Treat skills as domain
context and verify important claims against the current implementation.

This prompt is a reusable test-writing job. It does not override agent rules or
replace feature-specific domain guidance.

## Objective

Create a meaningful automated test suite for the requested backend feature.

The goal is to verify the behavior that actually exists in the implementation, especially the GraphQL API, service-layer behavior, validation rules, persistence, relationships, and important edge cases.

Do not create tests merely to increase coverage numbers.

## Before Writing Tests

First inspect the feature completely.

At minimum, inspect:

- `apps/backend/app/features/$1/`
- The feature's models
- Repositories
- Services
- Utilities
- GraphQL types, queries, mutations, inputs, and resolvers
- Related features used by the feature
- Database migrations
- Existing test infrastructure
- Existing tests for related features
- Relevant ADRs or project documentation when available

Also inspect how existing backend tests are structured before introducing a new pattern.

If the requested feature does not exist, stop and report that clearly.

If the feature exists but has no test infrastructure yet, determine the smallest appropriate test structure from the repository rather than inventing an unrelated framework or architecture.

## Test the Public Behavior

Prefer testing behavior through the public API of the feature.

For GraphQL-backed features, prioritize GraphQL tests where practical because they verify more of the actual CMS contract:

- Query behavior
- Mutation behavior
- GraphQL inputs
- Returned fields
- Error responses
- Validation behavior

Service-level or utility-level tests should be added where they provide useful focused coverage that is awkward or expensive to verify through GraphQL.

Do not test private implementation details merely because they are easy to test.

## Coverage Expectations

Determine which cases apply to the feature.

### Happy paths

Cover normal successful operations such as:

- Create
- Read/query
- Update
- Delete
- Copy
- Move
- Reordering

Only test operations that the feature actually supports.

### Validation

Cover applicable validation rules, including:

- Required fields
- Invalid identifiers
- Missing related entities
- Invalid relationships
- Invalid node types
- Duplicate names or unique constraints
- Invalid parent/child relationships
- Invalid enum or input values
- Domain-specific validation rules

Verify both the failure and the reason for failure where the GraphQL contract exposes it.

### Persistence

Where applicable, verify:

- Records are actually persisted
- Relationships are persisted correctly
- Updates affect the intended records
- Deletes affect dependent records as expected
- Unique constraints behave correctly
- Nullable relationships behave correctly
- Cascades or `SET NULL` behavior works as intended

### Transactions

ComposeCMS uses the service layer as the transaction boundary.

Where the feature has meaningful transactional behavior, test that failed mutations do not leave partial changes behind.

Do not introduce commits or rollbacks into repositories or utilities merely to make a test easier.

### Copy / Move / Delete

If the feature supports these operations, explicitly test them.

For example:

- Copied entities receive the expected new identity
- Relationships are copied correctly
- Original data remains unchanged
- Move updates the intended parent/path/location
- Delete removes the intended data
- Dependent data follows the feature's configured cascade behavior

### Domain-specific behavior

Inspect the feature implementation and identify its important business rules.

Examples include:

- Template inheritance
- Effective fields/groups/layouts
- Allowed renderings
- Placeholder validation
- Datasource validation
- Dynamic placeholder keys
- Placement ordering
- Node path generation
- Node type restrictions

Do not blindly copy these examples to features where they do not apply.

## Database and SQLAlchemy Considerations

Pay attention to the existing async SQLAlchemy implementation.

Tests should expose issues involving:

- Lazy-loading where an async relationship requires eager loading
- Missing `selectinload` / `joinedload`
- Unexpected autoflush
- Unique constraint violations
- Foreign-key behavior
- Incorrect transaction boundaries
- Incorrect relationship loading
- Stale ORM state

Do not change production code simply because a test exposes an actual bug.

If a test reveals a production defect:

1. Confirm that the test correctly represents the intended behavior.
2. Keep the test.
3. Report the production defect clearly.
4. Only fix the production code if the task explicitly allows implementation fixes.

## Test Data

Reuse existing test fixtures, factories, helpers, and database setup if they exist.

Do not create a second competing fixture system.

Keep test data:

- Small
- Deterministic
- Readable
- Focused on the behavior being tested

Avoid large fixture graphs unless the feature genuinely requires them.

## What Not To Do

Do not:

- Modify production behavior just to satisfy a test
- Rewrite unrelated code
- Introduce a new testing framework without justification
- Test implementation details unnecessarily
- Duplicate existing test helpers
- Create meaningless tests that only assert objects are not `None`
- Mark tests as passing without executing them
- Ignore failing existing tests
- Delete or weaken existing tests
- Hide failures by changing assertions
- Invent behavior that is not present in the implementation

## Running Tests

After creating or modifying tests:

1. Run the most focused test set first.
2. Run the broader backend test suite if practical.
3. Run relevant GraphQL tests against the configured test database/environment.
4. Report the exact commands executed.
5. Report the actual result.

If tests cannot be executed because the environment lacks required infrastructure, say so explicitly.

Never claim:

> "All tests pass"

unless they were actually executed and passed.

## Final Report

At the end, provide:

### Added

List the tests added and the behaviors they cover.

### Changed

List any existing tests modified and why.

### Executed

List the exact commands executed and their results.

### Bugs Found

List implementation defects discovered while writing or running tests.

For each bug, include:

- What is wrong
- How the test exposes it
- Whether it was fixed
- What remains

### Remaining Gaps

Identify important behavior that is still untested.

Be honest about coverage. A feature with 20 tests can still have major untested behavior.

## Important Rule

Tests are evidence of behavior, not decoration.

If the implementation and the intended architecture disagree, do not silently encode the implementation as the desired behavior. Flag the discrepancy so it can be resolved deliberately.
