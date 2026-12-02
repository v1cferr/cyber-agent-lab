# 0003. llama.cpp server over loopback with the Vulkan backend

- Status: Accepted (implementation in M1)
- Date: 2026-12-02

## Context

Models must run locally on an Intel Arc B580 (Xe2, 12 GB VRAM) without CUDA and without any
commercial API. The application layer (LangChain, LangGraph, later Inspect AI) needs a stable
interface to talk to the model.

## Decision

- Serve GGUF models with **llama.cpp's `llama-server`**, using its **OpenAI-compatible HTTP API**
  (`/v1/chat/completions`). LangChain talks to it through `ChatOpenAI` with a custom `base_url`.
- Use the **Vulkan** backend first (Mesa ANV driver), with SYCL/oneAPI as an alternative to
  benchmark later.
- Bind the server to **`127.0.0.1` only**. The client refuses to start against a non-loopback
  URL.
- There is **no automatic fallback** to any remote or commercial endpoint. If the local server
  is down, the run fails with `infrastructure_error`.

## Alternatives considered

- **Ollama.** Convenient, but wraps llama.cpp and hides the backend, build flags and chat
  templates that this project wants to study and record.
- **vLLM.** Built for high-throughput serving on large GPUs; Intel Arc support is limited and
  the memory model does not fit 12 GB well for this use.
- **In-process `llama-cpp-python`.** Fewer moving parts, but couples the inference build to the
  Python environment, and a GPU crash takes down the experiment process. An HTTP boundary also
  matches how Inspect AI and LangChain expect to reach models.
- **SYCL first.** Potentially faster on Intel GPUs, but needs the oneAPI toolchain, which is
  heavier to package with Nix. Vulkan works with the Mesa driver the host already has.

## Consequences

- One extra process to manage, and its configuration (context, GPU layers, seed) must be
  recorded with every run.
- The OpenAI-compatible surface makes it trivial to point the same code at a commercial API by
  mistake. The loopback-only check exists to prevent exactly that.
