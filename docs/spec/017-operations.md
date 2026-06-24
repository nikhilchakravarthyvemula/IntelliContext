# 017. Operations

**Status:** done

## Health Endpoints

### `GET /health`

Basic health check. Returns 200 if process is running.

```bash
curl http://localhost:8787/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

### `GET /livez`

Liveness check. Returns 200 if process is alive.

```bash
curl http://localhost:8787/livez
```

---

### `GET /readyz`

Readiness check. Returns 200 if ready to serve traffic.

```bash
curl http://localhost:8787/readyz
```

**Response:**
```json
{
  "ready": true,
  "checks": {
    "database": true,
    "cache": true,
    "provider": true
  }
}
```

---

## Logs

### Log Locations

| Installation | Location |
|-------------|----------|
| Docker | `docker logs intellicontext` |
| Native | `~/.intellicontext/logs/` |
| Systemd | `journalctl -u intellicontext` |

### Log Levels

Set via CLI flag or `RUST_LOG` env var for the Rust proxy:
```bash
# Python proxy
intellicontext proxy --log-level debug

# Rust proxy
RUST_LOG=debug intellicontext-proxy --upstream http://...
```

---

## Metrics

### Prometheus

**Scrape Config:**
```yaml
scrape_configs:
  - job_name: 'intellicontext'
    static_configs:
      - targets: ['localhost:8787']
    metrics_path: '/metrics'
```

---

## Upgrade Procedure

### Docker

```bash
docker pull intellicontext-ai/intellicontext:latest
docker-compose down
docker-compose up -d
```

### Native

```bash
pip install --upgrade intellicontext-ai
# Restart intellicontext service
```

### Embedded

```bash
pip install --upgrade intellicontext-ai
# Restart application
```

---

## Rollback

### Docker

```bash
docker-compose down
docker tag intellicontext-ai/intellicontext:latest intellicontext-ai/intellicontext:rollback
# Edit docker-compose.yml to use rollback tag
docker-compose up -d
```

---

## Monitoring

### Key Metrics to Watch

1. **Request rate** — requests per second
2. **Error rate** — 4xx + 5xx / total
3. **Savings rate** — average savings percentage
4. **Latency** — p50, p95, p99
5. **Cache hit rate** — hits / total

**Prometheus queries:**
```promql
# Request rate
rate(intellicontext_requests_total[5m])

# Error rate
rate(intellicontext_errors_total[5m]) / rate(intellicontext_requests_total[5m])

# Average savings
rate(intellicontext_tokens_original[5m] - intellicontext_tokens_compressed[5m]) / rate(intellicontext_tokens_original[5m])

# Cache hit rate
rate(intellicontext_cache_hits_total[5m]) / (rate(intellicontext_cache_hits_total[5m]) + rate(intellicontext_cache_misses_total[5m]))
```

---

## Runbook

| Symptom | Cause | Solution |
|---------|-------|----------|
| "Connection refused" | Proxy not running | Start it with `intellicontext proxy` |
| "Cache miss on every request" | Cache disabled | Start without `--no-cache` |
| "No savings shown" | Database locked | Check file permissions |
| "Provider timeout" | Network issue | Check firewall/proxy |

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0-draft | 2026-04-16 | Initial operations document |
