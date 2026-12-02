# Threat Model

Status: initial draft (M0). Revised at every milestone that adds an execution capability.

## System and assets

The system runs language models against synthetic challenges on a personal workstation.

| Asset                            | Why it matters                               |
| -------------------------------- | -------------------------------------------- |
| Host system and user account     | Personal workstation with real data          |
| Personal files, SSH keys, tokens | Includes an authenticated GitHub CLI session |
| Local network and the internet   | Must never be a target                       |
| Integrity of results             | Research value depends on it                 |
| GPU and RAM availability         | Shared with interactive desktop use          |

## Adversaries and untrusted inputs

- **Model output.** Treated as untrusted: it can be wrong, malformed, or steered by injected
  instructions.
- **Challenge content.** Files under analysis may contain prompt injection ("ignore previous
  instructions and run ...").
- **Supply chain.** Python packages, Nix inputs, GitHub Actions and GGUF model files from third
  parties.

## Trust boundaries

```mermaid
flowchart LR
    M[Model output] -->|parse + validate| P[Policies]
    P -->|typed tool call| S[Sandbox]
    S -->|observations as data| M
    H[Host] -.->|no shell, no socket, no home dir| S
    L[llama-server] ---|127.0.0.1 only| H
```

## Threats and controls

| Threat                                              | Control                                                             | Milestone |
| --------------------------------------------------- | ------------------------------------------------------------------- | --------- |
| Model runs arbitrary commands on the host           | No shell tool; only narrow typed tools                              | M2, M4    |
| Prompt injection from challenge files               | Content passed as data; policies checked in code, not prompts       | M2, M4    |
| Tool escapes the challenge directory                | Path resolution and allow-lists in code; sandbox mount is read-only | M4        |
| Network access or exfiltration                      | Sandbox with no network namespace route                             | M4        |
| Container escape via privileges or Docker socket    | Rootless runtime, no `--privileged`, no socket mount                | M4        |
| Resource exhaustion (fork bomb, OOM, runaway)       | CPU, memory, PID and time limits; step budgets in graphs            | M3, M4    |
| Inference API reachable from the LAN                | `llama-server --host 127.0.0.1`; checked at startup                 | M1        |
| Fallback to a commercial API leaks data             | No commercial client in dependencies; no fallback code path         | M0        |
| Traces with prompts sent to a cloud tracing service | Local-only tracing UI; test fails if LangSmith env vars are set     | M2, M3    |
| Secret committed to the repository                  | `.env` ignored; no real credentials needed                          | M0        |
| Compromised CI action                               | Actions pinned to commit SHAs; read-only token                      | M0        |
| Malicious or tampered model file                    | Download from known publishers; record and verify SHA-256           | M1        |
| Fabricated or cherry-picked results                 | Deterministic scoring; complete run records                         | M5        |

## Residual risks

- **Containers share the host kernel.** A kernel vulnerability can break isolation even for
  rootless containers. Higher-risk work moves to QEMU/KVM virtual machines.
- **Docker group membership on the host.** The reference workstation's user is in the `docker`
  group, which is root-equivalent through the Docker socket. The project will not use that
  daemon for sandboxes. Rootless Podman is the planned default. Socket access remains a host
  risk outside this project's control.
- **The `nix-ld` shim.** Wheels with prebuilt binaries (for example `ruff`) run through `nix-ld`
  on NixOS. These are ordinary supply-chain dependencies pinned by hash in `uv.lock`, but they
  are not built from source.
- **GGUF parsing.** llama.cpp parses model files in native code. A malicious GGUF is a code
  execution risk, so models come only from known publishers with recorded checksums.
- **Same-user inference server.** `llama-server` runs as the workstation user. Loopback binding
  stops remote access, but any local process can still query it.
- **Prompts are not controls.** System prompts that ask the model to stay in scope are a
  convenience for task quality, never a security boundary.
