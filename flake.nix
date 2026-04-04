{
  description = "BSides MCP Security Course - Build Your First MCP Server: Automate Security Scans with AI";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      # Systems supported by this devShell
      supportedSystems = [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
      ];

      # Helper to generate attrs for each supported system
      forAllSystems = f:
        nixpkgs.lib.genAttrs supportedSystems (system: f {
          pkgs = import nixpkgs { inherit system; };
          inherit system;
        });
    in
    {
      devShells = forAllSystems ({ pkgs, system }:
        let
          # Python 3 with course-required packages
          pythonEnv = pkgs.python3.withPackages (ps: [
            ps.mcp
            ps.httpx
            ps.pydantic
            ps.rich
            ps.jinja2
            ps.requests
            ps.colorama
          ]);

          # Custom package: simplechatbot
          # A CLI chatbot using Microsoft's Phi-3-mini-4k-instruct model via Hugging Face Transformers.
          # The repo has no pyproject.toml or setup.py, so we package it manually
          # by wrapping the main script with its dependencies (torch, transformers) on PYTHONPATH.
          simplechatbot = let
            pythonWithDeps = pkgs.python3.withPackages (ps: [
              ps.torch
              ps.transformers
            ]);
          in pkgs.stdenv.mkDerivation {
            pname = "simplechatbot";
            version = "0-unstable-2025-03-08";

            src = pkgs.fetchFromGitHub {
              owner = "Swarup-Security";
              repo = "Simplechatbot";
              rev = "84a5c65b565eadb15fc5723caade9b154e060c12";
              hash = "sha256-EyEJhPxCTQfMym9puaYV00Jv3zUpQe1bt4S+dnbqlfs=";
            };

            nativeBuildInputs = [ pkgs.makeWrapper ];

            installPhase = ''
              mkdir -p $out/lib/simplechatbot $out/bin
              cp -r . $out/lib/simplechatbot/
              makeWrapper ${pythonWithDeps}/bin/python $out/bin/simplechatbot \
                --add-flags "$out/lib/simplechatbot/simplechatbot.py"
            '';

            meta = {
              description = "CLI chatbot using Microsoft Phi-3-mini-4k-instruct via Hugging Face Transformers";
              homepage = "https://github.com/Swarup-Security/Simplechatbot";
            };
          };

          # Custom package: pyintruder CLI
          # A Python-based web fuzzing tool from GitHub.
          # The repo has no pyproject.toml or setup.py, so we package it manually
          # by wrapping the main script with its dependencies on PYTHONPATH.
          pyintruder = let
            pythonWithDeps = pkgs.python3.withPackages (ps: [
              ps.requests
              ps.colorama
            ]);
          in pkgs.stdenv.mkDerivation {
            pname = "pyintruder";
            version = "1.2.1";

            src = pkgs.fetchFromGitHub {
              owner = "hsagnik";
              repo = "pyintruder_cli";
              rev = "v1.2.1";
              hash = "sha256-afw8w5bFh97Pxuuyylrx6rbojiq93oSaG1UrsvrY9Pk=";
            };

            nativeBuildInputs = [ pkgs.makeWrapper ];

            installPhase = ''
              mkdir -p $out/lib/pyintruder $out/bin
              cp -r . $out/lib/pyintruder/
              makeWrapper ${pythonWithDeps}/bin/python $out/bin/pyintruder \
                --add-flags "$out/lib/pyintruder/pyintruder_cli.py"
            '';

            meta = {
              description = "Python-based web application fuzzer / intruder CLI";
              homepage = "https://github.com/hsagnik/pyintruder_cli";
            };
          };
        in
        {
          default = pkgs.mkShell {
            name = "bsides-mcp-course";

            packages = [
              # Security scanning tools
              pkgs.nmap
              pkgs.nikto
              pkgs.gobuster
              pkgs.dirb
              pkgs.testssl

              # Network / web utilities
              pkgs.curl
              pkgs.wget
              pkgs.jq
              pkgs.whois
              pkgs.dnsutils
              pkgs.openssl

              # Languages and runtimes
              pkgs.nodejs
              pythonEnv

              # Wordlists
              pkgs.seclists

              # Custom packages
              pyintruder

              # Other
              pkgs.git
            ];

            # Environment variables for wordlist paths
            SECLISTS = "${pkgs.seclists}/share/wordlists/seclists";

            shellHook = ''
              export WORDLISTS="$SECLISTS/Discovery/Web-Content/"

              echo ""
              echo "============================================================"
              echo "  BSides MCP Security Course"
              echo "  Build Your First MCP Server: Automate Security Scans with AI"
              echo "============================================================"
              echo ""
              echo "Available tools:"
              echo "  Scanning    : nmap, nikto, gobuster, dirb, testssl.sh"
              echo "  Network     : curl, wget, jq, whois, dig, nslookup, openssl"
              echo "  Languages   : node ($(node --version)), python ($(python --version 2>&1 | awk '{print $2}'))"
              echo "  Fuzzing     : pyintruder"
              echo "  Wordlists   : \$SECLISTS  -> $SECLISTS"
              echo "                \$WORDLISTS -> $WORDLISTS"
              echo ""
              echo "Run 'nix develop' or 'direnv allow' to enter this environment."
              echo ""
            '';
          };
        }
      );
    };
}
