# 0005. Enforce restrictions in code and infrastructure, not prompts

- Status: Accepted
- Date: 2026-12-02

## Context

Agents will read untrusted challenge content and propose actions. Language models follow
instructions found in their input, including injected ones, and their compliance with system
prompts is probabilistic.

## Decision

Every restriction that protects the host, the network or the integrity of results is enforced by
deterministic code or by infrastructure:

- **Default-deny.** A tool call is rejected unless a policy explicitly allows it.
- **Narrow tools.** Tools have typed, minimal interfaces (for example "read a file inside this
  challenge directory"). There is never a general shell tool on the host.
- **Isolation.** Challenge execution happens in disposable sandboxes with no network, no
  privileges, no Docker socket, no home directory mounts and CPU, memory, PID and time limits.
- **Independent validation.** Answers are scored by code, not by the model under test.
- **Budgets.** Graph recursion limits and step, token and time budgets are enforced by the
  runtime.

Prompts may describe the rules to improve task quality, but are never counted as a control.

## Alternatives considered

- **Prompt-level guardrails only.** Cheap, and fails silently under prompt injection.
- **An LLM-based judge for safety decisions.** Adds a second probabilistic component to a
  decision that can be made deterministically.

## Consequences

Some legitimate actions will be blocked and must be explicitly allowed. Each isolation mechanism
documents its residual risk in the [threat model](../threat-model.md).
