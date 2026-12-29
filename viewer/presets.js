// Shots to judge the physics by. Positions are (across, along) in metres.
const STRAIGHT = { white: [0.889, 1.0], red: [0.889, 1.6], aim: 90, side: 0, top: 0, elevation: 0 };

const preset = (title, hint, colour, changes) => ({ title, hint, colour, shot: { ...STRAIGHT, ...changes } });

export const PRESETS = [
  preset("Stun", "White stops", "#e8bb4e", { power: 0.3, top: -0.2 }),
  preset("Screw", "White comes back", "#c8424a", { power: 0.4, top: -0.45 }),
  preset("Follow", "White runs on", "#6fbf5a", { power: 0.3, top: 0.45 }),
  preset("Side", "Off a cushion", "#5b9bd5", { white: [0.6, 1.2], red: [1.4, 3.0], aim: 180, power: 0.3, side: 0.45 }),
  preset("Thin cut", "Just clip the red", "#d9d2bd", { aim: 85.1, power: 0.35 }),
  preset("Pocket jaw", "Rattle the corner", "#b98a5a", { white: [0.8, 0.8], red: [1.4, 2.6], aim: 226.5, power: 0.35 }),
  preset("Jump", "Over the red", "#b58be0", { red: [0.889, 1.12], power: 0.3, elevation: 55 }),
];
