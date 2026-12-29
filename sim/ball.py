from dataclasses import dataclass


@dataclass
class Ball:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    # Spin in radians per second around each axis; z points up.
    wx: float = 0.0
    wy: float = 0.0
    wz: float = 0.0
    potted: bool = False
