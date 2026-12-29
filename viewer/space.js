// The physics uses x across the table, y along it, z up.
// The 3D scene uses x along the table, y up, z across it, centred on the cloth.
import * as THREE from "three";

export function toScene(layout, x, y, height = 0) {
  return new THREE.Vector3(y - layout.length / 2, height, x - layout.width / 2);
}

export function toPhysics(layout, point) {
  return [point.z + layout.width / 2, point.x + layout.length / 2];
}

export function aimDirection(degrees) {
  const angle = THREE.MathUtils.degToRad(degrees);
  return new THREE.Vector3(Math.sin(angle), 0, Math.cos(angle));
}
