# Reusable Agent Jobs

This directory contains reusable task procedures. Use a prompt for its stated
job, substituting the requested feature for `$1` where the prompt uses that
argument.

Prompt files explain the workflow for a job. They are not repository rules and
should not become the source of feature-specific domain knowledge:

- Follow repository and application rules from the applicable `AGENTS.md` files.
- Read the backend feature's `SKILLS.md` for domain context, plus related feature
  skills when work crosses feature boundaries.
- Keep reusable procedures here; keep verified domain guidance with its feature.

Available jobs:

- [`add-documentation.md`](./add-documentation.md) — document a feature's
  implementation and behavior.
- [`add-tests.md`](./add-tests.md) — add or improve backend tests for a feature.
