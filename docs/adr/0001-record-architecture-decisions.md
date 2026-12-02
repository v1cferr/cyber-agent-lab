# 0001. Record architecture decisions

- Status: Accepted
- Date: 2026-12-02

## Context

This is a research and learning project. Its value depends on understanding *why* each choice
was made, months later, by the author and by readers who were not there.

## Decision

Record significant decisions as short Architecture Decision Records in `docs/adr/`, numbered
sequentially and never renumbered. A superseded ADR stays in place with its status changed to
`Superseded by NNNN`.

Template:

```markdown
# NNNN. Title

- Status: Proposed | Accepted | Superseded by NNNN
- Date: YYYY-MM-DD

## Context
## Decision
## Alternatives considered
## Consequences
```

## Alternatives considered

- **Commit messages only.** Good for "what changed", poor at alternatives and trade-offs.
- **A wiki.** Lives outside the repository and drifts from the code.

## Consequences

Small overhead per decision; decisions become reviewable in pull requests together with the code
they affect.
