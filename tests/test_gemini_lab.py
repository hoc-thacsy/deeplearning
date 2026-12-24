"""Gemini protocol and loopback access checks. No network outside this process."""

import io
import json
import os
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from http.client import HTTPConnection

from src import gemini_lab as lab


class GeminiLabTest(unittest.TestCase):
    def test_no_secret_in_request_body_or_answer(self):
        dummy = "not-real-credential-1234"
        mock = dict(
            candidates=[
                {
                    "content": {"parts": [{"text": "hidden", "thought": True}, {"text": "OK"}]},
                    "finishReason": "STOP",
                }
            ],
            usageMetadata={"totalTokenCount": 9},
            modelVersion="resolved",
        )
        with patch.dict(os.environ, {"GEMINI_API": dummy}), patch.object(lab, "build_opener") as op:
            op.return_value.open.return_value = io.BytesIO(json.dumps(mock).encode())
            result = lab.ask(lab.MODELS[0], "abc")
            req = op.return_value.open.call_args.args[0]
            self.assertNotIn(dummy, req.full_url + req.data.decode())
            self.assertIn(dummy, req.headers.values())
            self.assertEqual(
                (result["text"], result["version"], result["tokens"]["totalTokenCount"]),
                ("OK", "resolved", 9),
            )
            for name, text in [(lab.MODELS[0], dummy), ("https://example.com", "ask"), (lab.MODELS[0], "")]:
                with self.assertRaises(lab.LabError):
                    lab.ask(name, text)
            self.assertEqual(op.return_value.open.call_count, 1)

    def test_monthly_cap_is_not_a_transient_error(self):
        with patch.dict(os.environ, {"GEMINI_API": "test-credential-12345"}), patch.object(
            lab, "build_opener"
        ) as op:
            op.return_value.open.side_effect = HTTPError(
                "https://example.test", 429, "", {}, io.BytesIO(b"exceeded its monthly spending cap")
            )
            with self.assertRaisesRegex(lab.LabError, "trần chi tiêu tháng"):
                lab.ask(lab.MODELS[0], "Question")

    def test_require_same_origin_and_block_file_reads(self):
        host = "127.0.0.1"
        with lab.server(0) as srv, patch.object(lab, "ask", return_value={"text": "offline"}) as call:
            t = Thread(target=srv.serve_forever, kwargs=dict(poll_interval=0.05), daemon=True)
            t.start()

            def request(verb, path, extra=None):
                conn = HTTPConnection(host, srv.server_port, timeout=5)
                conn.request(
                    verb,
                    path,
                    body=json.dumps(dict(model=lab.MODELS[0], prompt="test")),
                    headers=extra or {},
                )
                res = conn.getresponse()
                ret = res.status, res.read()
                conn.close()
                return ret

            try:
                base = {"Content-Type": "application/json", "X-Review": "1"}
                for path in ("/.env", "/../.env", "/src/gemini_lab.py", "/ask"):
                    self.assertEqual(request("GET", path)[0], 404)
                self.assertEqual(request("GET", "/state", {"Host": "other.test"})[0], 403)
                self.assertEqual(request("POST", "/ask", base)[0], 403)
                self.assertEqual(request("POST", "/ask", dict(base, Origin="http://other.test"))[0], 403)
                call.assert_not_called()
                base["Origin"] = f"http://{host}:{srv.server_port}"
                self.assertEqual(request("POST", "/ask", base)[0], 200)
                call.assert_called_once()
            finally:
                srv.shutdown()
                t.join(timeout=2)
