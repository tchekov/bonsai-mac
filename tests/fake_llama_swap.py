"""A stand-in for llama-swap and the model behind it, used by test_real_pi.py.

    python3 fake_llama_swap.py <folder> -config <file> -listen 127.0.0.1:<port>

bonsai starts it like the real one. It serves the models of bonsai's config, asks for the key
in there, and answers a session of `bonsai task` from <folder>/replies.json: the tool calls
for each task, one per request, then a sentence that ends the session:

    {"T0": [["bash", {"command": "…"}], …], "T1": […]}

Every request goes to <folder>/requests.jsonl. After five minutes it ends by itself.
"""
import json
import os
import re
import socketserver
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

folder, options = Path(sys.argv[1]), sys.argv[2:]
config = Path(options[options.index("-config") + 1]).read_text()
host, port = options[options.index("-listen") + 1].rsplit(":", 1)
KEY = json.loads(re.search(r"^apiKeys: (\[.*\])$", config, re.M).group(1))[0]
MODELS = re.findall(r"^  (\S+):$", config.split("\nmodels:\n")[1], re.M)
REPLIES = json.loads((folder / "replies.json").read_text())
loaded = []


def answer(messages: list) -> dict:
    """The model's next message: the task's next tool call, or the end of the session."""
    prompt = next(json.dumps(m["content"], ensure_ascii=False) for m in messages if m["role"] == "user")
    calls = REPLIES[re.search(r"This session's task: (\w+)", prompt).group(1)]
    n = sum(1 for m in messages if m.get("tool_calls"))
    if n >= len(calls):
        return {"role": "assistant", "content": "Finished."}
    name, arguments = calls[n]
    return {"role": "assistant", "content": None, "tool_calls": [
        {"index": 0, "id": f"call{n}", "type": "function",
         "function": {"name": name, "arguments": json.dumps(arguments)}}]}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body: bytes, kind: str = "application/json", status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self) -> None:
        text = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        allowed = self.headers.get("Authorization") == f"Bearer {KEY}"
        with open(folder / "requests.jsonl", "a") as fh:
            fh.write(json.dumps({"path": self.path, "allowed": allowed, "body": json.loads(text or "null")}) + "\n")
        if not allowed:
            self.reply(b'{"error": {"message": "no or wrong key"}}', status=401)
        elif self.path == "/v1/models":
            self.reply(json.dumps({"object": "list", "data": [{"id": m, "object": "model"} for m in MODELS]}).encode())
        elif self.path == "/running":
            self.reply(json.dumps({"running": [{"model": m, "state": "ready"} for m in loaded]}).encode())
        elif self.path == "/v1/chat/completions":
            self.chat(json.loads(text))
        else:
            self.reply(b'{"error": {"message": "not served here"}}', status=404)

    do_GET = do_POST = handle_request

    def chat(self, request: dict) -> None:
        loaded[:] = [request["model"]]
        head = {"id": "x", "created": int(time.time()), "model": request["model"]}
        usage = {"prompt_tokens": 5000, "completion_tokens": 50, "total_tokens": 5050}
        if not request.get("stream"):       # bonsai loads a model with a request for one token
            self.reply(json.dumps({**head, "object": "chat.completion", "usage": usage, "choices": [
                {"index": 0, "message": {"role": "assistant", "content": "."}, "finish_reason": "length"}]}).encode())
            return
        message = answer(request["messages"])
        end = "tool_calls" if message.get("tool_calls") else "stop"
        head["object"] = "chat.completion.chunk"
        chunks = [{**head, "choices": [{"index": 0, "delta": message, "finish_reason": None}]},
                  {**head, "choices": [{"index": 0, "delta": {}, "finish_reason": end}]},
                  {**head, "choices": [], "usage": usage}]
        self.reply("".join(f"data: {c}\n\n" for c in [*map(json.dumps, chunks), "[DONE]"]).encode(), "text/event-stream")


class Server(ThreadingHTTPServer):
    def server_bind(self):      # without the look-up of this machine's name, which can take long on a Mac
        socketserver.TCPServer.server_bind(self)


stop = threading.Timer(300, os._exit, (0,))
stop.daemon = True
stop.start()
Server((host, int(port)), Handler).serve_forever()
