# Build Your First MCP Server: Automate Security Scans with AI

**Instructors:** Kannan Prabu Ramamoorthy, Swarup Natukula

## About

This workshop is hands-on and pragmatic. Attendees will create their first MCP server from scratch and integrate essential security tools into the MCP pipeline, learning how to write Python adapters that invoke scanners, normalize diverse outputs, and securely forward results into an LLM for analysis. We'll demonstrate how large language models process raw scan output, correlate findings across multiple tools, and generate concise, actionable remediation reports that are understandable to engineering and product teams.

AIPentestMCPBot is an AI-driven security testing framework that combines industry-standard security tools (Nmap, Nikto, TestSSL.sh, Security Headers, and a Ping scanner) with Claude AI via the Model Context Protocol (MCP). The framework enables security professionals to perform thorough network reconnaissance and vulnerability assessments using natural-language commands, significantly lowering the learning curve and accelerating testing workflows. By abstracting command-line complexity behind a conversational interface, teams can run broad reconnaissance, targeted vulnerability checks, and quick re-tests without needing deep familiarity with every scanner's flags and output formats.

Imagine typing simple, natural-language commands like:

- "Ping sweep 10.0.0.0/24 network"
- "Scan http://example.com for web vulnerabilities"
- "Find missing security headers at http://example.com"

and having your MCP server orchestrate the right scanners, aggregate and normalize results, and return an LLM-generated, prioritized report you can act on immediately.

## Prerequisites

- [Nix](https://nixos.org/) with flakes enabled
- [Claude Desktop](https://claude.ai/download)

## Getting Started

Clone the repository and enter the development shell:

```sh
git clone https://github.com/kylerisse/bsides-mcp-course.git
cd bsides-mcp-course
nix develop
```

This drops you into a shell with all required tools pre-installed:

| Category | Tools |
|---|---|
| Security scanning | nmap, nikto, gobuster, dirb, testssl.sh |
| Network utilities | curl, wget, jq, whois, dig, nslookup, openssl |
| Languages | Node.js, Python 3 |
| Python packages | mcp, httpx, pydantic, rich, jinja2, requests, colorama |
| Fuzzing | pyintruder |
| Wordlists | SecLists (full collection) |

### Environment Variables

| Variable | Description |
|---|---|
| `$SECLISTS` | Path to the full SecLists wordlist collection |
| `$WORDLISTS` | Shortcut to `$SECLISTS/Discovery/Web-Content/` |
