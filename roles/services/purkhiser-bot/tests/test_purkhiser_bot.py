import io
import json
import os
import runpy
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch


with patch.dict(
    os.environ, TELEGRAM_TOKEN="test", TELEGRAM_CHANNEL="test", PURKHISER_BOT_PORT="0"
):
    bot = runpy.run_path(
        str(Path(__file__).parents[1] / "files/purkhiser-bot-server.py")
    )


def parse_error():
    body = io.BytesIO(b"""{"description":"Bad Request: can't parse entities"}""")
    return urllib.error.HTTPError("", 400, "", {}, body)


class NotificationTest(unittest.TestCase):
    @patch("urllib.request.urlopen")
    def test_literal_url_after_markdown_rejection(self, post):
        text = "https://example.org/reserve?num_people=3"
        post.side_effect = [parse_error(), io.BytesIO()]

        bot["send_text"]("test", text)

        payload = {"text": text, "chat_id": "test"}
        self.assertEqual(
            [json.loads(call.args[0].data) for call in post.call_args_list],
            [{**payload, "parse_mode": "Markdown"}, payload],
        )

    @patch("urllib.request.urlopen")
    def test_plain_text_rejection_propagates(self, post):
        post.side_effect = [parse_error(), parse_error()]

        with self.assertRaises(urllib.error.HTTPError):
            bot["send_text"]("test", "num_people=3")

        self.assertEqual(post.call_count, 2)

    @patch("urllib.request.urlopen")
    def test_invalid_destination_is_not_retried(self, post):
        post.side_effect = urllib.error.HTTPError(
            "", 400, "", {}, io.BytesIO(b"chat not found")
        )

        with self.assertRaises(urllib.error.HTTPError):
            bot["send_text"]("test", "message")

        post.assert_called_once()
