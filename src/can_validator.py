from dataclasses import dataclass
from typing import List, Tuple


def crc8_sae_j1850(data: bytes) -> int:
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x1D) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc ^ 0xFF


@dataclass
class CANFrame:
    arb_id: int
    timestamp_ms: float
    payload: bytes
    is_fd: bool = False
    alive_counter: int = 0
    crc: int = 0


def build_valid_frame(arb_id: int, timestamp_ms: float, body: bytes, alive_counter: int, is_fd: bool = False) -> CANFrame:
    raw = bytes([alive_counter & 0x0F]) + body
    return CANFrame(
        arb_id=arb_id,
        timestamp_ms=timestamp_ms,
        payload=raw,
        is_fd=is_fd,
        alive_counter=alive_counter & 0x0F,
        crc=crc8_sae_j1850(raw),
    )


def validate_can_stream(frames: List[CANFrame], max_dlc: int = 64) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    last_counter = {}
    for idx, frame in enumerate(frames):
        limit = max_dlc if frame.is_fd else 8
        if len(frame.payload) > limit:
            errors.append(f"idx={idx} arb=0x{frame.arb_id:X}: DLC overflow ({len(frame.payload)} > {limit})")
        expected_crc = crc8_sae_j1850(frame.payload)
        if frame.crc != expected_crc:
            errors.append(f"idx={idx} arb=0x{frame.arb_id:X}: CRC mismatch (got=0x{frame.crc:02X}, exp=0x{expected_crc:02X})")
        if frame.arb_id in last_counter:
            exp_ctr = (last_counter[frame.arb_id] + 1) & 0x0F
            if frame.alive_counter != exp_ctr:
                errors.append(f"idx={idx} arb=0x{frame.arb_id:X}: alive counter gap (got={frame.alive_counter}, exp={exp_ctr})")
        last_counter[frame.arb_id] = frame.alive_counter
    return len(errors) == 0, errors
