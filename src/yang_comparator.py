import json
from pathlib import Path
from typing import Any, Dict, List


def load_baseline(baseline_path: str = "config/baseline_interfaces.json") -> Dict[str, Any]:
    """Load the golden interface configuration baseline from a JSON file."""
    path = Path(baseline_path)
    if not path.is_file():
        raise FileNotFoundError(f"Baseline configuration file not found: {baseline_path}")

    with path.open("r", encoding="utf-8") as file_handle:
        return json.load(file_handle)


def compare_interfaces(
    baseline: Dict[str, Any],
    live_state: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Compare live operational interface data against the golden baseline.

    Only interfaces defined in the baseline are audited so untracked default
    router interfaces do not trigger false-positive drift alerts.
    """
    baseline_ifaces = baseline.get("interfaces", baseline)
    live_ifaces = live_state.get("interfaces", live_state)
    discrepancies: List[Dict[str, Any]] = []

    for iface_name, expected_config in baseline_ifaces.items():
        if iface_name not in live_ifaces:
            discrepancies.append(
                {
                    "interface": iface_name,
                    "field": "presence",
                    "expected": "present",
                    "actual": "missing",
                }
            )
            continue

        actual_config = live_ifaces[iface_name]
        for field, expected_value in expected_config.items():
            actual_value = actual_config.get(field, "UNCONFIGURED")
            if actual_value != expected_value:
                discrepancies.append(
                    {
                        "interface": iface_name,
                        "field": field,
                        "expected": expected_value,
                        "actual": actual_value,
                    }
                )

    return discrepancies


def format_discrepancies_markdown(
    device_name: str,
    discrepancies: List[Dict[str, Any]],
) -> str:
    """Format detected configuration drift into a Webex-compatible Markdown summary."""
    if not discrepancies:
        return f"**Audit Passed ({device_name}):** No configuration drift detected."

    lines = [
        f"### Configuration Drift Detected on `{device_name}`",
        f"**Total Discrepancies:** {len(discrepancies)}",
        "",
    ]
    for item in discrepancies:
        lines.append(
            f"- **{item['interface']}** (`{item['field']}`): "
            f"expected `{item['expected']}`, found `{item['actual']}`"
        )
    return "\n".join(lines)