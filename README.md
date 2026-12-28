# FSUO-backend

Game content for the **Full Spectrum: Urban Operations** companion app: units, factions, equipment, cards, missions and rules.

The Android app is in [Garemat/FSUO](https://github.com/Garemat/FSUO). Keeping the content here means the game can be updated without touching any app code.

**Want to change something in the game?** Read [docs/HOW_TO_UPDATE.md](docs/HOW_TO_UPDATE.md). No programming needed.

## How an update reaches players

1. A change is merged into `main` here.
2. The checks run, and a new data release (`v1.0.1`, `v1.0.2`…) is published automatically.
3. The app repository looks for new data every six hours, then builds a new app version containing it.

## What is in here

| Folder | Contents |
|---|---|
| `units/` | 109 units in 9 factions, one file each |
| `factions/` | History, army passive and synergy |
| `shared-abilities/` | Abilities used by many units |
| `equipment/` | 28 equipment items |
| `objectives/` | 27 secondary objective cards |
| `events/` | 27 Main, 9 Desperate Situation and 6 Strategic Support cards |
| `missions/` | 16 narrative missions |
| `rules/` | Rules reference, one page per topic |
| `config/game.json` | Points limits, resources, thresholds and scoring |

Content follows the Edition 2.5 Game Ready Master, December 2026. Known gaps and contradictions are in [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md).

## Checking the data

```
python3 scripts/build.py
```

Needs Python 3.9 or newer and nothing else. It explains any mistake in plain English.

## Rights

Full Spectrum: Urban Operations, its rules, setting and unit profiles belong to their author. The repository is public so the app can be built from it; no licence to reuse the game content is granted.
