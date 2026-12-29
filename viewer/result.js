// The panel shown when a shot ends with a ball gone.
import { $ } from "./controls.js";

const capital = (word) => word[0].toUpperCase() + word.slice(1);

export function resultText({ potted, offTable }) {
  return [...potted.map((name) => `${capital(name)} potted`),
          ...offTable.map((name) => `${capital(name)} off the table`)].join(", ");
}

// An empty text hides the panel and brings the shot controls back.
export function showResult(text) {
  $("resultText").textContent = text;
  $("result").hidden = !text;
  $("shotControls").hidden = Boolean(text);
}
