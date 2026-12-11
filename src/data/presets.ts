export interface BuildPreset {
  id: string
  name: string
  tagline: string
  keystone: string
  /** Ordered node IDs (`30/30`), where 1st Act of Faith binds to Slot F and 2nd binds to Slot G */
  pickedIds: number[]
}

export const BUILD_PRESETS: BuildPreset[] = [
  {
    id: 'sanctuary-anchor',
    name: 'The Sanctuary Anchor',
    tagline:
      '30/30 Max Team Support · Slot F Shield of Aversion + Slot G Icon of Purity · 200 Max Faith · Full Coherency Aura Cycling',
    keystone: 'Sainted Reliquae',
    pickedIds: [
      3, 80, 85, 4, 77, 78, 79, 8, 11, 101, 16, 42, 91, 32, 35, 33, 34, 37, 38,
      61, 10, 54, 15, 40, 13, 83, 84, 90, 57, 60,
    ],
  },
  {
    id: 'beacon-bulwark',
    name: 'Beacon Bulwark',
    tagline:
      '30/30 Havoc 40 Frontline Tank · Neural Whip + Shield of Aversion · 43.75% Double-Stacked Radiance DR + ≤75 HP Hit Cap',
    keystone: "God Emperor's Beacon",
    pickedIds: [
      1, 72, 73, 3, 80, 7, 14, 27, 8, 11, 16, 15, 12, 43, 86, 45, 46, 47, 48,
      84, 40, 92, 83, 90, 57, 96, 59, 13, 60, 65,
    ],
  },
  {
    id: 'penitent-juggernaut',
    name: 'Penitent Juggernaut',
    tagline:
      '30/30 20-Stack Melee Bruiser · 1-Act Austerity (Shield of Aversion) · Full 45% HP→Faith Absorption (Skips Pious Mantra Bug)',
    keystone: 'Auto-Chastise',
    pickedIds: [
      3, 80, 85, 7, 65, 26, 23, 25, 97, 22, 31, 21, 12, 44, 49, 51, 93, 94, 50,
      58, 98, 20, 62, 30, 24, 41, 28, 63, 14, 15,
    ],
  },
]
