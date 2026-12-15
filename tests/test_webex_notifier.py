import inspect
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
import webex_notifier


class TestWebexNotifier(unittest.TestCase):
    @patch.dict(os.environ, {"WEBEX_BOT_TOKEN": "mock_token", "WEBEX_ROOM_ID": "mock_room_id"})
    @patch("webex_notifier.requests.post")
    def test_webex_alert_posts_to_api(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        send_fn = next(
            (
                getattr(webex_notifier, name)
                for name in dir(webex_notifier)
                if callable(getattr(webex_notifier, name))
                and any(k in name.lower() for k in ("send", "notify", "post", "alert"))
            ),
            None,
        )
        self.assertIsNotNone(send_fn, "No alert-sending function found in webex_notifier.py")

        args = []
        for param in inspect.signature(send_fn).parameters.values():
            if param.default is not inspect.Parameter.empty:
                continue
            pname = param.name.lower()
            if "token" in pname:
                args.append("mock_token")
            elif "room" in pname:
                args.append("mock_room_id")
            elif any(k in pname for k in ("discrepanc", "diff", "drift", "change", "item")):
                args.append([
                    {
                        "interface": "GigabitEthernet1",
                        "field": "description",
                        "expected": "WAN-UPLINK",
                        "actual": "UNCONFIGURED",
                    }
                ])
            else:
                args.append("Configuration drift detected on GigabitEthernet1")

        send_fn(*args)
        self.assertTrue(mock_post.called, "Expected requests.post to be triggered")


if __name__ == "__main__":
    unittest.main()