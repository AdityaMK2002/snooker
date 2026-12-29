// Renderer, lights, camera and the three camera views.
import * as THREE from "three";
import { OrbitControls } from "./vendor/OrbitControls.js";
import { RoomEnvironment } from "./vendor/RoomEnvironment.js";
import { aimDirection } from "./space.js";

export function createScene(container) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  container.append(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color("#0d0f11");
  const environment = new THREE.PMREMGenerator(renderer);
  scene.environment = environment.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.3;

  // Three lamps over the table, as in a snooker hall.
  for (const along of [-1.1, 0, 1.1]) {
    const lamp = new THREE.SpotLight("#fff3dc", 6, 0, 0.95, 0.7, 1.6);
    lamp.position.set(along, 1.7, 0);
    lamp.target.position.set(along, 0, 0);
    lamp.castShadow = true;
    lamp.shadow.mapSize.set(2048, 2048);
    lamp.shadow.bias = -0.00005;
    lamp.shadow.camera.near = 0.5;
    scene.add(lamp, lamp.target);
  }

  const camera = new THREE.PerspectiveCamera(40, 1, 0.02, 40);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.maxPolarAngle = 1.45;
  controls.minDistance = 0.25;
  controls.maxDistance = 9;

  function view(name, white, aim) {
    const narrow = Math.max(1, 1.8 / camera.aspect);
    if (name === "top") {
      // Smaller windows need more room for the panels at the sides.
      camera.position.set(0, 4.1 * narrow * (narrow > 1 ? 1.2 : 1), 0.001);
      controls.target.set(0, 0, 0);
    } else if (name === "cue") {
      const direction = aimDirection(aim);
      camera.position.copy(white).addScaledVector(direction, -0.9).setY(0.42);
      controls.target.copy(white).addScaledVector(direction, 0.6);
    } else {
      camera.position.set(-3.1, 2.1, 1.7).multiplyScalar(narrow * 1.04);
      controls.target.set(0, -0.42, 0);   // sits the table above the bottom panels
    }
    controls.update();
  }

  function resize() {
    const { clientWidth, clientHeight } = container;
    renderer.setSize(clientWidth, clientHeight);
    camera.aspect = clientWidth / clientHeight;
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(container);
  resize();

  return { renderer, scene, camera, controls, view };
}
