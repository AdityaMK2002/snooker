// Click the cloth to aim, drag a ball to move it.
import * as THREE from "three";
import { toPhysics } from "./space.js";

const CLICK_SLACK = 5;   // pixels a click may move and still count

export function attachPointer({ layout, canvas, camera, controls, balls, isBusy, onAim, onMove }) {
  const ray = new THREE.Raycaster();
  const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -layout.radius);
  let dragged = null;
  let pressed = null;

  function cast(event) {
    const box = canvas.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2(
      ((event.clientX - box.left) / box.width) * 2 - 1,
      1 - ((event.clientY - box.top) / box.height) * 2), camera);
  }
  const onCloth = () => ray.ray.intersectPlane(plane, new THREE.Vector3());

  // Capture phase, so that dragging a ball does not also turn the camera.
  canvas.addEventListener("pointerdown", (event) => {
    cast(event);
    pressed = [event.clientX, event.clientY];
    const hit = Object.entries(balls).find(([, mesh]) => mesh.visible && ray.intersectObject(mesh, false).length);
    if (hit && !isBusy()) {
      dragged = hit[0];
      controls.enabled = false;
      canvas.setPointerCapture(event.pointerId);
    }
  }, true);

  canvas.addEventListener("pointermove", (event) => {
    if (!dragged) return;
    cast(event);
    const point = onCloth();
    if (point) onMove(dragged, toPhysics(layout, point));
  });

  canvas.addEventListener("pointerup", (event) => {
    const still = pressed && Math.hypot(event.clientX - pressed[0], event.clientY - pressed[1]) < CLICK_SLACK;
    if (!dragged && still && !isBusy()) {
      cast(event);
      const point = onCloth();
      if (point) onAim(toPhysics(layout, point));
    }
    dragged = null;
    controls.enabled = true;
  });
}
