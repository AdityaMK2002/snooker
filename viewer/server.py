"""Local web server: serves the page and plays shots for it."""
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock

from search.find import find_shots
from sim import shot, table

PAGE_DIR = Path(__file__).parent
PAGE_TYPES = (".html", ".js", ".css", ".woff2")
MAX_BODY = 10_000
SHOT_FIELDS = ("white", "red", "aim", "power", "side", "top", "elevation")
# The physics library is compiled on first use and is not built for threads.
_physics = Lock()


def run_shot(request):
    with _physics:
        return shot.play(**{name: request[name] for name in SHOT_FIELDS})


def run_find(request):
    with _physics:
        white, red = request["white"], request["red"]
        shot.build(white, red, 0, 0.5)  # rejects impossible positions
        return find_shots(white, red)


def warm_up():
    """Compile the physics now so the first shot is not slow."""
    run_shot({"white": [0.9, 0.8], "red": [0.9, 2.2], "aim": 90, "power": 0.4,
              "side": 0, "top": 0, "elevation": 0})


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PAGE_DIR), **kwargs)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/table":
            self._send(200, table.layout())
        elif path == "/" or path.endswith(PAGE_TYPES):
            super().do_GET()
        else:
            self.send_error(404)

    def do_POST(self):
        run = {"/shot": run_shot, "/find": run_find}.get(self.path)
        if run is None:
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= MAX_BODY:
                raise ValueError("bad request size")
            self._send(200, run(json.loads(self.rfile.read(size))))
        except (ValueError, KeyError, TypeError, IndexError) as error:
            self._send(400, {"error": str(error)})

    def _send(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def create_server(port):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
