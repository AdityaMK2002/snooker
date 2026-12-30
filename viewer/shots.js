// The list of the best shots the search found.
import { $ } from "./controls.js";

const percent = (share) => `${Math.round(share * 100)}%`;

function route({ pocket, cushions }) {
  const count = cushions === 0 ? "straight" : `${cushions} cushion${cushions > 1 ? "s" : ""}`;
  return `${pocket} · ${count}`;
}

function spinName({ side, top }) {
  const names = [top > 0 ? "top" : top < 0 ? "screw" : "", side > 0 ? "right" : side < 0 ? "left" : ""];
  return names.filter(Boolean).join(" + ") || "centre";
}

function row(shot, onPick) {
  const button = document.createElement("button");
  const main = document.createElement("b");
  main.textContent = route(shot);
  const note = document.createElement("small");
  note.textContent = `${shot.aim.toFixed(3)}° · ${percent(shot.power)} · ${spinName(shot)}`;
  button.append(main, note);
  button.addEventListener("click", () => onPick(shot));
  return button;
}

export function showShots(shots, onPick) {
  $("shotRows").replaceChildren(...shots.map((shot) => row(shot, onPick)));
  $("shotList").hidden = shots.length === 0;
}
