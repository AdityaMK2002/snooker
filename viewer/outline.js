// Flat outlines of the table parts, as (u along, v across) in metres.
import * as THREE from "three";

export const CUSHION_DEPTH = 0.055;
const ARC_STEPS = 12;

const point = (layout, [x, y]) => new THREE.Vector2(y - layout.length / 2, x - layout.width / 2);
const pockets = (layout) => layout.pockets.map(([x, y, radius]) => ({
  centre: point(layout, [x, y]), radius,
}));

// The playing area plus the cushions. At each pocket the edge bends around the
// pocket circle: inward to cut the cloth, outward to shape the wooden rail.
export function bedOutline(layout, inward) {
  const u = layout.length / 2 + CUSHION_DEPTH;
  const v = layout.width / 2 + CUSHION_DEPTH;
  const all = pockets(layout);
  const find = (su, sv) => all.find((p) =>
    Math.sign(Math.round(p.centre.x * 100)) === su && Math.sign(p.centre.y) === sv);
  const shape = new THREE.Shape();

  // Anticlockwise, starting with the pocket at low u and low v.
  const order = [[-1, -1], [0, -1], [1, -1], [1, 1], [0, 1], [-1, 1]];
  order.forEach(([su, sv], index) => {
    const { centre, radius } = find(su, sv);
    const reach = (edge, at) => Math.sqrt(radius ** 2 - (edge - Math.abs(at)) ** 2);
    const onLongSide = new THREE.Vector2(0, sv * v);
    const onEndSide = new THREE.Vector2(su * u, 0);
    let ends;
    if (su === 0) {
      const half = reach(v, centre.y);
      ends = [-1, 1].map((side) => onLongSide.clone().setX(sv < 0 ? side * half : -side * half));
    } else {
      onLongSide.x = centre.x - su * reach(v, centre.y);
      onEndSide.y = centre.y - sv * reach(u, centre.x);
      // Which side we arrive from alternates around the table.
      ends = su * sv > 0 ? [onEndSide, onLongSide] : [onLongSide, onEndSide];
    }
    const [from, to] = ends;
    if (index === 0) shape.moveTo(from.x, from.y);
    else shape.lineTo(from.x, from.y);
    const angle = (p) => Math.atan2(p.y - centre.y, p.x - centre.x);
    shape.absarc(centre.x, centre.y, radius, angle(from), angle(to), inward);
  });
  shape.closePath();
  return shape;
}

// One outline per cushion, built from the same segments the physics bounces off.
export function cushionOutlines(layout) {
  const lines = layout.lines.map((ends) => ends.map((e) => point(layout, e)));
  const arcs = layout.arcs.map(([x, y, radius]) => ({ centre: point(layout, [x, y]), radius }));
  const touches = (arc, p) => Math.abs(arc.centre.distanceTo(p) - arc.radius) < 1e-4;

  function jaw(end) {
    const arc = arcs.find((a) => touches(a, end));
    for (const [a, b] of lines.filter((l) => l[0].distanceTo(l[1]) < 0.5)) {
      for (const [near, far] of [[a, b], [b, a]]) {
        if (touches(arc, near) && near.distanceTo(end) > 1e-4) return { arc, near, far };
      }
    }
    throw new Error("cushion end without a jaw");
  }

  function curve({ centre, radius }, from, to) {
    const start = Math.atan2(from.y - centre.y, from.x - centre.x);
    let sweep = Math.atan2(to.y - centre.y, to.x - centre.x) - start;
    sweep = Math.atan2(Math.sin(sweep), Math.cos(sweep));
    return Array.from({ length: ARC_STEPS + 1 }, (_, i) => new THREE.Vector2(
      centre.x + radius * Math.cos(start + (sweep * i) / ARC_STEPS),
      centre.y + radius * Math.sin(start + (sweep * i) / ARC_STEPS)));
  }

  return lines.filter((l) => l[0].distanceTo(l[1]) >= 0.5).map(([one, two]) => {
    const first = jaw(one);
    const second = jaw(two);
    // Carry both ends back under the wooden rail.
    const alongU = Math.abs(one.y - two.y) < 1e-6;
    const back = (p) => {
      const q = p.clone();
      if (alongU) q.y = one.y + Math.sign(one.y) * (CUSHION_DEPTH + 0.012);
      else q.x = one.x + Math.sign(one.x) * (CUSHION_DEPTH + 0.012);
      return q;
    };
    return new THREE.Shape([
      back(first.far), first.far,
      ...curve(first.arc, first.near, one),
      ...curve(second.arc, two, second.near),
      second.far, back(second.far),
    ]);
  });
}

export { pockets };
