// The cue stick and the aiming line.
import * as THREE from "three";
import { aimDirection } from "./space.js";

const LENGTH = 1.45;
const DRAWN_TILT = 4.5;   // degrees; keeps a level cue drawn above the rail

function piece(from, to, tipRadius, buttRadius, colour) {
  const geometry = new THREE.CylinderGeometry(tipRadius, buttRadius, to - from, 24);
  geometry.rotateZ(-Math.PI / 2);   // lay it along x, tip towards +x
  geometry.translate(-(from + to) / 2, 0, 0);
  const mesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ color: colour, roughness: 0.3 }));
  mesh.castShadow = true;
  return mesh;
}

export function createCue(scene) {
  const stick = new THREE.Group();
  stick.add(piece(0, 0.008, 0.0048, 0.0048, "#2b6ea8"),
            piece(0.008, 0.03, 0.0048, 0.005, "#c9a24b"),
            piece(0.03, 0.95, 0.005, 0.0105, "#d8b57a"),
            piece(0.95, LENGTH, 0.0105, 0.0145, "#1d0f08"));
  stick.rotation.order = "YZX";

  const line = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(1, 0, 0)]),
    new THREE.LineDashedMaterial({ color: "#ffffff", dashSize: 0.03, gapSize: 0.025, transparent: true, opacity: 0.6 }));
  line.computeLineDistances();
  scene.add(stick, line);

  function update({ white, radius, aim, power, elevation, side, top, visible }) {
    stick.visible = line.visible = visible;
    const direction = aimDirection(aim);
    const right = new THREE.Vector3().crossVectors(direction, new THREE.Vector3(0, 1, 0));
    const heading = Math.atan2(-direction.z, direction.x);
    const raise = THREE.MathUtils.degToRad(Math.max(elevation, DRAWN_TILT));
    const back = direction.clone().multiplyScalar(-Math.cos(raise)).setY(Math.sin(raise));
    stick.rotation.set(0, heading, -raise);
    stick.position.copy(white)
      .addScaledVector(back, radius + 0.012 + power * 0.14)
      .addScaledVector(right, side * radius);
    stick.position.y += top * radius;
    line.position.copy(white).addScaledVector(direction, radius);
    line.rotation.y = heading;
  }

  return { update };
}
