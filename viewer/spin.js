// The white ball you press to choose where the cue strikes it.
const SIZE = 264;
const RADIUS = 124;

function describe({ side, top }) {
  const words = [];
  if (Math.abs(top) > 0.05) words.push(top > 0 ? "Top" : "Back");
  if (Math.abs(side) > 0.05) words.push(side > 0 ? "Right" : "Left");
  return words.length ? words.join(" + ") : "Centre ball";
}

export function createSpin(canvas, label, maxOffset, onChange) {
  const context = canvas.getContext("2d");
  const middle = SIZE / 2;
  let spin = { side: 0, top: 0 };

  function circle(x, y, radius, fill) {
    context.beginPath();
    context.arc(x, y, radius, 0, 2 * Math.PI);
    context.fillStyle = fill;
    context.fill();
  }

  function draw() {
    context.clearRect(0, 0, SIZE, SIZE);
    const shade = context.createRadialGradient(95, 80, 10, middle, middle, RADIUS);
    shade.addColorStop(0, "#ffffff");
    shade.addColorStop(0.7, "#ddd5bf");
    shade.addColorStop(1, "#a89f89");
    circle(middle, middle, RADIUS, shade);
    context.setLineDash([10, 8]);
    context.strokeStyle = "#8d846e";
    context.lineWidth = 3;
    context.beginPath();
    context.arc(middle, middle, RADIUS * maxOffset, 0, 2 * Math.PI);
    context.stroke();
    const x = middle + spin.side * RADIUS;
    const y = middle - spin.top * RADIUS;
    circle(x, y, 20, "#ffffff");
    circle(x, y, 15, "#1f62d6");
    label.textContent = describe(spin);
  }

  function press(event) {
    const box = canvas.getBoundingClientRect();
    const side = (((event.clientX - box.left) / box.width) * SIZE - middle) / RADIUS;
    const top = (middle - ((event.clientY - box.top) / box.height) * SIZE) / RADIUS;
    const shrink = Math.min(1, maxOffset / Math.hypot(side, top));
    spin = { side: side * shrink, top: top * shrink };
    draw();
    onChange();
  }
  canvas.addEventListener("pointerdown", (event) => {
    canvas.setPointerCapture(event.pointerId);
    press(event);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (event.buttons) press(event);
  });

  return {
    read: () => ({ ...spin }),
    set(next) {
      spin = { ...next };
      draw();
    },
  };
}
