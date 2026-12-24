"""Optional local inference. Start only the requested llama-server with a local GGUF."""

import json
import os
import secrets
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

MODELS = {
    "qwen3.5-4b": "qwen35/Qwen3.5-4B-Q4_K_M.gguf",
    "qwen3-4b": "Qwen3-4B-Q4_K_M.gguf",
}


def infer(binary, folder, name, prompt, redirects, *, grammar=None):
    return infer_many(binary, folder, name, [prompt], redirects, grammar=grammar)[0]


def infer_many(binary, folder, name, prompts, redirects, *, grammar=None):
    """Use one local model process. Each request starts a fresh conversation."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    endpoint = "http://127.0.0.1:" + port
    token = secrets.token_urlsafe(32)
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    opener = build_opener(ProxyHandler({}), redirects)
    env = {
        k: v
        for k, v in os.environ.items()
        if k in ("PATH", "HOME", "SYSTEMROOT", "LD_LIBRARY_PATH", "CUDA_VISIBLE_DEVICES")
    }
    lib = binary.parent
    env["LD_LIBRARY_PATH"] = os.pathsep.join(
        [str(lib), str(lib / "cuda_v13"), env.get("LD_LIBRARY_PATH", "")]
    ).rstrip(os.pathsep)
    cuda = lib / "cuda_v13/libggml-cuda.so"
    if cuda.is_file():
        env["GGML_BACKEND_PATH"] = str(cuda)
    with tempfile.TemporaryDirectory() as workspace:
        keyfile = Path(workspace) / "token"
        keyfile.write_text(token + "\n")
        cmd = [
            str(binary),
            "-m",
            str(folder / MODELS[name]),
            "--host",
            "127.0.0.1",
            "--port",
            port,
            "-ngl",
            "auto",
            "-np",
            "1",
            "-c",
            "8192",
            "--no-webui",
            "--offline",
            "--reasoning",
            "off",
            "--api-key-file",
            str(keyfile),
            "--alias",
            name,
            "--no-warmup",
        ]
        proc = subprocess.Popen(
            cmd, env=env, cwd=workspace, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        try:
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline and proc.poll() is None:
                try:
                    with opener.open(Request(endpoint + "/health", headers=headers), timeout=1) as res:
                        if res.status == 200:
                            break
                except OSError:
                    time.sleep(0.25)
            else:
                raise RuntimeError("Local engine unavailable")

            def complete(prompt):
                req = Request(
                    endpoint + "/v1/chat/completions",
                    headers=headers,
                    data=json.dumps(
                        dict(
                            model=name,
                            messages=[dict(role="user", content=prompt)],
                            temperature=0.0,
                            max_tokens=1550,
                            seed=42,
                            chat_template_kwargs={"enable_thinking": False},
                            **({"grammar": grammar} if grammar else {}),
                        )
                    ).encode(),
                )
                with opener.open(req, timeout=165) as response:
                    out = json.load(response)
                choice = out["choices"][0]
                usage = out["usage"]
                return dict(
                    model=name,
                    version=MODELS[name].split("/")[-1],
                    text=choice["message"]["content"].strip(),
                    finish=choice["finish_reason"],
                    tokens=dict(
                        promptTokenCount=usage["prompt_tokens"],
                        candidatesTokenCount=usage["completion_tokens"],
                        totalTokenCount=usage["total_tokens"],
                    ),
                )

            return [complete(prompt) for prompt in prompts]
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
