# JUN AI Security Box

**Local AI-assisted network security monitoring — v0.2.0 prototype**

A lightweight defensive security project combining rule-based ARP anomaly detection, cryptographic integrity verification, durable SQLite event processing, local LLM analysis and a web dashboard.

## Features

- Gateway MAC change and missing gateway detection
- Unknown device detection against a signed MAC registry
- SHA-256 public key fingerprint verification and Ed25519 signatures
- Fail-closed startup verification
- Multi-event deduplication
- Durable SQLite event queue with transactional claims and restart recovery
- Local AI analysis using Ollama / Qwen 2.5 3B
- Worker shutdown handling and failure status tracking
- FastAPI dashboard, device observations and heartbeat monitoring

## Architecture

```mermaid
flowchart TD
    A[OS ARP cache] --> B[Network scanner]
    T[Signed baseline and device registry] --> C[Security harness]
    B --> C
    C --> D[Rule-based detection and deduplication]
    D --> E[(SQLite durable event queue)]
    E --> F[AI worker]
    F --> G[Ollama local LLM]
    G --> F
    F --> E
    B --> H[(Observations and heartbeat)]
    C --> H
    E --> I[FastAPI]
    H --> I
    I --> J[Web dashboard]
```

The database tracks pending, processing, completed and failed events. Interrupted processing is reset to pending on startup. AI output is advisory: it does not authorize devices, change trust files or block traffic.

## Requirements and installation

Developed and tested on macOS with Python 3.11. The scanner expects macOS-style ARP output; other platforms are not validated.

```bash
git clone https://github.com/junya17/jun-security-box.git
cd jun-security-box
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:3b
```

Install Ollama separately and run its local service before using AI analysis.

### First-time trust setup

Run commands from the repository root. On a trusted network, inspect your gateway and known devices using `route -n get default` and `python scanner.py`. Independently verify their identities before enrolling them. Do not blindly trust the ARP cache.

Create `baseline.json` with the following structure (example values only):

```json
{"gateway":{"ip":"192.0.2.1","mac":"02:00:00:00:00:01","interface":"en0"}}
```

Create `known_devices.json` with verified MAC addresses, including the gateway if appropriate:

```json
{"devices":[{"mac":"02:00:00:00:00:01"}]}
```

Replace example values with your independently verified local values. For a new installation only:

```bash
python generate_keys.py
chmod 600 private.pem
python -c 'import hashlib; from pathlib import Path; print(hashlib.sha256(Path("public.pem").read_bytes()).hexdigest())' > trusted_key.sha256
python sign_baseline.py
python sign_devices.py
python verify_devices.py
```

Keep the private key secure and offline when practical. Protect the trusted fingerprint independently from the public key and signed files. Never regenerate the fingerprint merely to bypass a verification failure. Do not commit local keys, trust files, databases or network observations. Restart the monitor after authorized trust changes; the dashboard reloads the registry on each device request.

### Run

```bash
python harness.py
```

In a second terminal, from the same repository root and activated environment:

```bash
uvicorn dashboard:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Stop the monitor with Ctrl+C and allow the active worker to finish.

## API

| Endpoint | Description |
|---|---|
| / | Dashboard |
| /events | Recent security events |
| /stats | Event processing statistics |
| /monitor | Heartbeat and monitor status |
| /devices | Latest observations and registry status |
| /docs | Interactive API documentation |

## Validation

Release preparation: 17 of 17 test scripts passed in a temporary directory containing the Python sources, using the developer's installed dependencies and local Ollama service. Tests cover signature tampering, event claims, concurrent claims, simulated interruption recovery, worker failures, deduplication and shutdown control flow.

Run the full automated suite after installing requirements:

```bash
python scripts/run_tests.py
```

Each test script runs in a separate temporary copy of Python sources and static assets, without local keys, trust files or databases. Ollama is not required: the worker test mocks its HTTP response while exercising the request and queue processing. To verify the actual local Ollama integration separately, run `python test_worker.py --live-ollama` with the model loaded.

GitHub Actions runs the suite on Linux and macOS with Python 3.11, checks resolved application dependencies with pip-audit, and scans production Python code with Bandit. Known dependency vulnerabilities or high-severity Bandit findings fail their respective checks; lower-severity findings are shown for review. These checks do not certify live ARP scanning, actual LLM behavior, or production security. Branch protection must be enabled separately if checks should be required before merging.

## Security boundaries and limitations

- ARP observations are incomplete; MAC addresses can be spoofed and do not authenticate devices. Alerts are not proof of attacks.
- Use one monitor process per database. Concurrent process startup can reset another worker's processing events.
- Recovery is at-least-once, not exactly-once. Database write failures can leave events processing until restart; partial batch failures may cause duplicates.
- Failed AI analyses are not automatically retried. LLM output can be inaccurate or influenced by untrusted data.
- Shutdown tests simulate control flow; actual power loss, SIGTERM and repeated interruption are not fully validated.
- The trust anchor is software-based; signatures do not protect against an attacker who can replace the anchor and keys.
- The dashboard has no authentication. Keep it on localhost; do not expose it to untrusted networks.
- This prototype has not undergone a comprehensive security audit. It is not a production IDS or a replacement for established security controls.

## Roadmap

- Port, socket and process monitoring
- Improved database failure recovery and process ownership
- Consistent trust reload policy
- Improved AI analysis and security testing
- Network topology and notifications
- Raspberry Pi compatibility

## 日本語

JUN AI Security Boxは、ARPキャッシュの監視、ゲートウェイのMACアドレス変化、未登録機器の検知、電子署名による信頼情報の検証、SQLiteによるイベント保存・復旧、ローカルAIによる分析を組み合わせた実験的な防御用セキュリティツールです。

macOSとPython 3.11を前提に開発しています。初回は上記の手順に従い、実際の機器情報を独立して確認したうえで登録・署名してください。監視とダッシュボードはリポジトリ直下から起動します。

公開準備時のテストは17ファイルすべて成功しました。ただし、MACアドレスだけで機器の真正性は保証できず、AI分析も攻撃の確定判断ではありません。単一監視プロセスで運用し、ダッシュボードはローカルホストに限定してください。秘密鍵やネットワーク情報は公開しないでください。

今後はポート・ソケット・プロセス監視、障害復旧の強化などを予定しています。

## License and responsible use

MIT License — see [LICENSE](LICENSE). Use only on networks you own or are authorized to monitor.

Developed in Japan.
