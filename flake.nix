{
  description = "Cyber Agent Lab: local-first cybersecurity research lab for LLMs and AI agents";

  inputs = {
    # Latest stable NixOS release branch. flake.lock pins the exact commit.
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";
  };

  outputs =
    { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {
          packages = [
            # Nix owns the interpreter; uv owns the Python packages (uv.lock).
            pkgs.python313
            pkgs.uv
            pkgs.git
            pkgs.markdownlint-cli2
            pkgs.nixfmt
            # GPU validation: `vulkaninfo --summary` must list the Arc B580.
            pkgs.vulkan-tools
            # Local inference server (llama-server) built with the Vulkan backend.
            pkgs.llama-cpp-vulkan
          ];

          env = {
            # Never let uv download a second, unpinned interpreter.
            UV_PYTHON_DOWNLOADS = "never";
            UV_PYTHON = "${pkgs.python313}/bin/python3.13";
            # Prebuilt wheels with C extensions (for example pydantic-core) expect a
            # conventional FHS layout; expose the runtime libraries they link against.
            LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [
              pkgs.stdenv.cc.cc.lib
              pkgs.zlib
            ];
          };

          # Materialize .venv exactly as described by uv.lock (fails if the lock is stale).
          shellHook = ''
            uv sync --frozen --quiet
            source .venv/bin/activate
          '';
        };
      });

      formatter = forAllSystems (pkgs: pkgs.nixfmt);
    };
}
