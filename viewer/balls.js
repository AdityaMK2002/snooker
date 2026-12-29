// Glossy balls that move and spin as the physics says.
import * as THREE from "three";
import { toScene } from "./space.js";

const LOOKS = { white: ["#f3eedd", "#b3131b"], red: ["#b30f17", "#5e0509"] };
const DOT_DIRECTIONS = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];

// Small dots make the spin visible.
function createBall(radius, [colour, dotColour]) {
  const ball = new THREE.Mesh(
    new THREE.SphereGeometry(radius, 48, 32),
    new THREE.MeshPhysicalMaterial({ color: colour, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05 }));
  ball.castShadow = true;
  ball.receiveShadow = true;
  const dot = new THREE.CircleGeometry(radius * 0.11, 20);
  const paint = new THREE.MeshStandardMaterial({ color: dotColour, roughness: 0.3 });
  for (const direction of DOT_DIRECTIONS) {
    const mark = new THREE.Mesh(dot, paint);
    mark.position.fromArray(direction).multiplyScalar(radius * 1.002);
    mark.lookAt(mark.position.clone().multiplyScalar(2));
    ball.add(mark);
  }
  return ball;
}

export function createBalls(layout, scene) {
  const balls = {};
  for (const [name, look] of Object.entries(LOOKS)) {
    balls[name] = createBall(layout.radius, look);
    scene.add(balls[name]);
  }

  function place(positions) {
    for (const [name, [x, y]] of Object.entries(positions)) {
      balls[name].position.copy(toScene(layout, x, y, layout.radius));
      balls[name].visible = true;
    }
  }

  // Show a frame of a shot, spinning each ball for `seconds`.
  function show(shot, time, seconds) {
    const at = time / shot.frameSeconds;
    for (const [name, frames] of Object.entries(shot.balls)) {
      const index = Math.min(Math.floor(at), frames.length - 1);
      const next = frames[Math.min(index + 1, frames.length - 1)];
      const mix = Math.min(at - index, 1);
      const [x, y, z, wx, wy, wz] = frames[index];
      balls[name].position.copy(toScene(layout, x, y, z).lerp(toScene(layout, next[0], next[1], next[2]), mix));
      const spin = new THREE.Vector3(wy, wz, wx);
      const speed = spin.length();
      if (speed > 0) {
        balls[name].quaternion.premultiply(
          new THREE.Quaternion().setFromAxisAngle(spin.divideScalar(speed), speed * seconds));
      }
    }
  }

  return { meshes: balls, place, show };
}
