#!/usr/bin/env python3
"""Export selected Linux SOC configs as sanitized reference copies.

Run on the authorized central Ubuntu VM. This only reads allowlisted text
configuration files and creates a local ZIP; it does not change services.
Always manually review the ZIP before sharing or committing it.
"""
import argparse
import glob
import ipaddress
import os
from pathlib import Path
import re
import zipfile

ALLOWLIST = [
    "/etc/rsyslog.conf",
    "/etc/rsyslog.d/*.conf",
    "/etc/filebeat/filebeat.yml",
    "/etc/filebeat/modules.d/*.yml",
    "/etc/logstash/logstash.yml",
    "/etc/logstash/pipelines.yml",
    "/etc/logstash/conf.d/*.conf",
    "/etc/elasticsearch/elasticsearch.yml",
    "/etc/kibana/kibana.yml",
]

SENSITIVE_KEYS = re.compile(
    r"(?i)(?:^|[\s.{\[,\"'])"
    r"(?:[\w.-]*\.)?"
    r"(?:password|passwd|passphrase|api[_-]?key|apikey|"
    r"access[_-]?token|refresh[_-]?token|auth[_-]?token|"
    r"service[_-]?account[_-]?token|enrollment[_-]?token|"
    r"encryption[_-]?key|authorization|client[_-]?secret|"
    r"secret[_-]?key|cloud\.auth)"
    r"[\"']?\s*(?::|=>|=)"
)
AUTH_URL = re.compile(r"(?i)\b(https?://)[^\s/@]+:[^\s/@]+@")
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
PEM_START = re.compile(r"-----BEGIN [A-Z0-9 ]+-----")
PEM_END = re.compile(r"-----END [A-Z0-9 ]+-----")
COMMENT_SECRET = re.compile(r"(?i)^\s*#.*\b(password|passphrase|api[_ -]?key|token|encryption[_ -]?key|secret)\b")


def redact_ip(match):
    try:
        address = ipaddress.ip_address(match.group(0))
    except ValueError:
        return match.group(0)
    if address.is_loopback or address.is_unspecified or address.is_multicast:
        return match.group(0)
    if address.is_private or address in ipaddress.ip_network("100.64.0.0/10"):
        return "PRIVATE_IP_REDACTED"
    # Preserve example addresses, but avoid publishing other concrete addresses.
    if any(address in ipaddress.ip_network(net) for net in
           ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")):
        return match.group(0)
    return "IP_REDACTED"


def sanitize(content):
    out = []
    pem = False
    skip_indent = None
    redactions = 0
    for line in content.splitlines():
        indent = len(line) - len(line.lstrip(" "))
        if pem:
            if PEM_END.search(line):
                pem = False
            continue
        if PEM_START.search(line):
            out.append("# [REDACTED embedded certificate/key block]")
            redactions += 1
            pem = not bool(PEM_END.search(line))
            continue
        if skip_indent is not None:
            if not line.strip() or indent > skip_indent:
                continue
            skip_indent = None
        if SENSITIVE_KEYS.search(line) or COMMENT_SECRET.search(line):
            out.append(" " * indent + "# [REDACTED sensitive setting; configure locally]")
            redactions += 1
            # YAML block scalar or multiline value: skip its continuation.
            if re.search(r"[:=]\s*[|>][-+]?\s*(?:#.*)?$", line):
                skip_indent = indent
            continue
        line = AUTH_URL.sub(r"\1REDACTED@", line)
        line = IPV4.sub(redact_ip, line)
        out.append(line)
    return "\n".join(out) + "\n", redactions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New output ZIP path")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output ZIP already exists. Choose a new filename.")
    paths = sorted({name for pattern in ALLOWLIST for name in glob.glob(pattern)})
    included = []
    skipped = []
    # Restrict the ZIP permissions until the owner reviews it.
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f, zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
        for name in paths:
            p = Path(name)
            try:
                if not p.is_file() or p.is_symlink():
                    skipped.append(f"{name}: not a regular non-symlink file")
                    continue
                if p.stat().st_size > 2_000_000:
                    skipped.append(f"{name}: over size limit")
                    continue
                raw = p.read_text(encoding="utf-8")
                clean, count = sanitize(raw)
            except (OSError, UnicodeError) as exc:
                skipped.append(f"{name}: {type(exc).__name__}")
                continue
            z.writestr("sanitized/" + name.lstrip("/"), clean)
            included.append(f"{name} — {count} sensitive line/block redactions")
        z.writestr("REVIEW_BEFORE_SHARING.txt",
                   "Sanitized copies from the running VM. NOT ready-to-deploy files.\n"
                   "Review every file manually for residual credentials, private URLs, "
                   "host identifiers and embedded secrets before sharing or committing.\n"
                   "Credential settings have been removed and private addresses replaced.\n\n"
                   "Included:\n" + "\n".join(included) +
                   "\n\nSkipped:\n" + "\n".join(skipped) + "\n")
    if "SUDO_UID" in os.environ and "SUDO_GID" in os.environ:
        os.chown(args.output, int(os.environ["SUDO_UID"]), int(os.environ["SUDO_GID"]))
    print(f"Created {args.output} with {len(included)} sanitized configuration files.")
    print("Review every file before sharing. No services were changed.")


if __name__ == "__main__":
    main()
