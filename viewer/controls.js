// The shot controls under the table.
export const $ = (id) => document.getElementById(id);

export function createControls(maxTipOffset, onChange) {
  const tip = $("tip");
  let spin = { side: 0, top: 0 };

  function drawTip() {
    const context = tip.getContext("2d");
    const circle = (x, y, radius, colour) => {
      context.beginPath();
      context.arc(x, y, radius, 0, 2 * Math.PI);
      context.fillStyle = colour;
      context.fill();
    };
    circle(38, 38, 36, "#f5f1e6");
    circle(38, 38, 36 * maxTipOffset, "#ddd6c4");
    circle(38 + spin.side * 36, 38 - spin.top * 36, 5, "#1c5bd6");
  }

  function refresh() {
    $("powerText").textContent = `${$("power").value}%`;
    $("elevationText").textContent = `${$("elevation").value}°`;
    drawTip();
    onChange();
  }

  tip.addEventListener("click", (event) => {
    const side = (event.offsetX - 38) / 36;
    const top = (38 - event.offsetY) / 36;
    const shrink = Math.min(1, maxTipOffset / Math.hypot(side, top));
    spin = { side: side * shrink, top: top * shrink };
    refresh();
  });
  for (const id of ["aim", "power", "elevation"]) $(id).addEventListener("input", refresh);

  return {
    refresh,
    read: () => ({
      aim: Number($("aim").value) || 0,
      power: $("power").value / 100,
      elevation: Number($("elevation").value),
      ...spin,
    }),
    set({ aim, power, elevation, side, top }) {
      $("aim").value = aim;
      $("power").value = Math.round(power * 100);
      $("elevation").value = elevation;
      spin = { side, top };
      refresh();
    },
  };
}
