"use strict";

const SCALE = 300;      // canvas pixels per metre
const MARGIN = 0.12;    // wooden frame, in metres
const START = { white: [0.737, 0.75], red: [2.2, 0.95] };
const COLOURS = ["#f5f1e6", "#c8202a"];

const $ = (id) => document.getElementById(id);
const canvas = $("table");
const ctx = canvas.getContext("2d");
const tip = $("tip");

let table;
let balls;              // [{x, y, potted}]
let before;             // positions before the last shot
let paths = [[], []];
let spin = { side: 0, top: 0 };
let dragged = null;
let playing = false;
let run = 0;            // bumped to cancel an animation

const px = (x) => (x + MARGIN) * SCALE;
const py = (y) => (table.width - y + MARGIN) * SCALE;

function place(positions) {
  balls = positions.map(([x, y]) => ({ x, y, potted: false }));
}

function circle(context, x, y, radius, colour) {
  context.beginPath();
  context.arc(x, y, radius, 0, 2 * Math.PI);
  context.fillStyle = colour;
  context.fill();
}

function line(x1, y1, x2, y2, colour, width) {
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.strokeStyle = colour;
  ctx.lineWidth = width;
  ctx.stroke();
}

function draw() {
  ctx.fillStyle = "#4a2c17";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#12713f";
  ctx.fillRect(px(0), py(table.width), table.length * SCALE, table.width * SCALE);

  for (const [x, y, radius] of table.pockets) circle(ctx, px(x), py(y), radius * SCALE, "#050505");
  for (const [axis, at, , start, end] of table.rails) {
    if (axis === 1) line(px(start), py(at), px(end), py(at), "#0a4a29", 6);
    else line(px(at), py(start), px(at), py(end), "#0a4a29", 6);
  }
  for (const [x, y] of table.jaws) circle(ctx, px(x), py(y), table.jawRadius * SCALE, "#0a4a29");

  paths.forEach((path, i) => {
    for (let k = 1; k < path.length; k++) {
      line(px(path[k - 1][0]), py(path[k - 1][1]), px(path[k][0]), py(path[k][1]),
           i === 0 ? "rgba(255,255,255,0.5)" : "rgba(255,110,110,0.6)", 1.5);
    }
  });

  const [white] = balls;
  if (!playing && !white.potted) {
    const angle = Number($("aim").value) * Math.PI / 180;
    ctx.setLineDash([6, 6]);
    line(px(white.x), py(white.y), px(white.x + Math.cos(angle)), py(white.y + Math.sin(angle)),
         "rgba(255,255,255,0.7)", 1);
    ctx.setLineDash([]);
  }
  balls.forEach((ball, i) => {
    if (!ball.potted) circle(ctx, px(ball.x), py(ball.y), table.radius * SCALE, COLOURS[i]);
  });
}

function drawTip() {
  const context = tip.getContext("2d");
  context.clearRect(0, 0, 80, 80);
  circle(context, 40, 40, 38, COLOURS[0]);
  circle(context, 40, 40, 38 * table.maxTipOffset, "#ddd6c4");
  circle(context, 40 + spin.side * 38, 40 - spin.top * 38, 5, "#1c5bd6");
}

function ballsAt(frames, time) {
  let index = 0;
  while (index + 1 < frames.length && frames[index + 1][0] <= time) index++;
  const [start, states] = frames[index];
  const t = time - start;
  return states.map(([x, y, vx, vy, ax, ay, potted]) => ({
    x: x + vx * t + ax * t * t / 2,
    y: y + vy * t + ay * t * t / 2,
    potted,
  }));
}

function animate(shot) {
  const mine = ++run;
  const began = performance.now();
  playing = true;
  function step(now) {
    if (mine !== run) return;
    const time = Math.min(Math.max((now - began) / 1000, 0), shot.duration);
    balls = ballsAt(shot.frames, time);
    balls.forEach((ball, i) => { if (!ball.potted) paths[i].push([ball.x, ball.y]); });
    if (time >= shot.duration) playing = false;
    draw();
    if (playing) requestAnimationFrame(step);
    else $("message").textContent = balls.map((b, i) => b.potted ? ["White", "Red"][i] + " potted." : "").join(" ");
  }
  requestAnimationFrame(step);
}

async function shoot() {
  if (playing || balls.some((ball) => ball.potted)) {
    $("message").textContent = playing ? "" : "Put the balls back first.";
    return;
  }
  before = balls.map((ball) => [ball.x, ball.y]);
  const reply = await fetch("/shot", {
    method: "POST",
    body: JSON.stringify({
      white: before[0], red: before[1], aim: Number($("aim").value),
      power: $("power").value / 100, side: spin.side, top: spin.top,
    }),
  });
  const shot = await reply.json();
  $("message").textContent = shot.error || "";
  if (shot.error) return;
  paths = [[before[0]], [before[1]]];
  animate(shot);
}

function restore(positions) {
  run++;
  playing = false;
  place(positions);
  paths = [[], []];
  $("message").textContent = "";
  draw();
}

function mouse(event) {
  const box = canvas.getBoundingClientRect();
  const scale = canvas.width / box.width;
  return {
    x: (event.clientX - box.left) * scale / SCALE - MARGIN,
    y: table.width + MARGIN - (event.clientY - box.top) * scale / SCALE,
  };
}

function moveBall(index, { x, y }) {
  const r = table.radius;
  const to = { x: Math.min(Math.max(x, r), table.length - r), y: Math.min(Math.max(y, r), table.width - r) };
  const other = balls[1 - index];
  if (other.potted || Math.hypot(to.x - other.x, to.y - other.y) >= 2 * r) {
    Object.assign(balls[index], to);
  }
}

canvas.addEventListener("pointerdown", (event) => {
  if (playing) return;
  const at = mouse(event);
  const found = balls.findIndex((b) => !b.potted && Math.hypot(b.x - at.x, b.y - at.y) < 2 * table.radius);
  paths = [[], []];
  if (found >= 0) {
    dragged = found;
    canvas.setPointerCapture(event.pointerId);
  } else {
    const degrees = Math.atan2(at.y - balls[0].y, at.x - balls[0].x) * 180 / Math.PI;
    $("aim").value = ((degrees + 360) % 360).toFixed(3);
  }
  draw();
});
canvas.addEventListener("pointermove", (event) => {
  if (dragged === null) return;
  moveBall(dragged, mouse(event));
  draw();
});
canvas.addEventListener("pointerup", () => { dragged = null; });

tip.addEventListener("click", (event) => {
  let side = (event.offsetX - 40) / 38;
  let top = (40 - event.offsetY) / 38;
  const shrink = Math.min(1, table.maxTipOffset / Math.hypot(side, top));
  spin = { side: side * shrink, top: top * shrink };
  drawTip();
});

$("aim").addEventListener("input", draw);
$("power").addEventListener("input", () => { $("powerText").textContent = $("power").value + "%"; });
$("shoot").addEventListener("click", shoot);
$("replay").addEventListener("click", () => { if (before) restore(before); });
$("reset").addEventListener("click", () => restore([START.white, START.red]));
document.addEventListener("keydown", (event) => {
  if (event.code === "Space") { event.preventDefault(); shoot(); }
});

async function start() {
  table = await (await fetch("/table")).json();
  canvas.width = (table.length + 2 * MARGIN) * SCALE;
  canvas.height = (table.width + 2 * MARGIN) * SCALE;
  place([START.white, START.red]);
  $("power").dispatchEvent(new Event("input"));
  drawTip();
  draw();
}

start();
