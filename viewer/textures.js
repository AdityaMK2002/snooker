// Surface textures drawn in the browser, so no image files are needed.
import * as THREE from "three";

function canvasTexture(width, height, paint) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  paint(canvas.getContext("2d"), width, height);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

function speckle(context, width, height, count, shade) {
  for (let i = 0; i < count; i++) {
    context.fillStyle = shade();
    context.fillRect(Math.random() * width, Math.random() * height, 2, 1);
  }
}

// Cloth with the baulk line, the D and the spots, covering spanU by spanV metres.
export function clothTexture(layout, spanU, spanV) {
  const scale = 620;
  const baulk = 0.737 - layout.length / 2;
  const dRadius = 0.292;
  return canvasTexture(spanU * scale, spanV * scale, (context, width, height) => {
    context.fillStyle = "#0d6433";
    context.fillRect(0, 0, width, height);
    speckle(context, width, height, 90000,
            () => (Math.random() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.07)"));
    const x = (u) => (u + spanU / 2) * scale;
    const y = (v) => (spanV / 2 - v) * scale;
    context.strokeStyle = "rgba(255,255,255,0.55)";
    context.lineWidth = 2.5;
    context.beginPath();
    context.moveTo(x(baulk), y(-layout.width / 2));
    context.lineTo(x(baulk), y(layout.width / 2));
    context.stroke();
    context.beginPath();
    context.arc(x(baulk), y(0), dRadius * scale, Math.PI / 2, 3 * Math.PI / 2);
    context.stroke();
    const spots = [[baulk, 0], [baulk, dRadius], [baulk, -dRadius], [0, 0],
                   [layout.length / 4, 0], [layout.length / 2 - 0.324, 0]];
    context.fillStyle = "rgba(255,255,255,0.7)";
    for (const [u, v] of spots) {
      context.beginPath();
      context.arc(x(u), y(v), 4, 0, 2 * Math.PI);
      context.fill();
    }
  });
}

export function woodTexture() {
  const texture = canvasTexture(1024, 256, (context, width, height) => {
    context.fillStyle = "#4a2410";
    context.fillRect(0, 0, width, height);
    for (let i = 0; i < 260; i++) {
      context.strokeStyle = `rgba(${Math.random() < 0.5 ? "20,6,0" : "140,80,35"},0.25)`;
      context.lineWidth = 1 + Math.random() * 3;
      const y = Math.random() * height;
      context.beginPath();
      context.moveTo(0, y);
      context.bezierCurveTo(width / 3, y + Math.random() * 14 - 7,
                            (2 * width) / 3, y + Math.random() * 14 - 7, width, y);
      context.stroke();
    }
  });
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(0.6, 2);
  return texture;
}
