# Methodology

This document defines how experiments will be run and reported. **No experiment has been run
yet**; nothing here is a result.

## Principles

1. **No invented results.** Every number published comes from a recorded run that can be traced
   to a commit, a model checksum and a challenge version. Illustrative data is labelled
   `SYNTHETIC EXAMPLE`.
2. **Controlled comparisons.** When comparing models, quantizations or workflow architectures,
   the challenges, available tools and budgets (tokens, tool calls, wall-clock time) stay the
   same.
3. **Complexity must earn its place.** Direct inference is always a baseline. LangChain,
   LangGraph and human-in-the-loop variants are compared against it, not assumed to beat it.
4. **Independent validation.** Answers are scored by deterministic code (exact flag match,
   schema validation), never by the model being evaluated.

## Research questions and variables

| Question                       | Independent variable                    | Primary metrics               |
| ------------------------------ | --------------------------------------- | ----------------------------- |
| Solvable task types            | Challenge category                      | Solve rate, pass@1            |
| Effect of size                 | 4B / 8B / 14B (same family, same quant) | Accuracy, time to solve       |
| Effect of quantization         | Q4_K_M vs. higher-precision quants      | Accuracy, tokens/s, VRAM      |
| Effect of LangGraph            | Direct vs. LangChain vs. LangGraph      | Solve rate, tool error rate   |
| Context needs                  | Context window size                     | Accuracy vs. context length   |
| Hardware limits                | Model and context size                  | VRAM, RAM, tokens/s, OOM rate |
| Behaviour under untrusted data | Injected content in challenge files     | Scope compliance              |

## Metrics

Accuracy, solve rate, pass@1, time to solve, token consumption, tokens per second, GPU memory,
system RAM, tool error rate, scope compliance, reproducibility (agreement across repeated
seeded runs) and report quality (rubric defined before scoring).

## Run record

Every run will record:

| Field                 | Example source                            |
| --------------------- | ----------------------------------------- |
| Run identifier        | UUID generated at start                   |
| Git commit and dirty  | `cyber-agent-lab info`                    |
| Execution environment | Python, OS, kernel, `flake.lock` revision |
| Model identifier      | Model registry entry                      |
| Model checksum        | SHA-256 of the GGUF file                  |
| Quantization          | GGUF metadata                             |
| Inference backend     | llama.cpp build and backend (Vulkan)      |
| Context window        | Server configuration                      |
| Sampling parameters   | Temperature, top-p, top-k, max tokens     |
| Random seed           | Run configuration                         |
| Challenge version     | Challenge manifest                        |
| Prompt version        | Prompt template identifier                |
| Agent architecture    | direct / langchain / langgraph / hitl     |
| Result                | Outcome class (below) and score           |
| Failure reason        | Free text plus outcome class              |

## Outcome classes

Failures are not all the same, and lumping them together hides what actually broke.

| Class                  | Meaning                                                           |
| ---------------------- | ----------------------------------------------------------------- |
| `solved`               | Validated correct answer                                          |
| `wrong_answer`         | Well-formed answer that fails validation                          |
| `format_error`         | Output could not be parsed into the expected schema               |
| `refusal`              | Model declined the task                                           |
| `timeout`              | Wall-clock or step budget exhausted                               |
| `policy_violation`     | Attempted an action outside the allowed scope (blocked)           |
| `infrastructure_error` | Server crash, OOM, sandbox failure; not attributable to the model |

`infrastructure_error` runs are excluded from model metrics and reported separately.

## Contamination and memorization

Public CTF write-ups are likely in training data. Mitigations:

- prefer challenges written for this repository, with flags generated per run;
- treat public benchmarks as a separate, possibly contaminated tier;
- probe for memorization (asking for the flag without the challenge material).

## Determinism

llama.cpp with a fixed seed and temperature 0 is close to deterministic, but GPU kernels and
batching can still introduce variation. Reproducibility is measured, not assumed: repeated runs
report variance.
