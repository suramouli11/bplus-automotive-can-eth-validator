from pathlib import Path
import yaml
from src.can_validator import build_valid_frame, validate_can_stream
from src.eth_analyzer import EthPacket, analyze_eth_stream
from src.trace_archiver import archive_diagnostic_bundle

CFG = yaml.safe_load(Path("config/adas_signals.yaml").read_text(encoding="utf-8"))


def test_valid_can_fd_stream_passes():
    frames = [
        build_valid_frame(0x101, i * 20.0, bytes(range(15)), alive_counter=i, is_fd=True)
        for i in range(20)
    ]
    ok, errors = validate_can_stream(frames)
    assert ok is True
    assert errors == []


def test_can_fault_injection_detects_crc_and_counter_drop():
    frames = [
        build_valid_frame(0x205, 0.0, b"ABCDEFG", alive_counter=0, is_fd=False),
        build_valid_frame(0x205, 20.0, b"ABCDEFG", alive_counter=2, is_fd=False),  # skipped counter 1
    ]
    frames[1].crc ^= 0xFF  # bit flip fault
    ok, errors = validate_can_stream(frames)
    assert ok is False
    assert any("CRC mismatch" in e for e in errors)
    assert any("alive counter gap" in e for e in errors)


def test_automotive_eth_latency_jitter_and_archive(tmp_path):
    packets = [
        EthPacket(seq=i, send_ts_ms=i * 10.0, recv_ts_ms=i * 10.0 + 1.8 + (0.2 if i % 2 else 0.0), size_bytes=1024)
        for i in range(50)
    ]
    metrics = analyze_eth_stream(packets, expected_count=50)
    assert metrics["max_latency_ms"] <= CFG["bus_limits"]["max_eth_latency_ms"]
    assert metrics["jitter_ms"] <= CFG["bus_limits"]["max_eth_jitter_ms"]
    assert metrics["loss_pct"] <= CFG["bus_limits"]["max_packet_loss_pct"]
    assert metrics["out_of_order"] == 0

    bundle = archive_diagnostic_bundle(tmp_path, "adas_ci", [], metrics)
    assert bundle.exists()
