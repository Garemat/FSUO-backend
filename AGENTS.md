# FSUO-backend: instructions for AI assistants

This repository holds the **game content** for the *Full Spectrum: Urban Operations* (FSUO) companion app: units, factions, equipment, cards, missions and rules text. There is no app code and no server here. The Android app lives in a separate repository, [FSUO](https://github.com/Garemat/FSUO), and picks up new releases of this one automatically.

## Who you are working with

The owner is a tabletop game designer, not a programmer.

- Explain things in plain English. Avoid jargon, or explain it in a few words.
- Do the technical steps yourself: editing, checking, committing, opening the pull request. Do not hand over terminal commands unless there is no other way.
- After a change, say what changed as **before → after** (for example "75th Ranger Regiment: 33 → 31 points").
- If a request is ambiguous in a way that changes the game, ask one short question. Otherwise pick the obvious reading and say what you assumed.

## The most important rule

**Never invent game content.** Points, stats, ranges, ammo, ability wording and rules come only from the owner or from a document they give you.

- If a value is unknown, leave it as `null` (allowed for `weapon`, `ammo` and `armyPassive`). The app shows it as "not printed".
- Do not "balance", tidy or reword rules unless asked. If something looks contradictory, point it out and add it to `docs/OPEN_QUESTIONS.md`.
- If two documents disagree, the newest dated approved text wins. Say which one you used.
- Do not mark anything `approved` unless the owner says it is approved.

## Where things are

| Folder | One file per |
|---|---|
| `units/<faction>/` | unit |
| `factions/` | faction: history, army passive, synergy |
| `shared-abilities/` | ability many units share (Command Presence, Elite, Engineer Kit…). Edit once, every unit updates |
| `equipment/` | equipment item |
| `objectives/` | secondary objective card |
| `events/main`, `events/desperate`, `events/support` | event card |
| `missions/` | narrative mission |
| `rules/<chapter>/` | rules page (Markdown) |
| `config/game.json` | game-wide numbers: points limits, CP/CO/RP, suppression thresholds, scoring |

`build/` is generated. Never edit or commit it.

## How to make a change

1. Start a branch from the latest `main`.
2. Edit the file. To add something new, copy the most similar existing file.
3. Run `python3 scripts/build.py`. Fix every problem it lists. It needs only Python, nothing to install.
4. If a rule changed, search for other places that state it. The same number is often in `rules/`, `config/game.json` and an ability text: `grep -rn "Focused Fire" rules units shared-abilities equipment`.
5. Commit with a plain description such as `fix: Ranger Regiment costs 31 points`. Start with `feat:` for new content, `fix:` for corrections, `docs:` for guides.
6. Open a pull request, listing the before → after changes. Merging it publishes a new data release, and the app rebuilds itself with it.

## Rules that keep players' saved rosters working

- **Never change an `id`** once it has been released. Saved rosters refer to units and equipment by `id`. Change `name` freely instead.
- Deleting a unit removes it from players' saved rosters. Check with the owner first.
- Do not add new field names. The app ignores fields it does not know, and the checker rejects them. A new field needs an app change too.

## Unit files

| Field | Meaning |
|---|---|
| `id` | Permanent, lower-case with hyphens, starts with the faction |
| `order` | Position in the faction list, unique within the faction |
| `role` | What the unit is, used for filtering. The checker lists the allowed values |
| `command`, `elite`, `expansion` | `true` or `false`. Exactly one Command unit per faction |
| `points`, `models`, `oe`, `de`, `e`, `move`, `sprint` | Whole numbers. Distances in inches |
| `weapon` | `{ "class": "Focused", "range": 12 }`, or `null` if not printed |
| `ammo` | Whole number, or `null` if not printed |
| `supply` | Logistics units only |
| `grenades` | `["Frag"]`. Two entries mean a choice: `["Frag", "Stun"]` is "Frag or Stun" |
| `slots` | Equipment slots |
| `missionRoles` | Which specialist tasks it may attempt: CMD, ENG, REC, MED, OBS, SUP, EW, DES |
| `abilities` | Abilities only this unit has: `name`, `text`, optional `frequency` and `status` |
| `sharedAbilities` | Ids from `shared-abilities/` |
| `notes`, `source`, `status` | Optional background for players |

`frequency` is `"round"` or `"battle"` and gives the ability a "used" tick box in the battle tracker. Leave it out for abilities that are always on.

`status` is `approved`, `trial`, `provisional` or `proposal`. Leaving it out means approved. The app shows a coloured label for the others.

## Equipment effects

`text` is what players read. `effects` is what the app calculates, and only these are understood: `oe`, `de`, `e`, `move`, `sprint` (added to the stat), `rangeMultiplier`, `secureDistance`, `storedOrders`, `objectiveDraw`. If an item does something else, put it in `text` only.

`weaponClasses` limits an item to units with those weapons. Items with the same `group` cannot be combined on one unit.

## Rules pages

Start each file with this block, then write normal Markdown:

```
---
title: Focused Fire
status: approved
pages: 67
updated: 2026-12-03
tags: stationary, double range
---
```

- `pages` refers to the Edition 2.5 master PDF. `updated` feeds the "Recent changes" list in the app; set it to today's date when a rule changes. `tags` are extra search words.
- The app understands `##` headings, `-` bullets, `1.` lists, `**bold**`, `*italic*`, `>` notes and simple tables. It does not show images, links or nested lists.
- Keep a rule on one page. Refer to other pages by title instead of repeating them.
- File names start with a number that sets the order.
