{
  description = "Basic template";
  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixpkgs-unstable";
    git-hooks = {
      url = "github:cachix/git-hooks.nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    treefmt-nix = {
      url = "github:numtide/treefmt-nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };
  outputs = {
    self,
    nixpkgs,
    git-hooks,
    treefmt-nix,
  }: let
    supportSystems = [
      "x86_64-linux"
      "aarch64-darwin"
    ];
    forAllSystems = nixpkgs.lib.genAttrs supportSystems;
    pkgsFor = system:
      import nixpkgs {
        inherit system;
      };
    treefmtEval = forAllSystems (system:
      treefmt-nix.lib.evalModule (pkgsFor system) {
        projectRootFile = "flake.nix";
        programs = {
          alejandra.enable = true;
          ruff-check.enable = true;
          ruff-format.enable = true;
          statix.enable = true;
        };
      });
  in {
    devShells = forAllSystems (
      system: let
        pkgs = pkgsFor system;
        inherit (self.checks.${system}.pre-commit-check) shellHook enabledPackages;
      in {
        default = pkgs.mkShell {
          inherit shellHook;
          buildInputs = enabledPackages;
          packages = with pkgs; [
            python314
            vhs
            pyright
          ];
        };
      }
    );
    apps = forAllSystems (
      system: let
        pkgs = pkgsFor system;
        genGifs = pkgs.writeShellApplication {
          name = "gen-gifs";
          runtimeInputs = with pkgs; [vhs python314];
          text = ''
              set -euo pipefail
            mkdir -p assets
              for t in tapes/*.tape; do
                out=$(awk '/^Output[[:space:]]+/ { print $2; exit }' "$t")

                if [ -z "$out" ]; then
                  echo "Skipping $t (no Output directive found)"
                  continue
                fi

                # 出力先が存在しない、または .tape の方が新しい場合のみ生成
                if [ ! -f "$out" ] || [ "$t" -nt "$out" ]; then
                  echo "Generating $out from $t..."
                  vhs "$t"
                else
                  echo "Skipping $t (up to date)"
                fi
              done
          '';
        };
      in {
        gen-gifs = {
          type = "app";
          program = "${pkgs.lib.getExe genGifs}";
        };
      }
    );
    formatter = forAllSystems (system: treefmtEval.${system}.config.build.wrapper);
    checks = forAllSystems (system: let
      pkgs = pkgsFor system;
    in {
      pre-commit-check = git-hooks.lib.${system}.run {
        src = ./.;
        hooks = {
          treefmt = {
            enable = true;
            package = treefmtEval.${system}.config.build.wrapper;
          };
          deadnix.enable = true;
          unittest = {
            enable = true;
            name = "Run unittest";
            entry = "${pkgs.lib.getExe pkgs.python314} -m unittest";
            types = ["python"];
            pass_filenames = false;
          };
          examples = {
            enable = true;
            name = "Run example scripts";
            entry = toString (
              pkgs.writeShellScript "check-examples" ''
                set -euo pipefail
                for f in example/*.scm; do
                  echo "Running $f..."
                  ${pkgs.lib.getExe pkgs.python314} pysp.py "$f" > /dev/null
                done
              ''
            );
            files = ''(\.py$|^example/)'';
            pass_filenames = false;
          };
        };
      };
      formatting = treefmtEval.${system}.config.build.check self;
    });
  };
}
