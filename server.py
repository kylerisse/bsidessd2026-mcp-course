#!/usr/bin/env python3
"""
BSides 2026 MCP Security Course
Simple MCP server wrapping the security tools available in the dev environment.
"""

import subprocess
import os
import logging
import sys
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("security-scanner")

LOG_FILE = os.environ.get("MCP_LOG_FILE", "mcp-server.log")
logger = logging.getLogger("security-scanner")
logger.setLevel(logging.INFO)
_fh = logging.FileHandler(LOG_FILE)
_fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logger.addHandler(_fh)
logger.info("security-scanner MCP server starting")

SECLISTS = os.environ.get("SECLISTS", "/run/current-system/sw/share/wordlists/seclists")
DEFAULT_WORDLIST = os.path.join(SECLISTS, "Discovery/Web-Content/common.txt")


def _run(cmd: list[str], timeout: int = 120) -> str:
    """Run a command and return combined stdout+stderr."""
    logger.info("running: %s", " ".join(cmd))
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        logger.info("finished: %s (exit %d)", cmd[0], result.returncode)
        output = result.stdout
        if result.stderr:
            output += "\n--- stderr ---\n" + result.stderr
        return output.strip() or "(no output)"
    except subprocess.TimeoutExpired:
        logger.warning("timed out after %ds: %s", timeout, " ".join(cmd))
        return f"Command timed out after {timeout}s: {' '.join(cmd)}"
    except FileNotFoundError:
        logger.error("tool not found: %s", cmd[0])
        return f"Tool not found: {cmd[0]} — are you inside `nix develop`?"


# ---------------------------------------------------------------------------
# Scanning tools
# ---------------------------------------------------------------------------

@mcp.tool()
def nmap_scan(target: str, flags: str = "-sV --open") -> str:
    """
    Run an nmap scan against a target host or network.

    Args:
        target: Hostname, IP address, or CIDR range to scan (e.g. 192.168.1.1, scanme.nmap.org)
        flags:  nmap flags string (default: '-sV --open'). Common options:
                  -sV   version detection
                  -sC   default scripts
                  -p-   all ports
                  -A    aggressive (OS + version + scripts + traceroute)
    """
    return _run(["nmap"] + flags.split() + [target], timeout=180)


@mcp.tool()
def nikto_scan(target: str, extra_flags: str = "") -> str:
    """
    Run a Nikto web-server vulnerability scan against a target URL.

    Args:
        target:      Target URL or host (e.g. http://example.com or 192.168.1.10)
        extra_flags: Additional nikto flags (e.g. '-p 8080 -ssl')
    """
    cmd = ["nikto", "-h", target]
    if extra_flags:
        cmd += extra_flags.split()
    return _run(cmd, timeout=300)


@mcp.tool()
def gobuster_scan(
    target: str,
    mode: str = "dir",
    wordlist: str = "",
    extra_flags: str = "",
) -> str:
    """
    Run Gobuster directory/file/DNS brute-forcing against a target.

    Args:
        target:      Target URL (dir/file mode) or domain (dns mode)
        mode:        Scan mode: 'dir', 'file', 'dns', 'vhost' (default: 'dir')
        wordlist:    Path to wordlist file. Defaults to seclists common.txt
        extra_flags: Additional gobuster flags (e.g. '-x php,html -t 50')
    """
    wl = wordlist or DEFAULT_WORDLIST
    cmd = ["gobuster", mode, "-u", target, "-w", wl]
    if extra_flags:
        cmd += extra_flags.split()
    return _run(cmd, timeout=300)


@mcp.tool()
def dirb_scan(target: str, wordlist: str = "", extra_flags: str = "") -> str:
    """
    Run dirb web content scanner against a target URL.

    Args:
        target:      Target URL (e.g. http://example.com)
        wordlist:    Path to wordlist file. Defaults to seclists common.txt
        extra_flags: Additional dirb flags (e.g. '-X .php,.html')
    """
    wl = wordlist or DEFAULT_WORDLIST
    cmd = ["dirb", target, wl]
    if extra_flags:
        cmd += extra_flags.split()
    return _run(cmd, timeout=300)


@mcp.tool()
def testssl_scan(target: str, extra_flags: str = "") -> str:
    """
    Run testssl.sh to check SSL/TLS configuration on a host.

    Args:
        target:      Host[:port] to test (e.g. example.com or example.com:8443)
        extra_flags: Additional testssl flags (e.g. '--severity HIGH')
    """
    cmd = ["testssl.sh"]
    if extra_flags:
        cmd += extra_flags.split()
    cmd.append(target)
    return _run(cmd, timeout=300)


# ---------------------------------------------------------------------------
# Network / recon tools
# ---------------------------------------------------------------------------

@mcp.tool()
def whois_lookup(domain: str) -> str:
    """
    Perform a WHOIS lookup on a domain or IP address.

    Args:
        domain: Domain name or IP address (e.g. example.com, 8.8.8.8)
    """
    return _run(["whois", domain])


@mcp.tool()
def dns_lookup(domain: str, record_type: str = "A") -> str:
    """
    Perform a DNS lookup using dig.

    Args:
        domain:      Domain to query (e.g. example.com)
        record_type: DNS record type: A, AAAA, MX, TXT, NS, CNAME, SOA, ANY (default: A)
    """
    return _run(["dig", "+noall", "+answer", record_type, domain])


@mcp.tool()
def curl_request(url: str, flags: str = "-s -L -I") -> str:
    """
    Make an HTTP request with curl.

    Args:
        url:   Target URL (e.g. https://example.com)
        flags: curl flags (default: '-s -L -I' for silent, follow-redirects, headers only).
               Use '-s -L' to fetch the response body instead.
    """
    return _run(["curl"] + flags.split() + [url], timeout=30)


@mcp.tool()
def openssl_check(host: str, port: int = 443) -> str:
    """
    Retrieve and display the TLS certificate from a host using openssl s_client.

    Args:
        host: Hostname or IP to connect to (e.g. example.com)
        port: Port number (default: 443)
    """
    # Use echo to send EOF so openssl exits immediately after the handshake
    cmd = f"echo | openssl s_client -connect {host}:{port} -showcerts 2>&1 | openssl x509 -noout -text 2>&1"
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return (result.stdout + result.stderr).strip() or "(no output)"
    except subprocess.TimeoutExpired:
        return f"openssl check timed out for {host}:{port}"


@mcp.tool()
def pyintruder_scan(
    url: str,
    wordlist: str = "",
    extra_flags: str = "",
) -> str:
    """
    Run pyintruder web fuzzer against a target URL.
    Place the fuzz marker §FUZZ§ in the URL where you want payloads injected.

    Args:
        url:         Target URL with §FUZZ§ placeholder (e.g. http://example.com/§FUZZ§)
        wordlist:    Path to wordlist. Defaults to seclists common.txt
        extra_flags: Additional pyintruder flags
    """
    wl = wordlist or DEFAULT_WORDLIST
    cmd = ["pyintruder", "-u", url, "-w", wl]
    if extra_flags:
        cmd += extra_flags.split()
    return _run(cmd, timeout=300)


if __name__ == "__main__":
    mcp.run()
