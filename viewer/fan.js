// The ring around the white: what each direction does.
import * as THREE from "three";
import { toScene } from "./space.js";

const INNER = 0.06;
const OUTER = 0.115;
const LIFT = 0.002;
// Indexed by the search's codes: miss, hit, pot.
const COLOURS = ["#5c6660", "#4aa3df", "#ffc933"];

export function createFan(layout, scene) {
  const mesh = new THREE.Mesh(
    new THREE.BufferGeometry(),
    new THREE.MeshBasicMaterial({
      vertexColors: true, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false,
    }));
  mesh.visible = false;
  scene.add(mesh);

  function show([x, y], codes) {
    const points = [];
    const colours = [];
    const corner = (degrees, reach) => toScene(
      layout, x + reach * Math.cos(degrees), y + reach * Math.sin(degrees), LIFT);
    codes.forEach((code, i) => {
      const from = (i / codes.length) * 2 * Math.PI;
      const to = ((i + 1) / codes.length) * 2 * Math.PI;
      const quad = [corner(from, INNER), corner(from, OUTER), corner(to, OUTER),
                    corner(from, INNER), corner(to, OUTER), corner(to, INNER)];
      const colour = new THREE.Color(COLOURS[code]);
      for (const point of quad) {
        points.push(point.x, point.y, point.z);
        colours.push(colour.r, colour.g, colour.b);
      }
    });
    mesh.geometry.dispose();
    mesh.geometry = new THREE.BufferGeometry();
    mesh.geometry.setAttribute("position", new THREE.Float32BufferAttribute(points, 3));
    mesh.geometry.setAttribute("color", new THREE.Float32BufferAttribute(colours, 3));
  }

  return { show, setVisible: (visible) => { mesh.visible = visible; } };
}
