from dataclasses import dataclass
from typing import Dict, List


@dataclass
class EthPacket:
    seq: int
    send_ts_ms: float
    recv_ts_ms: float
    size_bytes: int
    service_id: int = 0x1201


def analyze_eth_stream(packets: List[EthPacket], expected_count: int) -> Dict[str, float]:
    if not packets:
        return {"max_latency_ms": 0.0, "avg_latency_ms": 0.0, "jitter_ms": 0.0, "loss_pct": 100.0, "out_of_order": 0}
    latencies = [round(p.recv_ts_ms - p.send_ts_ms, 4) for p in packets]
    diffs = [abs(latencies[i] - latencies[i - 1]) for i in range(1, len(latencies))]
    ooo = sum(1 for i in range(1, len(packets)) if packets[i].seq < packets[i - 1].seq)
    loss_pct = max(0.0, ((expected_count - len(packets)) / expected_count) * 100.0) if expected_count else 0.0
    return {
        "max_latency_ms": round(max(latencies), 4),
        "avg_latency_ms": round(sum(latencies) / len(latencies), 4),
        "jitter_ms": round(max(diffs), 4) if diffs else 0.0,
        "loss_pct": round(loss_pct, 3),
        "out_of_order": ooo,
    }
