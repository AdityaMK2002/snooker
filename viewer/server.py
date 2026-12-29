"""Local web server: serves the page and plays shots for it."""
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from math import hypot, isfinite
from pathlib import Path

from sim import motion, table
from sim.ball import Ball
from sim.shot import play

PAGE_DIR = Path(__file__).parent
MAX_BODY = 10_000


def table_layout():
    return {
        "length": table.LENGTH,
        "width": table.WIDTH,
        "radius": table.BALL_RADIUS,
        "rails": table.RAILS,
        "jaws": table.JAWS,
        "jawRadius": table.JAW_RADIUS,
        "pockets": table.POCKETS,
        "maxTipOffset": motion.MAX_TIP_OFFSET,
    }


def _number(value, low, high):
    value = float(value)
    if not (isfinite(value) and low <= value <= high):
        raise ValueError(f"{value} is outside {low} to {high}")
    return value


def _ball(position):
    r = table.BALL_RADIUS
    return Ball(_number(position[0], r, table.LENGTH - r),
                _number(position[1], r, table.WIDTH - r))


def run_shot(request):
    """Turn a page request into the frames of one shot."""
    white, red = _ball(request["white"]), _ball(request["red"])
    if hypot(white.x - red.x, white.y - red.y) < 2 * table.BALL_RADIUS:
        raise ValueError("the balls overlap")
    limit = motion.MAX_TIP_OFFSET
    side = _number(request["side"], -limit, limit)
    top = _number(request["top"], -limit, limit)
    if hypot(side, top) > limit + 1e-9:
        raise ValueError("the cue would miss-cue that far from the centre")
    motion.strike(white, _number(request["aim"], -360, 360),
                  _number(request["power"], 0.01, 1), side, top)
    shot = play([white, red])
    return {"frames": shot.frames, "duration": shot.duration}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PAGE_DIR), **kwargs)

    def do_GET(self):
        if self.path == "/table":
            self._send(200, table_layout())
        elif self.path in ("/", "/index.html", "/table.js"):
            super().do_GET()
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/shot":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= MAX_BODY:
                raise ValueError("bad request size")
            self._send(200, run_shot(json.loads(self.rfile.read(size))))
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
