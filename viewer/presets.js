// Shots to judge the physics by. Positions are (across, along) in metres.
const STRAIGHT = { white: [0.889, 1.0], red: [0.889, 1.6], aim: 90, side: 0, top: 0, elevation: 0 };

export const PRESETS = {
  "Stun: white stops": { ...STRAIGHT, power: 0.3, top: -0.2 },
  "Screw: white comes back": { ...STRAIGHT, power: 0.4, top: -0.45 },
  "Follow: white runs on": { ...STRAIGHT, power: 0.3, top: 0.45 },
  "Side off a cushion": { ...STRAIGHT, white: [0.6, 1.2], red: [1.4, 3.0], aim: 180, power: 0.3, side: 0.45 },
  "Thin cut": { ...STRAIGHT, aim: 85.1, power: 0.35 },
  "Pocket jaw": { ...STRAIGHT, white: [0.8, 0.8], red: [1.4, 2.6], aim: 226.5, power: 0.35 },
  "Jump over the red": { ...STRAIGHT, red: [0.889, 1.12], power: 0.3, elevation: 55 },
};
