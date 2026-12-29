// Puts the page together: the table, the balls, the controls and playback.
import * as THREE from "three";
import { createBalls } from "./balls.js";
import { $, createControls } from "./controls.js";
import { createCue } from "./cue.js";
import { attachPointer } from "./pointer.js";
import { PRESETS } from "./presets.js";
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

const controls = createControls(0.5, () => {});
const busy = () => waiting || playing !== null;
const say = (text) => { $("message").textContent = text; };

function setTable(next) {
  playing = null;
  over = false;
  positions = structuredClone(next);
  balls.place(positions);
  say("");
}

async function shoot() {
  if (busy()) return;
  if (over) return say("Put the balls back first.");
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
  say([...shot.potted.map((n) => `The ${n} is potted.`),
       ...shot.offTable.map((n) => `The ${n} left the table.`)].join(" "));
}

attachPointer({
  layout, canvas: renderer.domElement, camera, controls: orbit, balls: balls.meshes, isBusy: busy,
  onAim([x, y]) {
    const [wx, wy] = positions.white;
    const degrees = THREE.MathUtils.radToDeg(Math.atan2(y - wy, x - wx));
    $("aim").value = ((degrees + 360) % 360).toFixed(3);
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

for (const name of Object.keys(PRESETS)) $("preset").add(new Option(name, name));
$("preset").addEventListener("change", (event) => {
  const preset = PRESETS[event.target.value];
  event.target.blur();
  if (!preset || waiting) return;
  setTable({ white: preset.white, red: preset.red });
  controls.set(preset);
});
for (const button of document.querySelectorAll("[data-view]")) {
  button.addEventListener("click", () => view(button.dataset.view, balls.meshes.white.position, controls.read().aim));
}
$("shoot").addEventListener("click", shoot);
$("replay").addEventListener("click", () => setTable(before));
$("reset").addEventListener("click", () => {
  setTable(START);
  controls.set(DEFAULT_SHOT);
  $("preset").value = "";
});
document.addEventListener("keydown", (event) => {
  if (event.code === "Space") {
    event.preventDefault();
    shoot();
  }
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

setTable(START);
controls.refresh();
view("orbit");
