import os
from datetime import datetime, timezone
from typing import Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

WEBEX_MESSAGES_URL = "https://webexapis.com/v1/messages"


def format_discrepancy_markdown(device_host: str, discrepancies: List[Dict[str, str]]) -> str:
    """Build a structured Webex Markdown alert from detected configuration drift."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        "### 🚨 Network Configuration Drift Detected",
        f"**Target Device:** `{device_host}`  ",
        f"**Audit Timestamp:** `{timestamp}`  ",
        f"**Total Discrepancies:** `{len(discrepancies)}`",
        "",
        "#### Interface Findings",
    ]

    for item in discrepancies:
        iface = item.get("interface", "Unknown")
        param = item.get("parameter", "Unknown")
        expected = item.get("expected", "N/A")
        actual = item.get("actual", "N/A")
        lines.append(
            f"* **`{iface}`** — **{param}**: expected `{expected}`, found `{actual}`"
        )

    lines.append("")
    lines.append("_Action Required: Level 1 Support must verify change authorization or remediate._")
    return "\n".join(lines)


def send_webex_alert(
    markdown_message: str,
    bot_token: Optional[str] = None,
    room_id: Optional[str] = None,
) -> bool:
    """Send a Markdown-formatted message to a Cisco Webex Teams room."""
    token = bot_token or os.getenv("WEBEX_BOT_TOKEN")
    target_room = room_id or os.getenv("WEBEX_ROOM_ID")

    if not token or not target_room:
        print("[ERROR] Missing WEBEX_BOT_TOKEN or WEBEX_ROOM_ID in environment variables.")
        return False

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "roomId": target_room,
        "markdown": markdown_message,
    }

    try:
        response = requests.post(
            WEBEX_MESSAGES_URL,
            headers=headers,
            json=payload,
            timeout=10,
        )
        response.raise_for_status()
        print("[INFO] Webex alert delivered successfully.")
        return True
    except requests.exceptions.RequestException as exc:
        print(f"[ERROR] Failed to send Webex alert: {exc}")
        return False


def notify_audit_results(device_host: str, discrepancies: List[Dict[str, str]]) -> bool:
    """Format and dispatch an alert only if configuration discrepancies exist."""
    if not discrepancies:
        print(f"[INFO] {device_host} is compliant with baseline. No Webex alert sent.")
        return True

    message = format_discrepancy_markdown(device_host, discrepancies)
    return send_webex_alert(message)


if __name__ == "__main__":
    sample_discrepancies = [
        {
            "interface": "GigabitEthernet1",
            "parameter": "description",
            "expected": "UPLINK-TO-CORE",
            "actual": "TEMP-UNCONFIGURED",
        },
        {
            "interface": "Loopback0",
            "parameter": "enabled",
            "expected": "True",
            "actual": "False",
        },
    ]
    notify_audit_results("sandbox-iosxe-latest-1.cisco.com", sample_discrepancies)