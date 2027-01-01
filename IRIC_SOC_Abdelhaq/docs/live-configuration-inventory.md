# Live Linux files to retrieve and review

The following paths identify the intended configuration files on Abdelhaq's
Ubuntu server. The package contains examples, not a verified live snapshot.

| Component | Live path | Status |
| --- | --- | --- |
| rsyslog | `/etc/rsyslog.conf`, `/etc/rsyslog.d/10-receiver.conf` | Receiver recovered from project notes; base config not exported |
| Filebeat | `/etc/filebeat/filebeat.yml` | Remote input recovered; full live file not exported |
| Filebeat modules (if customized) | `/etc/filebeat/modules.d/*.yml` | Check live server |
| Logstash | `/etc/logstash/conf.d/*.conf`, `/etc/logstash/pipelines.yml`, `/etc/logstash/logstash.yml` | Pipeline reference only; actual filters and service settings still needed |
| Elasticsearch | `/etc/elasticsearch/elasticsearch.yml` | Reference only; actual YAML still needed |
| Kibana | `/etc/kibana/kibana.yml` | Reference only; actual YAML still needed |
| Kibana Saved Objects | Stack Management → Saved Objects | Original exports included; live modifications not captured |
| Security detection rules | Security → Rules → Detection rules | Original 23-rule export included; later synthetic rule needs a live export |

## Safe local checks

```bash
systemctl is-active rsyslog filebeat logstash elasticsearch kibana
sudo ss -ltnp 'sport = :514'
sudo ss -ltnp 'sport = :5044'
sudo filebeat test config
sudo filebeat test output
```

Review the live files individually and create sanitized copies before committing.
Keep security keystores, private certificates, credentials, and raw logs outside
the repository. Never upload an archive of the complete /etc directory.
