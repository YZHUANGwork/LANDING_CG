# Game Walkthrough 

## Overview

This game is structured across **4 Rounds** that unlock progressively. Progress is tracked via `persistent` variables, meaning it carries over across sessions. The player must click **Start** each time to advance.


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

---

## Full Progression Checklist

- [ ] Click Start × 3 to unlock Round 1 choices
- [ ] See `ending_accident`
- [ ] See `ending_False`
- [ ] See `ending_TrueTrue`
- [ ] See `ending_TrueFalse`
- [ ] Each ending must be reached by playing from the beginning — save-loading the choice page won't count
- [ ] See Round 1.5 true ending scene
- [ ] Complete Round 2
- [ ] Complete Round 3
- [ ] Round 4 unlocked — loops forever
