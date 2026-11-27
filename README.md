## Overview

Codes to generate CG and animation for visual novel, https://ub001.itch.io/landing


**Sample CG**

<img width="1300" height="740" alt="station_scene_1st_004" src="https://github.com/user-attachments/assets/7bad5c17-b0b4-45d6-a86b-34307d30adff" />
<img width="1300" height="740" alt="end2_scene_005" src="https://github.com/user-attachments/assets/963b1f3a-86b0-466a-bc1e-9534e8cf567d" />
<img width="1300" height="740" alt="end3_scene_006" src="https://github.com/user-attachments/assets/8caf615e-0d27-4a35-8906-7489e434e72d" />
<img width="1300" height="740" alt="end2_scene_002" src="https://github.com/user-attachments/assets/ae3e3c15-f13e-4326-8f18-ee27163e755e" />
<img width="1300" height="740" alt="end3_scene_004" src="https://github.com/user-attachments/assets/df501442-7095-411b-93da-358d969a609f" />
<img width="1300" height="740" alt="end2_scene_004" src="https://github.com/user-attachments/assets/b1e728d2-d8a5-4c45-a9a6-f08eec507c14" />
<img width="1300" height="740" alt="field_scene_CLOSESHOT_3rd_001" src="https://github.com/user-attachments/assets/17f8e27e-05c6-48d8-8963-fb871986f51c" />
<img width="1300" height="740" alt="pier_scene_004" src="https://github.com/user-attachments/assets/f491b003-2d90-47b8-9d7d-3f53c793cc4e" />

## Some animations were created by projecting simulated trajectories onto the canvas.
**[TRAJECTRY_landing_animation.py](TRAJECTRY_landing_animation.py)** — landing trajectory simulation projected onto hex canvas

<video src="https://github.com/user-attachments/assets/aa8b413e-d64d-47ea-9a72-65a2f8c5532d" controls width="100%"></video>

---

**[TRAJECTRY_pcle_sim.py](TRAJECTRY_pcle_sim.py)** → **[route2_animation_escape.py](route2_animation_escape.py)** — particle trajectory simulation in geomagnetic field

<video src="https://github.com/user-attachments/assets/9ce17773-6af7-47e8-806c-a086ff35c8f0" controls width="100%"></video>

---

**[TRAJECTRY_petal_sim.py](TRAJECTRY_petal_sim.py)** + **[TRAJECTRY_fire_sim.py](TRAJECTRY_fire_sim.py)** → **[route3_animation.py](route3_animation.py)** — 0-33s: linear and quadratic drag force, 43s-end: heat equation.

<video src="https://github.com/user-attachments/assets/517ed4e4-f084-439f-8b54-3f826d0bef2e" controls width="100%"></video>



## Walk Through

```
Start (×1, ×2) — silent, no choices
│
Start (×3+)
├── "Repair shell"
│       └── ending_accident ✓
│
└── "Do not repair"
        ├── "Repair shell"
        │       ├── "Yes" → ending_TrueTrue ✓
        │       └── "No"  → ending_TrueFalse ✓
        │
        └── "Do not repair"
                └── ending_False ✓
│
[all 4 endings collected + played through from the beginning each time, no save-loading the choice page]
└── Round 1.5 — true ending scene (one-time) ✓
        │
        └── Round 2 — linear ✓
                │
                └── Round 3 — linear ✓
                        │
                        └── Round 4 — loops forever
```

## Repository Structure

```
LANDING_CG/
├── cg_plot_fn.py                        ← hex canvas core: scene setup, color, masking
├── cg_draw_fn.py                        ← hex drawing utilities
├── character_plot_fn.py                 ← character body part definitions (wanderer)
│
├── TRAJECTRY_landing_animation.py       ← trajectory simulation → landing animation
├── TRAJECTRY_pcle_sim.py                ← particle trajectory simulation
├── TRAJECTRY_petal_sim.py               ← petal trajectory simulation
├── TRAJECTRY_fire_sim.py                ← fire trajectory simulation
│
├── landing_animation_001/002/003.py     ← Round 1 landing animations
├── landing_animation_route3_1/2/3.py    ← Round 3 landing animations
├── landing_animation_route4.py          ← Round 4 landing animation
│
├── route2_animation_escape.py           ← Round 2 escape animation
├── route2_animation_against.py          ← Round 2 against animation
├── route2_animation_loop.py             ← Round 2 loop animation
├── route3_animation.py                  ← Round 3 animation
│
├── combine_landing_animation.py         ← combine Round 1 animation clips
├── combine_route2_animation.py          ← combine Round 2 animation clips
├── combine_route3_animation.py          ← combine Round 3 animation clips
├── combine_route4_animation.py          ← combine Round 4 animation clips
│
├── landing_scene_plot.py                ← landing scene CG
├── field_scene_CLOSESHOT_plot.py        ← field close shot CG
├── field_scene_LONGSHOT_plot.py         ← field long shot CG
├── pier_scene_plot.py                   ← pier scene CG
├── station_scene_1ST_plot.py            ← station scene (1st visit) CG
├── station_scene_2ND_plot.py            ← station scene (2nd visit) CG
├── route3_scene_plot.py                 ← Round 3 scene CG
├── route4_scene_plot.py                 ← Round 4 scene CG
├── word_scene_plot.py                   ← word/text scene CG
├── death_scene_plot.py                  ← death scene CG
├── end1_scene_plot.py                   ← ending 1 CG
├── end2_scene_plot.py                   ← ending 2 CG
├── end3_scene_plot.py                   ← ending 3 CG
├── end3_animation.py                    ← ending 3 animation
├── menu_icon_plot.py                    ← menu icon CG
│
├── CG/                                  ← output folder for generated images/videos
├── walkthrough.txt                      ← game logic reference
└── README.md
```
