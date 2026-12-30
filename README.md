# Automotive ECU / ADAS Validator — CAN · CAN-FD · Automotive Ethernet

Automated Python validation framework for multi-node **CAN / CAN-FD** and **Automotive Ethernet** ECU/ADAS buses, with CRC-8 & rolling alive-counter verification, latency/jitter SLA analysis, deterministic fault injection, and Linux diagnostic trace archiving.

## Key Engineering Highlights
- **CAN / CAN-FD Frame Codec & Validator:** Validates arbitration IDs, payload length (8B / up to 64B), CRC-8 checksums, and rolling sequence (alive) counters.
- **Automotive Ethernet Latency & Packet-Loss Analyzer:** Computes throughput, P95/P99 latency, inter-packet jitter, and out-of-order frame rates across SOME/IP-style telemetry streams.
- **Fault Injection Engine:** Replays deterministic corrupted traces (bit flips, dropped frames, latency spikes) to verify negative-path detection.
- **Diagnostic Bundle Archiver:** Produces compressed timestamped JSON/metadata archives for defect reproduction and Jira triage.

## Quick Start
```bash
pip install -r requirements.txt
pytest -v --junitxml=reports/ecu_junit.xml
```

## Built By
**Suramouli Naga Sandeep** — Automation & Embedded Validation Engineer
LinkedIn: https://linkedin.com/in/suramouli-sandeep | GitHub: https://github.com/suramouli11
