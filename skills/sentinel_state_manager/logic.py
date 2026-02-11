import json
from pathlib import Path
from datetime import datetime

STATE_FILE = Path("state/market_state.json")


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2))


def _context_hash(packet):
    s = packet["sensor_readings"]
    return hash((
        s.get("htf_trend_bias"),
        s.get("zigzag_direction"),
        s.get("local_ema_stack"),
        s.get("zigzag_valid"),
    ))


def should_audit(packet):
    state = load_state()
    current_hash = _context_hash(packet)

    # If same context as last time → suppress
    if state.get("last_context_hash") == current_hash:
        return False

    # Otherwise, update state and allow audit
    state["last_context_hash"] = current_hash
    state["last_audit_time"] = datetime.utcnow().isoformat()

    save_state(state)
    return True
