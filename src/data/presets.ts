import type { ClassId } from '../types/vault'

export interface BuildPreset {
  id: string
  name: string
  tagline: string
  keystone: string
  /** Ordered node IDs (`30/30`); on Sisters Novitiate 1st Act of Faith binds to Slot F and 2nd to Slot G */
  pickedIds: number[]
}

export const PRESETS_BY_CLASS: Record<ClassId, BuildPreset[]> = {
  dauntless: [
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
  ],
  veteran: [
    {
      id: 'squad-leader-focus',
      name: 'Squad Leader (Focus Target!)',
      tagline:
        '30/30 Havoc Team Anchor · Voice of Command + Duty and Honour (+75 Yellow Toughness) · Survivalist Aura · 6-Stack Focus Target!',
      keystone: 'Focus Target!',
      pickedIds: [
        45, 6, 50, 48, 54, 39, 12, 55, 57, 40, 22, 53, 76, 20, 37, 46, 35, 58,
        1, 4, 52, 13, 33, 15, 5, 19, 69, 70, 71, 72,
      ],
    },
    {
      id: 'executioner-marksman',
      name: "Sharpshooter (Marksman's Focus)",
      tagline:
        "30/30 Long-Range Specialist · Executioner's Stance + The Bigger They Are · 15-Stack Marksman's Focus + Deadshot + Shock Trooper",
      keystone: "Marksman's Focus",
      pickedIds: [
        30, 45, 3, 49, 48, 36, 39, 55, 57, 28, 23, 22, 53, 76, 25, 27, 60, 42,
        35, 4, 51, 32, 59, 24, 26, 52, 61, 62, 63, 64,
      ],
    },
    {
      id: 'commando-specialist',
      name: 'Commando (Weapons Specialist)',
      tagline:
        "30/30 Hybrid Skirmisher · Infiltrate + Hunter's Resolve · Shredder Frag + Grenade Tinkerer · Full Weapons Specialist Loop",
      keystone: 'Weapons Specialist',
      pickedIds: [
        6, 45, 50, 2, 48, 54, 39, 34, 18, 57, 17, 22, 14, 75, 10, 31, 21, 58,
        35, 1, 15, 5, 8, 7, 16, 19, 65, 66, 67, 68,
      ],
    },
  ],
  zealot: [
    {
      id: 'fury-blazing-piety',
      name: 'Crit Fanatic (Blazing Piety)',
      tagline:
        '30/30 High-Crit Blender · Fury of the Faithful + Redoubled Zeal · Benediction Aura · Scourge + Enduring Faith + Full Blazing Piety Loop',
      keystone: 'Blazing Piety',
      pickedIds: [
        4, 10, 15, 18, 5, 65, 8, 3, 46,
        6, 68, 54, 17, 21, 64, 73, 34, 22, 26, 52,
        11, 1, 61, 45, 9, 63, 47, 48, 49, 50,
      ],
    },
    {
      id: 'chorus-martyrdom',
      name: 'Havoc Anchor (Martyrdom + Chorus)',
      tagline:
        '30/30 Frontline Tank · Chorus of Spiritual Fortitude + Holy Cause (+40% Team TDR) · Beacon of Purity · 5-Stack Martyrdom (+50% Damage / +37.5% TDR / +30% Attack Speed)',
      keystone: 'Martyrdom',
      pickedIds: [
        4, 32, 10, 18, 77, 5, 65, 7, 3, 46, 82,
        21, 58, 64, 73, 19, 34, 20, 23,
        16, 13, 62, 35, 36, 14, 37, 38, 71, 39, 59,
      ],
    },
    {
      id: 'shroudfield-judgement',
      name: 'Stealth Assassin (Inexorable Judgement)',
      tagline:
        '30/30 High-Mobility Duelist · Shroudfield + Master-Crafted + Perfectionist · Zealous Pilgrim (4s Unkillable on Stealth) · Full 20-Stack Inexorable Judgement',
      keystone: 'Inexorable Judgement',
      pickedIds: [
        2, 10, 15, 18, 5, 65, 8, 3, 74,
        27, 57, 76, 31, 66, 53, 34, 28, 29, 33, 69,
        67, 72, 70, 41, 55, 56, 42, 43, 44, 60,
      ],
    },
  ],
  psyker: [
    {
      id: 'shriek-warp-siphon',
      name: 'Soulblaze Purgatus (Warp Siphon)',
      tagline:
        "30/30 Warp-Flame Controller · Venting Shriek + Creeping Flames · Seer's Presence · 6-Stack Warp Siphon + Penetration of the Soul",
      keystone: 'Warp Siphon',
      pickedIds: [
        1, 2, 5, 6, 44,
        9, 8,
        62, 15, 26, 76, 77, 66, 25, 74, 75, 31,
        16, 18, 20,
        61, 69, 80, 35, 34, 68, 45, 48, 59, 57,
      ],
    },
    {
      id: 'dome-empowered-smite',
      name: 'Telekine Anchor (Empowered Psionics)',
      tagline:
        "30/30 Havoc Team Support · Telekine Dome + Sanctuary (+50% TDR) · Seer's Presence · 3-Charge Empowered Smite + Enfeeble",
      keystone: 'Empowered Psionics',
      pickedIds: [
        1, 2, 5, 6, 44,
        12, 30,
        62, 15, 26, 76, 77, 27, 32, 65, 31,
        39, 42, 41,
        61, 38, 69, 68, 35, 34, 81, 47, 52, 51, 56,
      ],
    },
    {
      id: 'gaze-disrupt-destiny',
      name: 'Scrier Duelist (Disrupt Destiny)',
      tagline:
        "30/30 High-Crit Skirmisher · Scrier's Gaze + Precognition + Warp Unbound · Prescience Aura · 25-Stack Disrupt Destiny",
      keystone: 'Disrupt Destiny',
      pickedIds: [
        3, 4, 6, 7, 44,
        10, 23,
        62, 24, 26, 32, 28, 33, 64, 67, 31,
        17, 21, 22, 63,
        61, 35, 36, 38, 71, 79, 46, 53, 54, 60,
      ],
    },
  ],
  ogryn: [
    {
      id: 'skullbreaker-heavy-hitter',
      name: 'Skullbreaker (Heavy Hitter)',
      tagline:
        "30/30 Heavy-Melee Bleed Bruiser · Indomitable + Trample + Pulverise · Bonebreaker's Aura · 8-Stack Heavy Hitter + Crunch! + Delight in Destruction",
      keystone: 'Heavy Hitter',
      pickedIds: [
        11, 5, 1, 2, 6,
        54, 58,
        33, 61, 65, 70,
        44, 46, 47, 57,
        85, 15, 68, 10,
        7,
        67, 24, 25, 36, 37, 40,
        26, 75, 79, 76,
      ],
    },
    {
      id: 'bulwark-feel-no-pain',
      name: 'Loyal Bulwark (Feel No Pain)',
      tagline:
        '30/30 Havoc Frontline Tank · Loyal Protector + No Pain! + Valuable Distraction · Stay Close! · 10-Stack Feel No Pain + Attention Seeker',
      keystone: 'Feel No Pain',
      pickedIds: [
        11, 1, 2, 39, 6,
        13,
        33, 61, 65, 60, 70, 72,
        43, 56, 51,
        10, 62, 59, 85, 15,
        9,
        84, 55, 52, 16, 34,
        23, 27, 28, 29,
      ],
    },
    {
      id: 'gunlugger-burst-limiter',
      name: 'Gunlugger (Burst Limiter Override)',
      tagline:
        "30/30 Heavy Weapons Support · Point-Blank Barrage + Bullet Bravado + Light 'em Up · Bombs Away! · 10-Stack Burst Limiter Override + Good Shootin'",
      keystone: 'Burst Limiter Override',
      pickedIds: [
        71, 39, 4, 6,
        12, 81,
        33, 86, 60, 72,
        45, 53, 50,
        18, 63, 69,
        8,
        41, 84, 80, 19, 20, 42, 17, 38, 66,
        21, 30, 31, 73,
      ],
    },
  ],
  adamant: [
    {
      id: 'houndmaster-execution-order',
      name: 'Houndmaster (Execution Order)',
      tagline:
        "30/30 Cyber-Mastiff Hunter · Castigator's Stance + Bloodlust (+75% Dog Damage) · Part of the Squad · Full Execution Order + Serrated Maw (6 Brittleness)",
      keystone: 'Execution Order',
      pickedIds: [
        54, 35, 16, 13, 27, 22,
        6,
        23, 19, 76, 36, 1,
        48, 70, 38,
        11, 41, 42,
        50, 67, 74, 49, 51, 68,
        3, 62, 63, 64, 65, 66,
      ],
    },
    {
      id: 'lone-wolf-terminus',
      name: 'Lone Wolf Enforcer (Terminus Warrant)',
      tagline:
        '30/30 Solo Hybrid · Lone Wolf (+20% Dmg / +10% AS / +15% TDR + Shock Mine Regen) · Nuncio-Aquila + Inspiring Recitation · Full 20-Stack Terminus Warrant',
      keystone: 'Terminus Warrant',
      pickedIds: [
        14, 15, 17, 18, 20, 22,
        12,
        23, 24, 36, 2,
        48, 29, 38, 39,
        10, 43, 44,
        82, 71, 25, 80, 53, 81, 75, 72,
        4, 60, 61, 78,
      ],
    },
    {
      id: 'juggernaut-forceful',
      name: 'Riot Bulwark (Forceful)',
      tagline:
        '30/30 Frontline Stagger Tank · Break the Line + Kill Order · Breaking Dissent · True Grit (50 HP Hit Cap) · Full 10-Stack Forceful + Concussive',
      keystone: 'Forceful',
      pickedIds: [
        15, 18, 86, 56, 28, 22,
        7,
        23, 84, 26, 8,
        48, 69, 39,
        9, 45, 46, 58,
        37, 73, 55, 57, 21, 59,
        5, 30, 31, 32, 33, 34,
      ],
    },
  ],
  broker: [
    {
      id: 'desperado-vultures-mark',
      name: "Desperado Gunslinger (Vulture's Mark)",
      tagline:
        "30/30 Close-Range Gunfighter · Enhanced Desperado + Pick Your Targets (+15% Ranged Rending) · Gunslinger Aura · Full Vulture's Mark Cluster",
      keystone: "Vulture's Mark",
      pickedIds: [
        3, 5, 1, 35, 8, 34, 7, 9,
        10,
        17, 19, 78, 29,
        13,
        60,
        21, 74, 73,
        31, 49, 22, 20, 72, 53, 24, 37,
        26, 57, 59, 58,
      ],
    },
    {
      id: 'rampager-adrenaline-frenzy',
      name: 'Underhive Berserker (Adrenaline Frenzy)',
      tagline:
        '30/30 Melee Blender · Rampage! + Pulverising Strikes + Channelled Aggression (+25% Heavy Rending) + Boiling Blood · Ruffian Aura · Adrenaline Frenzy',
      keystone: 'Adrenaline Frenzy',
      pickedIds: [
        4, 2, 1, 34, 8, 6, 9,
        11,
        19, 18, 16, 29,
        14,
        61,
        28, 68, 69, 71,
        32, 52, 62, 50, 38, 39, 36, 79,
        25, 64, 65, 66,
      ],
    },
    {
      id: 'chemist-chemical-dependency',
      name: 'Chem-Alchemist (Chemical Dependency)',
      tagline:
        '30/30 Team Stimm & Toxin Controller · Stimm Supply + Practiced Deployment + Fast Acting Stimms + Booby Trap · Chem Grenade · 4-Stack Chemical Dependency',
      keystone: 'Chemical Dependency',
      pickedIds: [
        4, 2, 34, 8, 6, 9,
        12,
        18, 16, 29,
        15,
        61, 60,
        27, 75, 76, 77,
        33, 43, 44, 45, 42, 47, 41, 40, 46,
        48, 54, 55, 56,
      ],
    },
  ],
  cryptic: [
    {
      id: 'chordclaw-flensing-protocols',
      name: 'Chordclaw Duelist (Flensing Protocols)',
      tagline:
        '30/30 Melee Boss-Melter · Chordclaw Strike + Slice and Dice (6 Bleed) + Probing Strikes · Foe-Render Creed · Full 8-Stack Flensing Protocols',
      keystone: 'Flensing Protocols',
      pickedIds: [
        9, 23, 81, 13, 12, 11, 72,
        8, 43, 84,
        62, 85,
        79, 50, 80, 19, 16, 49, 29, 76, 31, 10, 90, 25,
        59,
        3, 40, 41, 65, 67,
      ],
    },
    {
      id: 'voltaic-redline-capacitors',
      name: 'Voltaic Arc-Lord (Redline Capacitors)',
      tagline:
        '30/30 Electrocution & Capacitance Engine · Voltaic Emitter + Chain Arcs + Voltaic Motivator · Arc Grenades + Brittleness · Full 5-Stack Redline Capacitors',
      keystone: 'Redline Capacitors',
      pickedIds: [
        22, 77, 17, 51, 14, 56, 24, 20, 15, 48, 92,
        1,
        63, 37, 38, 39,
        61, 68, 69,
        9, 86, 57, 81, 89, 88,
        4, 44, 45, 46, 75,
      ],
    },
    {
      id: 'precision-overload-marksman',
      name: 'Doctrines Marksman (Power Overload)',
      tagline:
        '30/30 Sustained-Fire Gunner · Advanced Combat Doctrines + Hyper-Focus Optics (+30% Crit) · Integrated Refraction Emitter · Ammunition Deposit · Power Overload',
      keystone: 'Power Overload',
      pickedIds: [
        28, 97, 58, 78, 54, 21, 82, 52, 74, 18, 30, 91, 47,
        2,
        64, 32, 33, 95, 96,
        5, 34, 35, 36, 66,
        53, 16, 27,
        6, 70, 71,
      ],
    },
  ],
}

/** Convenience alias for default Sisters Novitiate presets */
export const BUILD_PRESETS: BuildPreset[] = PRESETS_BY_CLASS.dauntless
