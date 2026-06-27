## Overview

Codes to generate CG and animation.

## Some animation is done via first run trajectory simulation in cartesian coordinate and project onto hex canvas.

TRAJECTRY_landing_animation.py
https://github.com/user-attachments/assets/aa8b413e-d64d-47ea-9a72-65a2f8c5532d


Simulation done in TRAJECTRY_pcle_sim.py and animation is done in route2_animation_escape.py
https://github.com/user-attachments/assets/9ce17773-6af7-47e8-806c-a086ff35c8f0


Simulation done in TRAJECTRY_petal_sim.py and TRAJECTRY_fire_sim.py  and animation is done in route3_animation.py
https://github.com/user-attachments/assets/517ed4e4-f084-439f-8b54-3f826d0bef2e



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

