// Puts the page together: the table, the balls, the controls and playback.
import * as THREE from "three";
import { createBalls } from "./balls.js";
import { $, createControls } from "./controls.js";
import { createCue } from "./cue.js";
import { createFan } from "./fan.js";
import { createMenu } from "./menu.js";
import { attachPointer } from "./pointer.js";
import { resultText, showResult } from "./result.js";
import { createScene } from "./scene.js";
import { showShots } from "./shots.js";
import { buildTable } from "./table.js";

const START = { white: [0.75, 0.75], red: [0.95, 2.3] };
const DEFAULT_SHOT = { aim: 90, power: 0.35, elevation: 0, side: 0, top: 0 };

const layout = await (await fetch("/table")).json();
const { renderer, scene, camera, controls: orbit, view } = createScene($("view"));
scene.add(buildTable(layout));
const balls = createBalls(layout, scene);
const cue = createCue(scene);
const fan = createFan(layout, scene);

let positions = structuredClone(START);   // where the balls rest
let before = structuredClone(START);      // where they were before the shot
let playing = null;                       // { shot, time }
let waiting = false;
let over = false;                         // a shot has ended with a ball gone
let changes = 0;                          // bumped on every table change, to drop late replies
let searching = false;
let searched = null;                      // the position the fan belongs to

const controls = createControls(0.5);
const busy = () => waiting || searching || playing !== null;
const say = (text) => { $("message").textContent = text; };
const stop = () => { $("shoot").disabled = false; };

function forgetSearch() {
  searched = null;
  showShots([]);
}

function setTable(next) {
  changes++;
  playing = null;
  over = false;
  positions = structuredClone(next);
  balls.place(positions);
  showResult("");
  say("");
}

async function shoot() {
  if (busy() || over) return;
  const asked = changes;
  waiting = true;
  try {
    const reply = await fetch("/shot", {
      method: "POST", body: JSON.stringify({ ...positions, ...controls.read() }),
    });
    const shot = await reply.json();
    if (asked !== changes) return;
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

async function findShots() {
  if (busy() || over) return;
  const asked = changes;
  const from = structuredClone(positions);
  const started = Date.now();
  const tick = () => say(`Searching every direction… ${Math.round((Date.now() - started) / 1000)} s`);
  searching = true;
  $("find").disabled = $("shoot").disabled = true;
  tick();
  const timer = setInterval(tick, 1000);
  try {
    const reply = await fetch("/find", { method: "POST", body: JSON.stringify(from) });
    const found = await reply.json();
    clearInterval(timer);
    if (asked !== changes) return say("");
    if (found.error) return say(found.error);
    say(found.shots.length ? "" : "No pot found from here.");
    fan.show(from.white, found.fan);
    searched = JSON.stringify(from);
    showShots(found.shots, (shot) => playFound(from, shot));
  } catch {
    say("The server is not answering.");
  } finally {
    clearInterval(timer);
    searching = false;
    $("find").disabled = $("shoot").disabled = false;
  }
}

function playFound(from, shot) {
  if (busy()) return;
  stop();
  setTable(from);
  controls.set({ ...shot, elevation: 0 });
  shoot();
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
    changes++;
    forgetSearch();
  },
});

createMenu((shot) => {
  if (waiting) return;
  stop();
  forgetSearch();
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
  forgetSearch();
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
$("find").addEventListener("click", findShots);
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
  fan.setVisible(!playing && searched === JSON.stringify(positions));
  orbit.update();
  renderer.render(scene, camera);
});

reset();
look("orbit");
