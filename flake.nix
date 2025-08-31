{
  description = "Agent Orchestrator — Python CLI packaged with Nix flakes";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.05";
  inputs.flake-utils.url = "github:numtide/flake-utils";

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
        pyPkgs = pkgs.python3Packages;
        app = pyPkgs.buildPythonApplication {
          pname = "agent-orch";
          version = "0.1.0";
          pyproject = true;
          src = ./.;

          # PEP 517 builder
          nativeBuildInputs = [
            pyPkgs.hatchling
          ];

          # Runtime deps from pyproject.toml
          propagatedBuildInputs = [
            pyPkgs.pyyaml
          ];
        };
      in
      {
        packages.default = app;

        apps.default = {
          type = "app";
          program = "${app}/bin/agent-orch";
        };

        devShells.default = pkgs.mkShell {
          packages = [
            pkgs.python3
            pyPkgs.hatchling
            pyPkgs.pytest
            pkgs.ruff
            pkgs.git
            pkgs.tmux
            pkgs.gnumake
          ];
        };
      });
}

