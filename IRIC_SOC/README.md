# IRIC SOC — Abdelhaq configuration package

**Project:** Centralized Linux logging, auditing and intrusion detection  
**Owner of this contribution:** Abdelhaq — IRIC 1, ENSA Khouribga  
**Stack:** rsyslog → Filebeat → Logstash → Elasticsearch → Kibana (8.15)

This package contains the original saved dashboard/detection-rule exports and the
parts of the collector configuration recovered from the project documentation.
The receiver and Filebeat files are **documented configuration excerpts**, with
the private collector address replaced by a placeholder. Other service files
are **reference examples**, not byte-for-byte exports from Ubuntu. See the
inventory for which live files still need to be retrieved.

## Repository layout

| Directory | Contents |
| --- | --- |
| `kibana/saved-objects/` | Original advanced SOC dashboard and earlier team/Apache dashboard exports |
| `kibana/detection-rules/` | Original 23-rule Elastic Security import package |
| `config/rsyslog/` | Documented central receiver configuration (redacted) |
| `config/filebeat/` | Documented remote input and reconstructed local input/output settings |
| `config/logstash/` | Reference Beats-to-Elasticsearch pipeline; live filters still need export |
| `config/elasticsearch/` | Reference local service settings, not the live security-generated YAML |
| `config/kibana/` | Reference Kibana settings, not the live YAML |
| `docs/` | Live configuration inventory and synthetic alert evidence summary |
| `tools/` | Read-only export helper for the live Ubuntu server |

## Architecture

```text
Team Linux VMs → private Tailscale network → rsyslog on Ubuntu:514
               → /var/log/remote/<hostname>/syslog.log
               → Filebeat → Logstash on localhost:5044
               → Elasticsearch → Kibana dashboards and alerts
```

## Review and import

1. Review each `.example` file alongside the live service configuration.
   Do not overwrite a working configuration or security-generated certificate
   settings with these excerpts. Replace placeholders locally.
2. In Kibana 8.15, import the advanced dashboard from **Stack Management →
   Saved Objects → Import**. The earlier dashboard is included separately as a
   historical alternative. It is not necessary to import both.
3. Import the rule package from **Security → Rules → Detection rules → Import rules**.
   Review index patterns, data mappings and rule schedules before enabling rules
   in the authorized lab. The original rule package has 23 rules.
4. Preserve the existing Ubuntu VM Logs data view and verify the actual index
   names and fields used by the running pipeline.

## Private configuration

No account passwords, enrollment tokens, API keys, private TLS keys, original
application logs, or actual Tailscale addresses are included. Never commit these
items. Provision credentials in the relevant service keystore and keep the
central receiver and dashboard restricted to the authorized private network.

The separate synthetic failed-login rule was validated later in Kibana but its
original saved export was not recovered; its observed settings are documented
under `docs/`. The original NDJSON exports are unchanged.

## Recover the actual Ubuntu files

Copy `tools/collect_live_configs.py` to the central Ubuntu VM using your
authorized file-transfer method. While logged in to that VM, run:

```bash
sudo python3 collect_live_configs.py "$HOME/IRIC-live-configs.zip"
```

The helper reads only allowlisted service configuration files and produces a
local ZIP of sanitized copies. It does not change services. Inspect every file
before transferring or committing it: automatic redaction does not guarantee
that every possible secret format was recognized. Keep the original private
files on the VM. Export later Kibana saved objects and rules separately through
the Kibana UI, if needed.
