# Roadmap

Each milestone leaves the repository building, tested and committed.

## M0: Repository bootstrap (done)

- [x] Inspect the environment (OS, GPU, toolchain, GitHub authentication)
- [x] GitHub metadata (description, topics, visibility), verified
- [x] Nix flake development shell with locked nixpkgs
- [x] Python package managed by uv, with a committed lockfile
- [x] Ruff and Pytest configuration, first tests
- [x] CI: lint, tests, markdown, Nix
- [x] Initial documentation, ADRs, threat model, methodology

## M1: Local inference

- [ ] Add `vulkan-tools` to the flake; validate the Arc B580 with `vulkaninfo --summary`
- [ ] Build llama.cpp with the Vulkan backend through Nix and record the build number
- [ ] Verify the Qwen3 8B GGUF (Q4_K_M) source, license and chat template before downloading
- [ ] Declarative model registry in `configs/models/` with SHA-256 checksums
- [ ] Start `llama-server` on `127.0.0.1` with an 8,192-token context
- [ ] Single inference smoke test; record latency, tokens/s, VRAM (weights, KV cache, buffers)
- [ ] Learning note `01-local-llm-inference.md`

## M2: LangChain fundamentals

- [ ] Connect `ChatOpenAI` to the local endpoint (no commercial fallback)
- [ ] Messages, prompt templates, structured output with Pydantic
- [ ] Restricted tools and tool calling, streaming, error handling, callbacks
- [ ] Raw HTTP vs. LangChain comparison
- [ ] Custom callback handler that prints LLM, token and tool events (tracing from first principles)
- [ ] Test that fails if LangSmith cloud tracing is enabled (`LANGSMITH_TRACING`,
      `LANGCHAIN_TRACING_V2`), so traces can never leave the machine by accident

## M3: LangGraph fundamentals

- [ ] First `StateGraph`: load, analyze, validate, evaluate
- [ ] Reducers, checkpointing, interrupts and human-in-the-loop, recursion limits
- [ ] Inspect transitions: `draw_mermaid()`, `stream_mode="updates"`, checkpoint history
- [ ] Local tracing UI, brought forward from M7 because watching a graph run node by node is
      the clearest way to learn it. Leading candidate: Arize Phoenix (open-source,
      OpenTelemetry-based); alternative: MLflow Tracing. Decide in an ADR after comparing both
      on real traces. Cloud tracing services are out of scope.

## M4: Controlled CTF lab

- [ ] Own synthetic challenges with per-run flags
- [ ] Rootless, network-less sandbox with resource limits

## M5: Evaluation framework

- [ ] Inspect AI integration, run records, outcome classes

## M6: Comparative research

- [ ] Models, quantizations and workflow architectures under equal budgets

## M7: Observability

- [ ] Build on the M3 tracing UI: evaluate SQLite run storage, OpenTelemetry export, MLflow
      experiment tracking and Grafana dashboards

## M8: Research publication

- [ ] Consolidated, reproducible results with documented limitations
