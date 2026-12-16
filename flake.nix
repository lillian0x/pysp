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
            pyright
          ];
        };
      }
    );
    formatter = forAllSystems (system: treefmtEval.${system}.config.build.wrapper);
    checks = forAllSystems (system: {
      pre-commit-check = git-hooks.lib.${system}.run {
        src = ./.;
        hooks = {
          treefmt = {
            enable = true;
            package = treefmtEval.${system}.config.build.wrapper;
          };

          deadnix.enable = true;
        };
      };
      formatting = treefmtEval.${system}.config.build.check self;
    });
  };
}
