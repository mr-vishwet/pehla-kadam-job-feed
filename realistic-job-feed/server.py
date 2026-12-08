#!/usr/bin/env python3
"""Pehla Kadam feed server (Beep hiring task, backend track).

Stdlib only. Serves the static frontend AND the jobs API from this folder:

  python3 server.py            # http://127.0.0.1:8000

  GET /jobs                    -> 164 fresher roles, newest first
  GET /jobs?city=Pune          -> 26 roles, all Pune
  GET /jobs?q=analyst          -> 13 roles, all Data Analyst
  GET /jobs?city=Pune&q=analyst -> combined filter

Query params: city is normalised (Bangalore = Bengaluru), q is a
case-insensitive substring on the title. Response is JSON, sorted newest
first by posted_on. Everything else is served as static files, so the
frontend works from the same origin; opened as a plain file with no
server, the frontend falls back to loading data/jobs.json directly.

  GET /live                       -> the live Arbeitnow response, relayed

The frontend tries the direct browser fetch to Arbeitnow first; /live is
only the fallback when that fails at the network level (a restricted
network). It returns the live response unchanged, including a 429.

  GET /live-status                -> {"adzuna": true/false} (no keys exposed)
  GET /live-in                    -> live India jobs from Adzuna, relayed

/live-in needs ADZUNA_APP_ID and ADZUNA_APP_KEY in the server environment
(free signup at https://developer.adzuna.com/signup, no card). Without
them it answers 503 with an honest JSON error and never invents jobs.
Keys are read from the environment only; they are never logged, never put
in the HTML, and never written to any file.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "8000"))
LIVE_URL = "https://www.arbeitnow.com/api/job-board-api"
ADZUNA_URL = "https://api.adzuna.com/v1/api/jobs/in/search/1"


def adzuna_configured():
    return bool(os.environ.get("ADZUNA_APP_ID") and os.environ.get("ADZUNA_APP_KEY"))


def proxy_json(url):
    """Fetch a JSON API and return (status, body_bytes). HTTP errors from
    the upstream are passed through unchanged (a 429 stays a 429)."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "Pehla-Kadam-feed/1.0",
                      "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except Exception as exc:  # noqa: BLE001 - surface as 502, keep serving
        raise RuntimeError(f"upstream error: {exc}") from exc


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=HERE, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/live-status":
            # Only whether Adzuna keys are configured. The keys themselves
            # are never sent to the browser.
            body = json.dumps({"adzuna": adzuna_configured()}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/live-in":
            # Live India jobs from Adzuna (jobs/in/en). Keys come from the
            # environment only. Without them, 503 with an honest error;
            # the frontend shows the setup card and falls back to Europe.
            if not adzuna_configured():
                body = json.dumps({
                    "error": "adzuna_not_configured",
                    "detail": "Set ADZUNA_APP_ID and ADZUNA_APP_KEY in the "
                              "server environment (free signup at "
                              "https://developer.adzuna.com/signup), "
                              "then restart server.py.",
                }).encode("utf-8")
                self.send_response(503)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            params = {
                "app_id": os.environ["ADZUNA_APP_ID"],
                "app_key": os.environ["ADZUNA_APP_KEY"],
                "results_per_page": "50",
                "content-type": "application/json",
            }
            url = ADZUNA_URL + "?" + urllib.parse.urlencode(params)
            try:
                status, body = proxy_json(url)
            except RuntimeError as exc:
                self.send_error(502, str(exc))
                return
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/live":
            # Same-origin relay for the Arbeitnow board. The frontend tries
            # the direct browser fetch first; this is only used when that
            # fails at the network level (restricted network). It returns
            # the live Arbeitnow response unchanged, including its status
            # (a 429 from Arbeitnow comes back as 429). Never local data.
            try:
                status, body = proxy_json(LIVE_URL)
            except RuntimeError as exc:
                self.send_error(502, str(exc))
                return
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/jobs":
            params = parse_qs(parsed.query)
            city = params.get("city", [None])[0]
            q = params.get("q", [None])[0]
            try:
                jobs = search(load(os.path.join(HERE, "data", "jobs.json")),
                              city=city, role_contains=q, fresher_only=True)
            except Exception as exc:  # noqa: BLE001 - surface as 500, keep serving
                self.send_error(500, f"feed error: {exc}")
                return
            body = json.dumps(jobs).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()

    def log_message(self, fmt, *args):  # keep stdout quiet
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Pehla Kadam feed on http://127.0.0.1:{PORT}/  (GET /jobs for the API)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
