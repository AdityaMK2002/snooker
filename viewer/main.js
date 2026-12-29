// Puts the page together: the table, the balls, the controls and playback.
import * as THREE from "three";
import { createBalls } from "./balls.js";
import { $, createControls } from "./controls.js";
import { createCue } from "./cue.js";
import { createMenu } from "./menu.js";
import { attachPointer } from "./pointer.js";
import { resultText, showResult } from "./result.js";
import { createScene } from "./scene.js";
import { buildTable } from "./table.js";

const START = { white: [0.75, 0.75], red: [0.95, 2.3] };
const DEFAULT_SHOT = { aim: 90, power: 0.35, elevation: 0, side: 0, top: 0 };

const layout = await (await fetch("/table")).json();
const { renderer, scene, camera, controls: orbit, view } = createScene($("view"));
scene.add(buildTable(layout));
const balls = createBalls(layout, scene);
const cue = createCue(scene);

let positions = structuredClone(START);   // where the balls rest
let before = structuredClone(START);      // where they were before the shot
let playing = null;                       // { shot, time }
let waiting = false;
let over = false;                         // a shot has ended with a ball gone

const controls = createControls(0.5);
const busy = () => waiting || playing !== null;
const say = (text) => { $("message").textContent = text; };
const stop = () => { $("shoot").disabled = false; };

function setTable(next) {
  playing = null;
  over = false;
  positions = structuredClone(next);
  balls.place(positions);
  showResult("");
  say("");
}

async function shoot() {
  if (busy() || over) return;
  waiting = true;
  try {
    const reply = await fetch("/shot", {
      method: "POST", body: JSON.stringify({ ...positions, ...controls.read() }),
    });
    const shot = await reply.json();
    if (shot.error) return say(shot.error);
    say("");
    before = structuredClone(positions);
    playing = { shot, time: 0 };
    $("shoot").disabled = true;
    $("replay").hidden = false;
  } catch {
    say("The server is not answering.");
  } finally {
    waiting = false;
  }
}

function finish(shot) {
  const gone = [...shot.potted, ...shot.offTable];
  for (const [name, frames] of Object.entries(shot.balls)) {
    const [x, y] = frames[frames.length - 1];
    positions[name] = [x, y];
    balls.meshes[name].visible = !gone.includes(name);
  }
  over = gone.length > 0;
  showResult(resultText(shot));
}

attachPointer({
  layout, canvas: renderer.domElement, camera, controls: orbit, balls: balls.meshes, isBusy: busy,
  onAim([x, y]) {
    const [wx, wy] = positions.white;
    const degrees = THREE.MathUtils.radToDeg(Math.atan2(y - wy, x - wx));
    controls.setAim(degrees);
  },
  onMove(name, [x, y]) {
    const r = layout.radius;
    const to = [THREE.MathUtils.clamp(x, r, layout.width - r), THREE.MathUtils.clamp(y, r, layout.length - r)];
    const other = positions[name === "white" ? "red" : "white"];
    if (Math.hypot(to[0] - other[0], to[1] - other[1]) < 2 * r) return;
    positions[name] = to;
    balls.place({ [name]: to });
  },
});

createMenu((shot) => {
  if (waiting) return;
  stop();
  setTable({ white: shot.white, red: shot.red });
  controls.set(shot);
});

function look(name) {
  view(name, balls.meshes.white.position, controls.read().aim);
  for (const button of document.querySelectorAll("[data-view]")) {
    button.setAttribute("aria-pressed", String(button.dataset.view === name));
  }
}
for (const button of document.querySelectorAll("[data-view]")) {
  button.addEventListener("click", () => look(button.dataset.view));
}

function reset() {
  stop();
  setTable(START);
  controls.set(DEFAULT_SHOT);
  $("replay").hidden = true;
}

function replay() {
  stop();
  setTable(before);
  $("replay").hidden = true;
}

$("shoot").addEventListener("click", shoot);
$("reset").addEventListener("click", reset);
$("resultReset").addEventListener("click", reset);
$("replay").addEventListener("click", replay);
$("again").addEventListener("click", replay);
document.addEventListener("keydown", (event) => {
  // A focused button or the open menu handles Space itself.
  if (event.code !== "Space" || $("menu").open || event.target.closest("button")) return;
  event.preventDefault();
  shoot();
});

const clock = new THREE.Timer();
renderer.setAnimationLoop((now) => {
  clock.update(now);
  const seconds = Math.min(clock.getDelta(), 0.05);
  if (playing) {
    playing.time = Math.min(playing.time + seconds, playing.shot.duration);
    balls.show(playing.shot, playing.time, seconds);
    if (playing.time >= playing.shot.duration) {
      finish(playing.shot);
      playing = null;
      stop();
    }
  }
  const { aim, power, elevation, side, top } = controls.read();
  cue.update({
    white: balls.meshes.white.position, radius: layout.radius, aim, power, elevation, side, top,
    visible: !playing && !over,
  });
  orbit.update();
  renderer.render(scene, camera);
});

reset();
look("orbit");
