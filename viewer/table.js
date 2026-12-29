// The 3D table: cloth, cushions, wooden rails, pockets, legs and floor.
import * as THREE from "three";
import { CUSHION_DEPTH, bedOutline, cushionOutlines, pockets } from "./outline.js";
import { clothTexture, woodTexture } from "./textures.js";

const RAIL_WIDTH = 0.13;
const FLOOR = -0.85;

function solid(geometry, material) {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

// A flat outline given thickness between two heights.
function slab(shape, bottom, top, material, bevel = 0) {
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: top - bottom - 2 * bevel, bevelEnabled: bevel > 0, curveSegments: 24,
    bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel, bevelSegments: 3,
  });
  geometry.rotateX(Math.PI / 2);
  const mesh = solid(geometry, material);
  mesh.position.y = top - bevel;
  return mesh;
}

function roundedRectangle(u, v, radius) {
  const shape = new THREE.Shape();
  shape.absarc(u - radius, v - radius, radius, 0, Math.PI / 2);
  shape.absarc(radius - u, v - radius, radius, Math.PI / 2, Math.PI);
  shape.absarc(radius - u, radius - v, radius, Math.PI, 1.5 * Math.PI);
  shape.absarc(u - radius, radius - v, radius, 1.5 * Math.PI, 2 * Math.PI);
  return shape;
}

export function buildTable(layout) {
  const table = new THREE.Group();
  const u = layout.length / 2 + CUSHION_DEPTH;
  const v = layout.width / 2 + CUSHION_DEPTH;

  const cloth = clothTexture(layout, 2 * u, 2 * v);
  cloth.repeat.set(1 / (2 * u), 1 / (2 * v));
  cloth.offset.set(0.5, 0.5);
  const clothMaterial = new THREE.MeshStandardMaterial({ map: cloth, roughness: 0.95 });
  const cushionMaterial = new THREE.MeshStandardMaterial({ color: "#0c5c30", roughness: 0.9 });
  const wood = new THREE.MeshPhysicalMaterial({
    map: woodTexture(), roughness: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.2,
  });
  const dark = new THREE.MeshStandardMaterial({ color: "#070504", roughness: 1, side: THREE.DoubleSide });
  const net = new THREE.MeshStandardMaterial({ color: "#8a7a62", wireframe: true });
  const brass = new THREE.MeshStandardMaterial({ color: "#c9a24b", metalness: 1, roughness: 0.3 });

  table.add(slab(bedOutline(layout, true), -0.03, 0, clothMaterial));
  for (const shape of cushionOutlines(layout)) {
    table.add(slab(shape, 0, layout.noseHeight + 0.006, cushionMaterial, 0.004));
  }

  const rails = roundedRectangle(u + RAIL_WIDTH, v + RAIL_WIDTH, 0.09);
  rails.holes.push(bedOutline(layout, false));
  table.add(slab(rails, -0.02, layout.noseHeight + 0.016, wood, 0.008));

  const skirt = roundedRectangle(u + RAIL_WIDTH - 0.02, v + RAIL_WIDTH - 0.02, 0.08);
  skirt.holes.push(bedOutline(layout, false));
  table.add(slab(skirt, -0.17, -0.02, wood));

  for (const { centre, radius } of pockets(layout)) {
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius * 0.85, 0.1, 40, 1, true), dark);
    wall.position.set(centre.x, -0.05, centre.y);
    const basket = new THREE.Mesh(
      new THREE.CylinderGeometry(radius * 0.8, radius * 0.5, 0.11, 18, 4, true), net);
    basket.position.set(centre.x, -0.15, centre.y);
    // A brass cap around the back of each pocket.
    const middle = Math.abs(centre.x) < 0.1;
    const arc = middle ? Math.PI : 1.5 * Math.PI;
    const facing = Math.atan2(Math.sign(centre.y), middle ? 0 : Math.sign(centre.x));
    const cap = solid(new THREE.TorusGeometry(radius + 0.006, 0.01, 12, 40, arc), brass);
    cap.rotation.set(Math.PI / 2, 0, facing - arc / 2);
    cap.position.set(centre.x, layout.noseHeight + 0.016, centre.y);
    table.add(wall, basket, cap);
  }

  const leg = [[0, 0], [0.06, 0], [0.085, 0.06], [0.055, 0.12], [0.07, 0.4], [0.1, 0.55], [0.1, 0.68], [0, 0.68]]
    .map(([r, h]) => new THREE.Vector2(r, h));
  const legGeometry = new THREE.LatheGeometry(leg, 24);
  for (const along of [-u, -u / 3, u / 3, u]) {
    for (const across of [-v, v]) {
      const mesh = solid(legGeometry, wood);
      mesh.position.set(along, FLOOR, across);
      table.add(mesh);
    }
  }

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 10),
                               new THREE.MeshStandardMaterial({ color: "#2a1d1c", roughness: 1 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = FLOOR;
  floor.receiveShadow = true;
  table.add(floor);
  return table;
}
