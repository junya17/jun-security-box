# JUN AI Security Box

**AI-powered network security monitoring system**

Version: 0.1.0 — Prototype

JUN AI Security Box is a lightweight network security monitoring system that combines deterministic anomaly detection, cryptographic integrity verification, local AI analysis, and a real-time web dashboard.

The project explores how operating systems, networking, cryptography, databases, and artificial intelligence can work together to build a defensive security system.

## Features

- ARP cache monitoring
- Gateway MAC address change detection
- SHA-256 public key pinning
- Ed25519 baseline signature verification
- Fail-closed startup verification
- Local LLM-powered security analysis
- Asynchronous AI processing
- Persistent security event storage
- Basic crash recovery
- Event deduplication
- Real-time web dashboard
- Heartbeat monitoring and visualization

## System Architecture

```mermaid
flowchart TD
    A[OS Kernel / ARP Cache] --> B[Network Scanner]
    B --> C[Security Harness]
    T[Signed Baseline] --> C
    C --> D[Anomaly Detector]
    D --> E[Event Deduplication]
    E --> F[Event Queue]
    F --> G[AI Worker]
    G --> H[Ollama / Local LLM]
    H --> G
    G --> I[(SQLite)]
    B --> I
    C --> J[Heartbeat]
    J --> I
    I --> K[FastAPI]
    K --> L[Web Dashboard]
```

## Security Design

The system separates deterministic security decisions from AI-generated analysis.

The security harness verifies the pinned public key and the digital signature of the network baseline before authorizing startup.

Security events are detected by rule-based logic. The local language model provides advisory analysis but does not have authority to modify the trusted baseline or automatically block network traffic.

## Technology Stack

| Component | Technology |
|---|---|
| Core | Python 3.11 |
| Networking | ARP, IPv4, MAC addresses |
| Cryptography | SHA-256, Ed25519 |
| Database | SQLite |
| Concurrency | Python threading and queues |
| Local AI | Ollama, Qwen 2.5 |
| Backend | FastAPI, Uvicorn |
| Frontend | HTML, CSS, JavaScript, SVG |

## Project Structure

```text
jun-security-box/
├── scanner.py
├── detector.py
├── harness.py
├── database.py
├── events.py
├── dedup.py
├── worker.py
├── analyst.py
├── heartbeat.py
├── dashboard.py
├── generate_keys.py
├── sign_baseline.py
├── verify_baseline.py
├── integrity.py
├── static/
│   └── index.html
├── requirements.txt
└── README.md
```

## Installation

Create a Python virtual environment and install the dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Install Ollama and download the local language model.

```bash
ollama pull qwen2.5:3b
```

Before starting the monitoring system, configure a verified network baseline, generate cryptographic keys, sign the baseline, and configure the trusted public key fingerprint.

Environment-specific configuration files, cryptographic keys, and monitoring databases are intentionally excluded from this repository.

## Usage

Start Ollama if it is not already running.

Start the security monitoring system:

```bash
python harness.py
```

In a separate terminal, start the dashboard:

```bash
uvicorn dashboard:app --host 127.0.0.1 --port 8000
```

Open the dashboard:

http://127.0.0.1:8000

## API Endpoints

| Endpoint | Description |
|---|---|
| `/` | Web dashboard |
| `/events` | Security event history |
| `/stats` | Event processing statistics |
| `/monitor` | Monitoring status and heartbeat |
| `/devices` | Latest observed network devices |
| `/docs` | Interactive API documentation |

## Current Limitations

- ARP cache observations do not provide complete network visibility.
- MAC address changes do not necessarily indicate an attack.
- AI-generated analysis may contain inaccuracies.
- The software-based trust anchor requires additional protection.
- Crash recovery and queue management are limited.
- The dashboard does not currently provide authentication.
- Raspberry Pi compatibility has not yet been validated.
- The system has not undergone a comprehensive security audit.

This project is an experimental defensive security prototype, not a replacement for production-grade security software.

## Roadmap

- [x] Network monitoring
- [x] Cryptographic baseline verification
- [x] Gateway anomaly detection
- [x] Local AI analysis
- [x] Persistent event storage
- [x] Real-time dashboard
- [x] Heartbeat monitoring
- [ ] Unknown device detection
- [ ] Consistent scan snapshots
- [ ] Network topology visualization
- [ ] Mobile security notifications
- [ ] MCP integration
- [ ] Raspberry Pi deployment
- [ ] Automated service recovery
- [ ] Extended security testing

## Project Vision

To develop an affordable, privacy-conscious, AI-assisted security monitoring system for homes and small businesses.

The long-term goal is to combine local artificial intelligence, trustworthy system architecture, and dedicated hardware into an accessible defensive security platform.

## Disclaimer

Use this software only on networks that you own or are authorized to monitor.

Developed in Japan.
