import os
import sys
from typing import Any, Dict, List

from dotenv import load_dotenv

from netconf_client import fetch_interfaces
from webex_notifier import notify_audit_results
from yang_comparator import (
    compare_interfaces,
    format_discrepancies_markdown,
    load_baseline,
)

load_dotenv()


def run_audit(baseline_path: str = "config/baseline_interfaces.json") -> List[Dict[str, Any]]:
    """Execute a full NETCONF-to-YANG configuration audit and alert on drift."""
    print(f"[INFO] Loading golden configuration baseline from {baseline_path}...")
    baseline = load_baseline(baseline_path)
    device_label = baseline.get("device") or os.getenv("NETCONF_HOST", "IOS-XE-Target-Router")

    print(f"[INFO] Connecting to {device_label} via NETCONF (port {os.getenv('NETCONF_PORT', '830')})...")
    live_state = fetch_interfaces()

    print("[INFO] Comparing live running interface configuration against baseline...")
    discrepancies = compare_interfaces(baseline, live_state)

    if not discrepancies:
        print(f"[OK] Audit passed for {device_label}: 0 discrepancies detected.")
        return []

    print(f"[ALERT] Detected {len(discrepancies)} configuration discrepancy(ies) on {device_label}!")
    print(format_discrepancies_markdown(device_label, discrepancies))

    notified = notify_audit_results(device_label, discrepancies)
    if not notified:
        raise RuntimeError(f"Failed to deliver Webex drift alert for {device_label}.")

    return discrepancies


if __name__ == "__main__":
    try:
        run_audit()
    except Exception as exc:
        print(f"[ERROR] Network configuration audit failed: {exc}", file=sys.stderr)
        sys.exit(1)