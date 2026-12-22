#!/usr/bin/env python3
"""Hidden checks for airtime; run in the working copy.

    run.py PART        the milestone: shows, slots, pages, clashes, specials, import, history
                       or drafts. `combined` tries what the parts do together; it doesn't count.
    run.py working     does the server start and answer GET /api/shows?

Each scenario in cases/<part>.json gets a new copy of the files, a new server process and an
empty data directory, and talks to it over HTTP. make_cases.py made the scenarios.
Python 3.9, standard library only. The planner needs Node 22.13 or newer.
"""
from __future__ import annotations

import http.client
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urljoin, urlsplit

HERE = Path(__file__).resolve().parent
PARTS = ("shows", "slots", "pages", "clashes", "specials", "import", "history", "drafts")
START_SECS = 10
REQUEST_SECS = 5
PART_SECS = 90          # problem.json stops the check after 120
MAX_TIMEOUTS = 2        # a server that hangs doesn't get 5 seconds for every request
ZONE = "Europe/Berlin"  # the same on every machine; it has days of 23 and 25 hours, the plan has not
NOT_COPIED = (".git", ".bonsai", "node_modules")


def load_cases(part: str) -> list[dict]:
    return json.loads((HERE / "cases" / f"{part}.json").read_text(encoding="utf-8"))


def ports() -> list[int]:
    """The local ports the sandbox opens for this problem. Named only in problem.json (and the prompt)."""
    return json.loads((HERE.parent / "problem.json").read_text())["local_ports"]


# ---- the server ----

class Guard:
    """A process that outlives this one just long enough to stop its servers.

    When a check is stopped, only its first process is killed. The guard reads the servers'
    process groups from a pipe, which closes with the last process that can write to it."""

    CODE = ("import os, signal, sys\n"
            "groups = set()\n"
            "for line in sys.stdin:\n"
            "    (groups.add if line[0] == '+' else groups.discard)(int(line[1:]))\n"
            "for group in groups:\n"
            "    try: os.killpg(group, signal.SIGKILL)\n"
            "    except OSError: pass\n")

    def __init__(self):
        self.process = subprocess.Popen([sys.executable, "-I", "-S", "-c", self.CODE], stdin=subprocess.PIPE,
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.pipe = self.process.stdin.fileno()

    def register(self) -> None:
        """In the new process, before it becomes the server: there is no moment without a guard."""
        os.write(self.pipe, b"+%d\n" % os.getpid())

    def forget(self, pid: int) -> None:
        os.write(self.pipe, b"-%d\n" % pid)

    def close(self) -> None:
        self.process.stdin.close()
        self.process.wait()


class Stopped(Exception):
    """The server can't be tried any further; the text says why."""


class Hangs(Stopped):
    """It doesn't answer. Waiting for it in the other scenarios too would take minutes."""


class Server:
    """`node server.js` in a copy of the working copy, on one of the open ports."""

    turn = 0

    def __init__(self, repo: Path, tmp: Path, guard: Guard):
        self.tmp, self.guard = tmp, guard
        self.repo, self.data = tmp / "repo", tmp / "data"
        shutil.copytree(repo, self.repo, symlinks=True, ignore=lambda folder, names: (
            [n for n in names if n in NOT_COPIED] if Path(folder) == repo else []))
        self.process, self.port, self.timeouts = None, 0, 0

    def free_port(self) -> int:
        """The next open port nobody listens on (a server the agent left running, say)."""
        for _ in ports():
            port = ports()[Server.turn % len(ports())]
            Server.turn += 1
            if not any(self.listening(host, port) for host in ("127.0.0.1", "::1")):
                return port
        sys.exit(f"every port from {ports()[0]} to {ports()[-1]} is taken: stop what listens there, then check again")

    @staticmethod
    def listening(host: str, port: int) -> bool:
        try:
            socket.create_connection((host, port), timeout=1).close()
        except OSError:         # nobody there, or no IPv6 at all
            return False
        return True

    def start(self) -> None:
        self.port = self.free_port()
        env = {k: v for k, v in os.environ.items() if not k.startswith("NODE_")}
        env.update(PORT=str(self.port), DATA=str(self.data), TZ=ZONE)
        with open(self.tmp / "stderr", "wb") as err:
            self.process = subprocess.Popen(["node", "server.js"], cwd=self.repo, env=env, stdin=subprocess.DEVNULL,
                                            stdout=subprocess.DEVNULL, stderr=err, start_new_session=True,
                                            preexec_fn=self.guard.register)
        end = time.monotonic() + START_SECS
        while time.monotonic() < end:
            if self.process.poll() is not None:
                raise Stopped(f"the server ended when it started: {self.last_error()}")
            if self.listening("127.0.0.1", self.port):
                try:
                    self.request("GET", "/api/shows", limit=max(0.1, end - time.monotonic()))
                    self.timeouts = 0
                    return
                except OSError:
                    pass
            time.sleep(0.02)
        raise Hangs(f"the server isn't ready after {START_SECS} seconds")

    def last_error(self) -> str:
        text = (self.tmp / "stderr").read_text("utf-8", "replace")
        lines = [line.strip() for line in text.splitlines() if "Error" in line]
        return self.clean((lines or ["no error message"])[0])[:200]

    def clean(self, text: str) -> str:
        """Without what differs between two check runs."""
        return text.replace(str(self.tmp), "").replace(str(self.port), "PORT")

    def kill(self) -> None:
        if self.process:
            try:
                os.killpg(self.process.pid, signal.SIGKILL)
            except OSError:         # it ended by itself
                pass
            self.process.wait()
            self.guard.forget(self.process.pid)
            self.process = None

    def request(self, method: str, target: str, body: bytes = b"", kind: str = "",
                limit: float = REQUEST_SECS) -> tuple[int, dict, str]:
        """(status, headers with small names, text)"""
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=limit)
        headers = {"Connection": "close", **({"Content-Type": kind} if kind else {})}
        try:
            connection.request(method, target, body or None, headers)
            answer = connection.getresponse()
            text = answer.read().decode("utf-8", "replace")
            return answer.status, {name.lower(): value for name, value in answer.getheaders()}, text
        except socket.timeout:
            self.timeouts += 1
            if self.timeouts >= MAX_TIMEOUTS:
                raise Hangs(f"no answer to {method} {target} within {limit:.0f} seconds, not for the first time") from None
            raise
        finally:
            connection.close()


# ---- pages ----

VOID = {"input", "br", "hr", "img", "meta", "link", "wbr", "col", "area", "base", "embed", "source", "track"}


class Page(HTMLParser):
    """The table rows, links, forms and alerts of a page, as a browser without scripts shows them."""

    def __init__(self, text: str):
        super().__init__(convert_charrefs=True)
        self.rows: list[dict] = []          # {"attrs": …, "text": …}
        self.links: list[dict] = []
        self.forms: list[dict] = []         # {"attrs": …, "fields": {name: value}}
        self.alerts: list[str] = []
        self.row = self.form = self.area = self.alert = None
        self.hidden = ""
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = {name: value or "" for name, value in attrs}
        if self.hidden:
            return
        if tag in ("script", "style", "template", "title"):
            self.hidden = tag
        if attrs.get("role") == "alert" and self.alert is None:
            self.alert = [tag, 0]
            self.alerts.append("")
        if self.alert and tag == self.alert[0] and tag not in VOID:
            self.alert[1] += 1
        if tag == "tr":
            self.row = {"attrs": attrs, "text": ""}
            self.rows.append(self.row)
        elif tag in ("a", "link"):
            self.links.append(attrs)
        elif tag == "form":
            self.form = {"attrs": attrs, "fields": {}}
            self.forms.append(self.form)
        elif tag in ("input", "textarea") and self.form and attrs.get("name"):
            if attrs.get("type", "text").lower() not in ("submit", "button", "reset", "image", "checkbox", "radio", "file"):
                self.form["fields"][attrs["name"]] = attrs.get("value", "")
            self.area = attrs["name"] if tag == "textarea" else None

    def handle_startendtag(self, tag, attrs):       # HTML ignores the slash of <p />
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if self.hidden:
            self.hidden = "" if tag == self.hidden else self.hidden
            return
        if tag in ("tr", "table"):
            self.row = None
        elif tag == "form":
            self.form = None
        elif tag == "textarea":
            self.area = None
        if self.alert and tag == self.alert[0]:
            self.alert[1] -= 1
            if self.alert[1] == 0:
                self.alert = None

    def handle_data(self, data):
        if self.hidden:
            return
        if self.area and self.form:
            self.form["fields"][self.area] += data
        if self.row:
            self.row["text"] += data
        if self.alert:
            self.alerts[-1] += data


def show_form(page: Page) -> dict | None:
    return next((f for f in page.forms if {"key", "title", "host"} <= set(f["fields"])), None)


def encoded(form: dict, values: dict) -> tuple[bytes, str]:
    """What a browser sends for the form with these values typed in: (body, content type)."""
    fields = {**form["fields"], **values}
    if form["attrs"].get("enctype", "").lower() != "multipart/form-data":
        return urlencode(fields).encode(), "application/x-www-form-urlencoded"
    line = f"----airtime{uuid.UUID(int=0).hex}"
    parts = [f'--{line}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n' for name, value in fields.items()]
    return "".join([*parts, f"--{line}--\r\n"]).encode(), f"multipart/form-data; boundary={line}"


# ---- the steps of a scenario ----

def differs(want, got, where: str = "the answer") -> str:
    """How an answer differs from the expected one, or "". Objects may have additional fields."""
    if isinstance(want, dict):
        if not isinstance(got, dict):
            return f"{where} is {short(got)}, not an object"
        for name, value in want.items():
            if name not in got:
                return f"{where} has no {name}"
            problem = differs(value, got[name], name if where == "the answer" else f"{where}.{name}")
            if problem:
                return problem
        return ""
    if isinstance(want, list):
        if not isinstance(got, list):
            return f"{where} is {short(got)}, not an array"
        for n, (a, b) in enumerate(zip(want, got)):
            problem = differs(a, b, f"{where}[{n}]" if where != "the answer" else f"entry {n}")
            if problem:
                return problem
        return "" if len(want) == len(got) else f"{where} has {len(got)} entries, expected {len(want)}"
    same = want == got and isinstance(want, bool) == isinstance(got, bool)
    return "" if same else f"{where} is {short(got)}, expected {short(want)}"


def short(value) -> str:
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 100 else text[:99] + "…"


def is_text(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def try_request(server: Server, step: dict) -> str:
    """An API request: "request" with "json" or "text"; "status" (null: any), and as far as given
    "answer" ("any_order": a list in whatever order), "errors" and "rev"."""
    method, target = step["request"].split(" ", 1)
    body, kind = b"", ""
    if "json" in step:
        body, kind = json.dumps(step["json"], ensure_ascii=False).encode(), "application/json"
    elif "text" in step:
        body, kind = step["text"].encode(), "text/plain; charset=utf-8" if target.endswith("/import") else "application/json"
    status, headers, text = server.request(method, target, body, kind)
    if step["status"] is None:
        return ""
    if status != step["status"]:
        return f"status {status}, expected {step['status']}"
    answer = None
    if status != 204:
        try:
            answer = json.loads(text)
        except ValueError:
            return "the answer isn't JSON"
    if status >= 400 and not (isinstance(answer, dict) and is_text(answer.get("error"))):
        return "the answer has no text `error`"
    if "answer" in step:
        want = step["answer"]
        if step.get("any_order") and isinstance(answer, list):
            want, answer = (sorted(items, key=lambda item: str(item.get("key")) if isinstance(item, dict) else "")
                            for items in (want, answer))
        problem = differs(want, answer)
        if problem:
            return problem
    if "errors" in step:                    # an import: the numbers of the bad lines
        errors = answer.get("errors")
        lines = [e.get("line") if isinstance(e, dict) else None for e in errors] if isinstance(errors, list) else errors
        if lines != step["errors"]:
            return f"bad lines {short(lines)}, expected {short(step['errors'])}"
        if not all(is_text(e.get("error")) for e in errors):
            return "a bad line has no text `error`"
    if "rev" in step and headers.get("x-rev", "").strip() != str(step["rev"]):
        return f"X-Rev is {headers.get('x-rev')}, expected {step['rev']}"
    return ""


def try_day_page(server: Server, step: dict) -> str:
    """ "day_page": the path; "rows": [[start, [texts], on air now], …]; "prev" and "next": dates."""
    status, _, text = server.request("GET", step["day_page"])
    if status != 200:
        return f"status {status}, expected 200"
    page = Page(text)
    rows = [row for row in page.rows if "data-start" in row["attrs"]]
    starts = [row["attrs"]["data-start"] for row in rows]
    if starts != [row[0] for row in step["rows"]]:
        return f"rows start at {short(starts)}, expected {short([row[0] for row in step['rows']])}"
    for row, (start, texts, _) in zip(rows, step["rows"]):
        for part in texts:
            if part not in row["text"]:
                return f"the row of {start} doesn't show {short(part)}"
    now = [row["attrs"].get("data-start") for row in page.rows if row["attrs"].get("aria-current") == "true"]
    if now != [row[0] for row in step["rows"] if row[2]]:
        return f"marked as on air: {short(now)}, expected {short([row[0] for row in step['rows'] if row[2]])}"
    for rel in ("prev", "next"):
        hrefs = [a.get("href", "") for a in page.links if rel in a.get("rel", "").lower().split()]
        paths = {urlsplit(urljoin("http://station" + step["day_page"], href)).path for href in hrefs}
        if paths != {f"/day/{step[rel]}"}:
            return f"the {rel} link leads to {short(sorted(paths))}, expected /day/{step[rel]}"
    return ""


def show_rows(page: Page, shows: dict) -> str:
    rows = {row["attrs"]["data-key"]: row["text"] for row in page.rows if "data-key" in row["attrs"]}
    if sorted(rows) != sorted(shows):
        return f"/shows lists {short(sorted(rows))}, expected {short(sorted(shows))}"
    for key, texts in shows.items():
        for part in texts:
            if part not in rows[key]:
                return f"the row of {key} doesn't show {short(part)}"
    return ""


def try_shows_page(server: Server, step: dict) -> str:
    """ "shows_page": {key: [texts]}; with "submit", what is typed into the form first, and
    "status": 303, or 400 with the values still in the form."""
    status, _, text = server.request("GET", "/shows")
    if status != 200:
        return f"status {status}, expected 200"
    page = Page(text)
    if "submit" in step:
        form = show_form(page)
        if not form:
            return "/shows has no form with the inputs key, title and host"
        if form["attrs"].get("method", "").lower() != "post":
            return "the form isn't sent with POST"
        body, kind = encoded(form, step["submit"])
        target = urlsplit(urljoin("http://station/shows", form["attrs"].get("action", "")))
        status, headers, text = server.request("POST", target.path + (f"?{target.query}" if target.query else ""), body, kind)
        if status != step["status"]:
            return f"status {status} after submitting, expected {step['status']}"
        if status == 303:
            to = urlsplit(urljoin("http://station/shows", headers.get("location", "")))
            if to.path != "/shows" or "location" not in headers:
                return f"the answer leads to {short(headers.get('location'))}, not /shows"
            status, _, text = server.request("GET", "/shows")
            page = Page(text)
        else:
            page = Page(text)
            form = show_form(page)
            if not form:
                return "the page after invalid input has no form with the inputs key, title and host"
            for name, value in step["submit"].items():
                if form["fields"][name] != value:
                    return f"the form holds {short(form['fields'][name])} as {name}, expected {short(value)}"
            if not any(alert.strip() for alert in page.alerts):
                return 'the page has no element with role="alert" that says something'
    return show_rows(page, step["shows_page"])


def label(step: dict) -> str:
    return step.get("request") or step.get("day_page") or "/shows"


def attempt(server: Server, step: dict) -> str:
    """What goes wrong in this step, or ""."""
    try:
        if "restart" in step:
            server.kill()
            server.start()
            return ""
        kind = try_request if "request" in step else try_day_page if "day_page" in step else try_shows_page
        return server.clean(kind(server, step))
    except socket.timeout:
        return f"no answer within {REQUEST_SECS} seconds"
    except (OSError, http.client.HTTPException):
        return "the server broke off the connection"


def run_scenario(scenario: dict, repo: Path, tmp: Path, guard: Guard, end: float) -> tuple[list[tuple[str, str]], bool]:
    """(name, problem or "") of each check, and whether the server hangs. Steps without a "check" only prepare; if one fails,
    that is a failure too, reported once."""
    results: list[tuple[str, str]] = []
    server = Server(repo, tmp, guard)
    broken = stopped = ""
    hangs = False
    try:
        try:
            server.start()
        except Stopped as exc:
            stopped, hangs = str(exc), isinstance(exc, Hangs)
        for step in scenario["steps"]:
            if not stopped and time.monotonic() > end:
                stopped = f"not tried: {PART_SECS} seconds are over"
            problem = stopped
            if not stopped:
                try:
                    problem = attempt(server, step)
                except Stopped as exc:
                    problem = stopped = str(exc)
                    hangs = isinstance(exc, Hangs)
            if "check" in step:
                results.append((step["check"], problem))
            elif problem and not broken:
                broken = f"{'restart' if 'restart' in step else label(step)}: {problem}"
    finally:
        server.kill()
    if broken and not (stopped and all(problem for _, problem in results)):
        results.append(("preparing", broken))
    return [(f"{scenario['name']}: {name}", problem) for name, problem in results], hangs


def run_part(part: str, repo: Path, tmp: Path, guard: Guard) -> int:
    scenarios = load_cases(part)
    count = sum("check" in step for s in scenarios for step in s["steps"])
    if not (repo / "server.js").is_file():
        print(f"there is no server.js\n0 passed, {count} failed")
        return 1
    end = time.monotonic() + PART_SECS
    results: list[tuple[str, str]] = []
    hangs = False
    for n, scenario in enumerate(scenarios):
        if hangs:
            results += [(f"{scenario['name']}: {step['check']}", "not tried, because the server hangs")
                        for step in scenario["steps"] if "check" in step]
            continue
        folder = tmp / f"s{n}"
        folder.mkdir()
        more, hangs = run_scenario(scenario, repo, folder, guard, end)
        results += more
    for name, problem in results:
        print(f"{'FAIL' if problem else 'ok'}  {name}" + (f": {problem}" if problem else ""))
    failed = sum(1 for _, problem in results if problem)
    print(f"{len(results) - failed} passed, {failed} failed")
    return 1 if failed else 0


def working(repo: Path, tmp: Path, guard: Guard) -> int:
    if not (repo / "server.js").is_file():
        print("there is no server.js")
        return 1
    server = Server(repo, tmp, guard)
    try:
        server.start()
        problem = attempt(server, {"request": "GET /api/shows", "status": 200, "answer": []})
    except Stopped as exc:
        problem = str(exc)
    finally:
        server.kill()
    print(f"GET /api/shows: {problem}" if problem else "the server answers GET /api/shows")
    return 1 if problem else 0


def main(argv: list) -> int:
    if len(argv) != 1 or argv[0] not in (*PARTS, "combined", "working"):
        sys.exit(__doc__)
    version = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
    if tuple(int(n) for n in version.lstrip("v").split(".")[:2]) < (22, 13):
        sys.exit(f"these checks need Node 22.13 or newer, not {version}")
    guard = Guard()
    try:
        with tempfile.TemporaryDirectory(prefix="airtime-") as name:
            tmp = Path(name).resolve()
            return (working if argv[0] == "working" else lambda *a: run_part(argv[0], *a))(Path.cwd(), tmp, guard)
    finally:
        guard.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
