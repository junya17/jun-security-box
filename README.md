# JUN AI Security Box

**v0.3.0 release candidate — local AI-assisted network security monitoring**

[![CI](https://github.com/junya17/jun-security-box/actions/workflows/ci.yml/badge.svg)](https://github.com/junya17/jun-security-box/actions/workflows/ci.yml)

A defensive **research prototype** combining rule-based IPv4 ARP-neighbor anomaly detection, signed trust configuration, a durable SQLite event queue, optional local LLM analysis, and a FastAPI dashboard. Designed for **macOS and Linux**. Not a production intrusion detection system.

## Try the isolated demo first

If you want to explore the dashboard and event pipeline without enrolling real devices, start with the [synthetic-data Docker demo](#isolated-docker-demo-synthetic-observations-only). It uses reserved example addresses and does not scan your physical LAN.

| Component | What it demonstrates |
| --- | --- |
| ARP-neighbor observations | Rule-based identification of unexpected changes |
| Ed25519 verification | Signed trust configuration |
| SQLite | Durable event queue and restart-persistent deduplication |
| Ollama (optional) | Local, advisory AI analysis |
| FastAPI | Local observation and event dashboard |

This is an experimental defensive tool. Alerts are not proof of an attack, and the dashboard must not be exposed publicly. Read the [security boundaries](#security-boundaries-and-limitations) before use.

[Demo setup](#isolated-docker-demo-synthetic-observations-only) · [Native installation](#native-installation) · [Validation](#validation)

## What changed in v0.3.0

- macOS `arp -a` and Linux `ip -j -4 neigh` scanner support, including parsing, validation, and timeout/error handling.
- Non-root Docker image with a read-only-container option and dropped capabilities.
- Environment-based data, trust, and Ollama configuration.
- Docker Compose dashboard and isolated **synthetic-data** demo.
- Transactional, restart-persistent event deduplication in SQLite.
- SIGTERM/SIGINT graceful shutdown of the monitoring loop and worker.
- `/health` and database `/ready` endpoints.
- CI validation with Python 3.11, Python 3.12, and Docker on Ubuntu.

## Architecture

```mermaid
flowchart TD
    A[macOS ARP cache / Linux neighbor table] --> B[IPv4 network scanner]
    T[Ed25519-signed baseline and device registry] --> C[Monitor harness]
    B --> C
    C --> D[Rule-based anomaly detection]
    D --> E[(SQLite active_events + security_events)]
    E --> F[Background AI worker]
    F --> G[Optional Ollama / local Qwen model]
    F --> E
    B --> H[(Observations + heartbeat)]
    E --> I[FastAPI dashboard]
    H --> I
    T --> I
```

The monitor verifies a SHA-256 public-key fingerprint and Ed25519 signatures before starting. The event worker claims pending events transactionally and resets interrupted `processing` events to `pending` at startup. Event creation and active-incident deduplication updates commit atomically. **AI recommendations are advisory**; they cannot authorize devices, rewrite trust files, or block traffic.

## Requirements

- Python 3.11 or 3.12 and dependencies in `requirements.txt`.
- macOS or Linux for native scanning. Linux requires the `ip` command from `iproute2`.
- Optional Ollama service with `qwen2.5:3b` for local AI inference.
- Optional Docker Engine / Docker Desktop with Docker Compose v2 for the dashboard and demo.

Docker Desktop on macOS runs Linux inside a VM. Its neighbor table is **not a direct view of the Mac's physical LAN**.

## Native installation

```bash
git clone https://github.com/junya17/jun-security-box.git
cd jun-security-box
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

To enable AI analysis, install and start Ollama separately, then download the model:

```bash
ollama pull qwen2.5:3b
```

### Configure and sign trusted devices

Only enroll devices on networks you own or are authorized to monitor. Independently verify gateway/device identity; do not enroll MAC addresses based solely on an untrusted ARP cache.

Find the relevant interface and inspect observations with `python scanner.py` (macOS route information may be inspected with `route -n get default`; on Linux inspect `ip route`).

Create `baseline.json` and `known_devices.json` in the repository root, substituting independently verified addresses and the correct interface:

```json
{"gateway":{"ip":"192.0.2.1","mac":"02:00:00:00:00:01","interface":"en0"}}
```

```json
{"devices":[{"mac":"02:00:00:00:00:01"}]}
```

For a **new** trust setup only:

```bash
python generate_keys.py
chmod 600 private.pem
python -c 'import hashlib; from pathlib import Path; print(hashlib.sha256(Path("public.pem").read_bytes()).hexdigest())' > trusted_key.sha256
chmod 600 trusted_key.sha256
python sign_baseline.py
python sign_devices.py
python verify_devices.py
```

Protect `private.pem` and the trusted fingerprint from unauthorized modification. Do not regenerate the trust fingerprint to bypass verification errors. Local trust files, secrets, databases, and real network data must **never** be committed or included in container images.

### Run the monitor and dashboard

```bash
python harness.py
```

In another terminal:

```bash
.venv/bin/uvicorn dashboard:app --host 127.0.0.1 --port 8000
```

Visit <http://127.0.0.1:8000>. Stop the monitor with Ctrl+C. Allow the current worker analysis to finish; pending items can be recovered after restart.

### Runtime environment variables

| Variable | Default | Purpose |
|---|---|---|
| `JUN_DATA_DIR` | Application directory | SQLite database directory |
| `JUN_TRUST_DIR` | Application directory | Signed trust file directory |
| `JUN_OLLAMA_URL` | `http://127.0.0.1:11434/api/chat` | Local LLM endpoint |
| `JUN_OLLAMA_MODEL` | `qwen2.5:3b` | LLM model |

## Isolated Docker demo (synthetic observations only)

The demo uses reserved documentation addresses (`192.0.2.0/24`) and its own generated Ed25519 signatures. **It does not scan your physical LAN.** The private signing key is generated in memory and is never saved.

From a fresh checkout with Python dependencies installed:

```bash
python setup_demo.py
docker volume create jun-security-box_demo_data
docker compose -f compose.demo.yaml --profile demo up -d --build --wait
```

Make sure Ollama is running **on the host**, with `qwen2.5:3b` available; this demo connects to it through `host.docker.internal`, which is intended for Docker Desktop. On other Docker setups you may need to configure the host gateway or adjust `JUN_OLLAMA_URL`. Without a reachable Ollama server, event analysis will be marked failed, though rule-based detection and storage still operate.

Demo dashboard: <http://127.0.0.1:8001>

```bash
curl -fsS http://127.0.0.1:8001/health
curl -fsS http://127.0.0.1:8001/ready
curl -fsS http://127.0.0.1:8001/stats
docker compose -f compose.demo.yaml --profile demo logs -f demo-monitor
```

To stop only the isolated demo:

```bash
docker compose -f compose.demo.yaml --profile demo stop
```

To run again without regenerating the signing fixtures:

```bash
docker compose -f compose.demo.yaml --profile demo up -d --wait
```

The demo stores data in the **external** volume `jun-security-box_demo_data`. This deliberately avoids affecting the main dashboard's volume. Do not use `docker compose down -v` or delete existing volumes unless you intend to destroy stored events. Re-running `setup_demo.py` refuses to overwrite existing trust fixtures.

The separate `compose.yaml` starts a localhost-bound dashboard over its own `security_data` volume; it does **not** provision a live monitor, real trust configuration, or Ollama.

## API

| Endpoint | Purpose |
|---|---|
| `/` | Dashboard |
| `/events` | Recent security events |
| `/stats` | Queue processing statistics |
| `/monitor` | Last observed heartbeat (not proof of current monitoring) |
| `/devices` | Latest observed devices and signed registry status |
| `/health` | HTTP application health |
| `/ready` | Required SQLite tables accessible (does **not** check Ollama or trust files) |
| `/docs` | Interactive API documentation |

## Validation

- All **19 test scripts** passed in an isolated temporary source copy on the developer's system.
- GitHub Actions CI passed for **Python 3.11**, **Python 3.12** and the **Docker** job (run [51006853147](https://github.com/junya17/jun-security-box/actions/runs/51006853147)).
- Docker job builds the image, verifies non-root UID 10001, and runs 16 scanner unit tests with a read-only filesystem and dropped capabilities.
- Local manual checks used synthetic data to validate signed startup, fail-closed rejection of a tampered baseline, AI analysis through host Ollama, graceful SIGTERM shutdown and restart-persistent event deduplication.

These checks are not a security audit, real-LAN field test, or production certification. A clean-machine end-to-end demo has not yet been independently validated.

## Security boundaries and limitations

- ARP/neighbor tables are incomplete, potentially stale, and spoofable. MAC detection does **not** authenticate devices; alerts are not proof of attack.
- A single monitor should own each SQLite database. Concurrent monitors can interfere with event recovery.
- Queue processing is **at-least-once**, not exactly-once. An interrupted AI call may be repeated. Failed AI analysis is not automatically retried.
- Continuous anomalies are deduplicated across restarts. Disappearing entries are currently treated as resolved; transient observation gaps can produce new events.
- Signed configuration is protected only relative to the software trust anchor. A host-level attacker who replaces both key material and fingerprint can defeat it.
- LLM text is advisory, untrusted, and may contain errors or prompt-injection effects.
- The FastAPI dashboard has **no authentication**. Bind it to localhost; do not expose it publicly.
- The demo's trust fixture and database are **synthetic**, and Docker Desktop scans are confined to the Linux VM's network namespace.
- Linux deployment on real networks, resilience under actual power loss, long-running observation growth, and third-party security review remain unvalidated.
- Do not deploy as a production IDS or a replacement for established security controls.

## Roadmap

- Better handling of transient neighbor-cache gaps and explicit incident resolution.
- Worker/process ownership, crash recovery, database retention, and observability.
- Structured, evidence-grounded AI security analysis.
- Optional socket/process monitoring, notifications, and Raspberry Pi validation.

## 日本語

JUN AI Security Box v0.3.0 は、**macOS / Linux対応の防御用ネットワーク監視プロトタイプ**です。ARP／近隣テーブルからゲートウェイMACアドレスの変化や未登録機器を検出し、Ed25519署名で検証した設定を使用します。イベントはSQLiteに保存し、再起動しても継続中の異常を重複登録しない仕組みを備えています。AI分析はローカルのOllamaを利用します。

`python setup_demo.py` で署名付きの架空ネットワーク設定を生成し、`docker volume create jun-security-box_demo_data` の後に `docker compose -f compose.demo.yaml --profile demo up -d --build --wait` で、実LANを監視しない安全なデモを試せます。デモ画面は **http://127.0.0.1:8001** です。ホスト側のOllama起動がAI分析には必要です。

Python 3.11・3.12とDockerのCIが成功しました。ただし実LANでの本番運用・第三者監査は未実施です。MACアドレスは偽装可能であり、異常検知やAI出力は攻撃の証明ではありません。ダッシュボードを外部公開せず、監視は許可されたネットワークのみに限定してください。

## License and responsible use

MIT License — see [LICENSE](LICENSE). Use only on networks you own or are authorized to monitor.

Developed in Japan.

## Feedback and related projects

Bug reports, reproducible experiments and technical feedback are welcome via [GitHub Issues](https://github.com/junya17/jun-security-box/issues). Please avoid including private images, credentials, network identifiers or other sensitive data in public reports.

Explore more technical projects on [Junya Taniguchi's GitHub profile](https://github.com/junya17).
