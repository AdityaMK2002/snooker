// Aim, cue angle, power and spin.
import { createSpin } from "./spin.js";
import { attachStepper } from "./stepper.js";

export const $ = (id) => document.getElementById(id);

const SEGMENTS = 15;
const MAX_ELEVATION = 60;
// How far one aim step turns, growing as the button is held.
const aimStep = (count) => (count < 10 ? 0.001 : count < 25 ? 0.01 : count < 45 ? 0.1 : 1);

export function createControls(maxTipOffset) {
  const spin = createSpin($("tip"), $("spinText"), maxTipOffset, () => {});
  for (let i = 0; i < SEGMENTS; i++) $("segments").append(document.createElement("span"));

  const setAim = (degrees) => { $("aim").value = (((degrees % 360) + 360) % 360).toFixed(3); };
  const setElevation = (degrees) => { $("elevation").value = Math.min(Math.max(Math.round(degrees), 0), MAX_ELEVATION); };

  function showPower() {
    const percent = Number($("power").value);
    $("powerText").textContent = `${percent}%`;
    const lit = Math.ceil((percent / 100) * SEGMENTS);
    [...$("segments").children].forEach((segment, i) => segment.classList.toggle("on", i < lit));
  }
  $("power").addEventListener("input", showPower);
  $("elevation").addEventListener("change", () => setElevation(Number($("elevation").value) || 0));

  for (const button of document.querySelectorAll("[data-step]")) {
    const by = Number(button.dataset.by);
    attachStepper(button, (count) => {
      if (button.dataset.step === "aim") setAim(Number($("aim").value) + by * aimStep(count));
      else setElevation(Number($("elevation").value) + by);
    });
  }

  return {
    setAim,
    read: () => ({
      aim: Number($("aim").value) || 0,
      power: $("power").value / 100,
      elevation: Math.min(Math.max(Number($("elevation").value) || 0, 0), MAX_ELEVATION),
      ...spin.read(),
    }),
    set({ aim, power, elevation, side, top }) {
      setAim(aim);
      setElevation(elevation);
      $("power").value = Math.round(power * 100);
      showPower();
      spin.set({ side, top });
    },
  };
}
