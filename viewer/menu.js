// The test shot menu.
import { PRESETS } from "./presets.js";
import { $ } from "./controls.js";

function card({ title, hint, colour }) {
  const button = document.createElement("button");
  button.className = "card";
  const dot = document.createElement("i");
  dot.style.background = colour;
  const name = document.createElement("b");
  name.textContent = title;
  const note = document.createElement("small");
  note.textContent = hint;
  button.append(dot, name, note);
  return button;
}

export function createMenu(onPick) {
  const menu = $("menu");
  for (const preset of PRESETS) {
    const button = card(preset);
    button.addEventListener("click", () => {
      menu.close();
      onPick(preset.shot);
    });
    $("cards").append(button);
  }
  $("openMenu").addEventListener("click", () => menu.showModal());
  $("closeMenu").addEventListener("click", () => menu.close());
}
