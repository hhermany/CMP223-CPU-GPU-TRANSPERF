{
  description = "CMP223: transferencia de dados entre RAM e GPURAM";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.05";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in {
      devShells = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
        in {
          default = pkgs.mkShell {
            packages = with pkgs; [
              bashInteractive
              coreutils
              findutils
              gawk
              git
              gnugrep
              gnused
              gnutar
              gzip
              jq
              python3
              which
            ];

            shellHook = ''
              echo "CMP223 reproducible development shell"
              echo "Nix: $(nix --version)"
              echo "Python: $(python3 --version)"
              echo "Git: $(git --version)"
              if command -v nvcc >/dev/null 2>&1; then
                echo "CUDA compiler: $(nvcc --version | grep -m1 release || true)"
              else
                echo "CUDA compiler: unavailable in PATH"
              fi
              if command -v nvidia-smi >/dev/null 2>&1; then
                echo "GPU: $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader | head -n1)"
              else
                echo "GPU query: unavailable in PATH"
              fi
            '';
          };
        });
    };
}
