// The − and + buttons. Holding one repeats it, faster the longer it is held.
const WAIT = 350;
const EVERY = 80;

export function attachStepper(button, step) {
  let timer = null;
  const stop = () => clearTimeout(timer);

  function repeat(count) {
    step(count);
    timer = setTimeout(() => repeat(count + 1), count === 0 ? WAIT : EVERY);
  }
  button.addEventListener("pointerdown", (event) => {
    if (event.button === 0) repeat(0);
  });
  for (const type of ["pointerup", "pointerleave", "pointercancel"]) {
    button.addEventListener(type, stop);
  }
  // A keyboard press sends a click with no pointer behind it.
  button.addEventListener("click", (event) => {
    if (event.detail === 0) step(0);
  });
}
