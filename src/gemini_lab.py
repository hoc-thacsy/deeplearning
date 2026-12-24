"""Local Gemini workbench for reviewing grading experiments. No browser API key."""

import argparse
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from src.paths import PROJECT_ROOT
from src import local_review
from src import carbon_context

WEB = Path(__file__).parent / "web"
PRO = "gemini-3.1-pro-preview"
CARBON = "gemini-4-carbon"
MODELS = ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.5-flash", PRO, CARBON)
HISTORY = PROJECT_ROOT / "results/portable/diagnosis24/gemini.json"
DEBATE = HISTORY.with_name("debate.json")
BRIEF_DEBATE = PROJECT_ROOT / "results/portable/next25/carbon_with_brief.json"
LIMIT = 24000
SLOTS = BoundedSemaphore(2)


class LabError(Exception):
    """User-safe error text. Never forward an upstream payload."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get_key():
    value = os.environ.get("GEMINI_API", "").strip()
    if not value:
        try:
            data = (PROJECT_ROOT / ".env").read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            data = ""
        match = re.search(
            r"""(?m)^[ \t]*(?:export[ \t]+)?GEMINI_API[ \t]*=[ \t]*["']?([^\s#'"]+)["']?[ \t]*(?:#.*)?$""",
            data,
        )
        value = match[1] if match else ""
    if not re.fullmatch(r"[A-Za-z0-9_.-]{16,256}", value):
        raise LabError("Chưa đọc được GEMINI_API. Kiểm tra tệp .env ở thư mục gốc.")
    return value


def ask(model, prompt, *, include_brief=False):
    if model not in MODELS or not isinstance(prompt, str) or not prompt.strip() or len(prompt) > LIMIT:
        raise LabError("Kiểm tra tên model và độ dài câu hỏi.")
    if include_brief:
        if model != CARBON:
            raise LabError("Chỉ đính kèm đề cho Gemini Carbon.")
        try:
            context = carbon_context.build()
        except (OSError, ValueError, KeyError):
            raise LabError("Thiếu tệp đề hoặc nội dung đã thay đổi. Chưa gửi yêu cầu.") from None
        prompt = context + "\n\nCÂU HỎI CỦA CODEX\n" + prompt
    key = get_key()
    if key in prompt or re.search(r"AIza[0-9A-Za-z_-]{30,}|(?:GEMINI_API|API_KEY)\s*=", prompt, re.I):
        raise LabError("Câu hỏi có vẻ chứa khóa API. Vui lòng bỏ khóa trước khi gửi.")
    config = {"maxOutputTokens": 6144 if model == PRO else 3000}
    if model == CARBON:
        config.update(maxOutputTokens=12288, thinkingConfig={"thinkingLevel": "LOW"})
    if model.startswith("gemini-2.5"):
        config.update(temperature=0.25, thinkingConfig={"thinkingBudget": 0})
    request = Request(
        "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent",
        data=json.dumps(
            {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": config}
        ).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST",
    )
    try:
        with build_opener(NoRedirect).open(request, timeout=300 if model == CARBON else 85) as response:
            data = json.loads(response.read(2_000_000))
    except HTTPError as e:
        if e.code == 429 and b"monthly spending cap" in e.read(8192).lower():
            raise LabError(
                "Gemini HTTP 429. Dự án đã chạm trần chi tiêu tháng. Kiểm tra AI Studio hoặc chọn model cục bộ."
            ) from None
        reason = {
            400: "Kiểm tra khóa, model và cấu hình yêu cầu.",
            401: "Khóa chưa hợp lệ.",
            403: "Khóa chưa được cấp quyền cho model.",
            404: "Model chưa khả dụng với khóa này.",
            429: "Hết hạn mức hoặc gửi quá nhanh. Hãy chờ hoặc thử model khác.",
            503: "Model đang bận. Hãy thử lại sau.",
        }.get(e.code, "Yêu cầu bị từ chối.")
        raise LabError(f"Gemini HTTP {e.code}. {reason}") from None
    except (URLError, OSError, ValueError):
        raise LabError("Không nhận được kết quả Gemini. Kiểm tra kết nối và thử lại.") from None
    candidates = data.get("candidates") or []
    if not candidates:
        raise LabError("Model không trả về phương án nào.")
    candidate = candidates[0]
    answer = "\n".join(
        p["text"]
        for p in candidate.get("content", {}).get("parts", [])
        if p.get("text") and not p.get("thought")
    )
    usage = data.get("usageMetadata", {})
    if not answer.strip():
        message = "Model không trả về văn bản."
        if candidate.get("finishReason") == "MAX_TOKENS":
            message += " Đã hết ngân sách token."
        count = usage.get("totalTokenCount")
        if isinstance(count, int):
            message += f" API ghi nhận {count} token."
        raise LabError(message)
    return dict(
        model=model,
        version=data.get("modelVersion", model),
        text=answer.replace(key, "[đã ẩn]"),
        finish=candidate.get("finishReason"),
        tokens={
            name: usage.get(name, 0)
            for name in (
                "promptTokenCount",
                "candidatesTokenCount",
                "thoughtsTokenCount",
                "totalTokenCount",
            )
        },
    )


def available(binary, folder):
    local = [
        n for n, f in local_review.MODELS.items() if binary and binary.is_file() and (folder / f).is_file()
    ]
    try:
        get_key()
        ready = True
    except LabError:
        ready = False
    return dict(
        models=list(MODELS),
        carbon=CARBON,
        brief_debate=BRIEF_DEBATE.is_file(),
        local=local,
        configured=ready,
        archive=HISTORY.is_file(),
        debate=DEBATE.is_file(),
        limit=LIMIT,
        prompts={str(i): (WEB / f"task{i}.txt").read_text(encoding="utf8") for i in (1, 2, 3)},
    )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, data):
        html = isinstance(data, bytes)
        if not html:
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if html else "application/json") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; connect-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
        )
        self.end_headers()
        self.wfile.write(data)

    def trusted(self, post=False):
        host = f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host") == host and (
            not post
            or (
                self.headers.get("Origin") == "http://" + host
                and self.headers.get("X-Review") == "1"
                and self.headers.get_content_type() == "application/json"
            )
        )

    def do_GET(self):
        if not self.trusted():
            return self.reply(403, {"error": "Host không hợp lệ."})
        if self.path == "/":
            return self.reply(200, (WEB / "gemini.html").read_bytes())
        if self.path == "/history" and HISTORY.is_file():
            return self.reply(200, json.loads(HISTORY.read_bytes()))
        if self.path == "/debate" and DEBATE.is_file():
            return self.reply(200, json.loads(DEBATE.read_bytes()))
        if self.path == "/carbon-debate" and BRIEF_DEBATE.is_file():
            return self.reply(200, json.loads(BRIEF_DEBATE.read_bytes()))
        if self.path == "/state":
            return self.reply(200, available(self.server.binary, self.server.folder))
        self.reply(404, {})

    def do_POST(self):
        if self.path != "/ask" or not self.trusted(True):
            return self.reply(403, {"error": "Yêu cầu phải gửi từ trang cục bộ."})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 1 <= n <= LIMIT * 4 + 250 or self.headers.get("Transfer-Encoding"):
                raise ValueError
            obj = json.loads(self.rfile.read(n))
            if not isinstance(obj, dict) or not isinstance(obj.get("model"), str):
                raise ValueError
            model, prompt = obj["model"], obj.get("prompt")
            attach = obj.get("include_brief", False)
            if not isinstance(attach, bool) or (attach and model != CARBON):
                return self.reply(400, {"error": "Chỉ đính kèm đề cho Gemini Carbon."})
            if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > LIMIT:
                raise ValueError
        except (ValueError, RecursionError):
            return self.reply(400, {"error": "Câu hỏi trống, quá dài hoặc sai định dạng."})
        if not SLOTS.acquire(blocking=False):
            return self.reply(429, {"error": "Hai model đang chạy. Hãy chờ kết quả trước khi gửi tiếp."})
        try:
            if model in local_review.MODELS:
                if model not in available(self.server.binary, self.server.folder)["local"]:
                    raise LabError("Chưa cấu hình model cục bộ.")
                if len(prompt) > 11000:
                    raise LabError("Rút gọn prompt cục bộ xuống tối đa 11.000 ký tự.")
                result = local_review.infer(
                    self.server.binary, self.server.folder, model, prompt, NoRedirect
                )
            else:
                result = ask(model, prompt, include_brief=attach)
        except LabError as e:
            return self.reply(422, {"error": str(e)})
        except (OSError, ValueError, KeyError, IndexError, RuntimeError, TypeError):
            return self.reply(
                502, {"error": "Không nhận được kết quả. Kiểm tra model hoặc rút ngắn prompt."}
            )
        finally:
            SLOTS.release()
        self.reply(200, result)


def server(port=8765, binary=None, folder=None):
    app = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    app.binary = binary.resolve() if binary else None
    app.folder = (folder or Path.home() / "models").resolve()
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--llama-server", type=Path, default=os.environ.get("LLAMA_SERVER"))
    parser.add_argument("--models-dir", type=Path)
    args = parser.parse_args()
    with server(args.port, args.llama_server, args.models_dir) as app:
        print(f"http://127.0.0.1:{app.server_port}/", flush=True)
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
