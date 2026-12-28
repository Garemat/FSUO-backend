#!/usr/bin/env python3
"""Checks every data file and combines them into build/compendium.json.

    python3 scripts/build.py            check everything, then build
    python3 scripts/build.py --check    check only

Needs nothing but Python 3.9+. Problems are printed in plain English with the
file they are in. Warnings are known gaps and do not stop the build.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_VERSION = 1

ROLES = {
    "Command", "Infantry", "Engineer", "Medic", "Recon", "Sharpshooter", "Mortar",
    "Heavy support", "Electronic warfare", "Support",
    "Urban specialist", "Objective specialist", "Logistics specialist",
}
WEAPON_CLASSES = {"Personal", "Assault", "Focused", "Standard Issue", "Heavy / Support", "Ranged", "Mortar", "Close Quarters"}
GRENADES = {"Frag", "Smoke", "Stun"}
MISSION_ROLES = {"CMD", "ENG", "REC", "MED", "OBS", "SUP", "EW", "DES"}
FREQUENCIES = {"round", "battle"}
STATUSES = {"approved", "trial", "provisional", "proposal"}
DECKS = {"main", "desperate", "support"}
LAYOUTS = {"horizontal", "vertical", "diagonal-nw-se", "diagonal-sw-ne"}
EFFECTS = {"oe", "de", "e", "move", "sprint", "rangeMultiplier", "secureDistance", "storedOrders", "objectiveDraw"}

errors, warnings = [], []


def rel(path):
    return path.relative_to(ROOT).as_posix()


class Entry:
    """One data file, with helpers that record friendly error messages."""

    def __init__(self, path, data):
        self.path, self.data, self.known = path, data, set()

    def fail(self, message):
        errors.append(f"{rel(self.path)}: {message}")

    def field(self, name, kind, required=True, choices=None, low=None, high=None, nullable=False):
        self.known.add(name)
        if name not in self.data:
            if required:
                self.fail(f'"{name}" is missing.')
            return None
        value = self.data[name]
        if value is None and nullable:
            return None
        wrong_type = not isinstance(value, kind) or (kind is int and isinstance(value, bool))
        if wrong_type:
            wanted = {int: "a whole number", str: "text", bool: "true or false", list: "a list", dict: "a group { }"}[kind]
            self.fail(f'"{name}" should be {wanted}, but it is {json.dumps(value, ensure_ascii=False)}.')
            return None
        if kind is str and not value.strip():
            self.fail(f'"{name}" is empty.')
        for item in (value if kind is list else [value]):
            if choices and item not in choices:
                self.fail(f'"{name}" has "{item}", which is not allowed. Use one of: {", ".join(sorted(map(str, choices)))}.')
        if kind is int and ((low is not None and value < low) or (high is not None and value > high)):
            self.fail(f'"{name}" is {value}, but it must be between {low} and {high}.')
        return value

    def finish(self):
        for name in self.data:
            if name not in self.known:
                self.fail(f'"{name}" is not a known field. Check the spelling, or see AGENTS.md for the field list.')


def load_folder(folder, pattern="*.json"):
    entries = []
    for path in sorted((ROOT / folder).glob(pattern)):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as problem:
            errors.append(f"{rel(path)}: this is not valid JSON near line {problem.lineno} ({problem.msg}). Look for a missing comma or quote.")
            continue
        if not isinstance(data, dict):
            errors.append(f"{rel(path)}: the file should start with {{ and end with }}.")
            continue
        entries.append(Entry(path, data))
    if not entries:
        errors.append(f"{folder}/: no files found.")
    return entries


def check_ids(entries, what):
    seen = {}
    for entry in entries:
        value = entry.field("id", str)
        if not value:
            continue
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", value):
            entry.fail(f'"id" is "{value}". Use only lower-case letters, numbers and hyphens.')
        if value in seen:
            entry.fail(f'"id" "{value}" is already used by {seen[value]}. Every {what} needs its own id.')
        seen[value] = rel(entry.path)
    return set(seen)


def check_numbering(entries, field, what):
    seen = {}
    for entry in entries:
        value = entry.field(field, int, low=1, high=999)
        if value in seen:
            entry.fail(f'"{field}" {value} is already used by {seen[value]}. Give this {what} its own number.')
        seen[value] = rel(entry.path)


def check_abilities(entry):
    for ability in entry.field("abilities", list) or []:
        if not isinstance(ability, dict):
            entry.fail('each item in "abilities" should be a group { } with a name and text.')
            continue
        part = Entry(entry.path, ability)
        part.field("name", str)
        part.field("text", str)
        part.field("frequency", str, required=False, choices=FREQUENCIES)
        part.field("status", str, required=False, choices=STATUSES)
        part.finish()


def check_units(units, factions, shared):
    for faction in sorted(factions):
        mine = [u for u in units if u.data.get("faction") == faction]
        check_numbering(mine, "order", "unit")
        commands = [u.data.get("name") for u in mine if u.data.get("command")]
        if len(commands) != 1:
            errors.append(f"units/{faction}/: there must be exactly one Command unit, but there are {len(commands)}: {commands}.")
    for entry in units:
        entry.field("name", str)
        faction = entry.field("faction", str, choices=factions)
        if faction and entry.path.parent.name != faction:
            entry.fail(f'the unit says faction "{faction}" but the file is in the "{entry.path.parent.name}" folder.')
        entry.field("role", str, choices=ROLES)
        for name in ("command", "elite", "expansion"):
            entry.field(name, bool)
        entry.field("points", int, low=0, high=200)
        entry.field("models", int, low=1, high=20)
        for name in ("oe", "de", "e"):
            entry.field(name, int, low=1, high=6)
        entry.field("move", int, low=0, high=36)
        entry.field("sprint", int, low=0, high=36)
        weapon = entry.field("weapon", dict, nullable=True)
        if weapon is not None:
            part = Entry(entry.path, weapon)
            part.field("class", str, choices=WEAPON_CLASSES)
            part.field("range", int, low=1, high=72)
            part.finish()
        entry.field("ammo", int, nullable=True, low=0, high=99)
        entry.field("supply", int, required=False, low=0, high=99)
        entry.field("grenades", list, choices=GRENADES)
        entry.field("slots", int, low=0, high=10)
        entry.field("missionRoles", list, choices=MISSION_ROLES)
        check_abilities(entry)
        entry.field("sharedAbilities", list, choices=shared)
        entry.field("notes", list, required=False)
        entry.field("source", str, required=False)
        entry.field("status", str, required=False, choices=STATUSES)
        entry.finish()
        for name, label in (("weapon", "weapon and range"), ("ammo", "ammo")):
            if entry.data.get(name) is None:
                warnings.append(f"{rel(entry.path)}: no {label} has been printed yet.")
        if not entry.data.get("grenades"):
            warnings.append(f"{rel(entry.path)}: no grenade type has been printed yet.")


def load_rules():
    rules, seen = [], {}
    for chapter_dir in sorted(p for p in (ROOT / "rules").iterdir() if p.is_dir()):
        chapter = re.sub(r"^\d+-", "", chapter_dir.name).replace("-", " ")
        chapter = chapter[:1].upper() + chapter[1:]
        for path in sorted(chapter_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
            if not match:
                errors.append(f"{rel(path)}: the file must start with a --- block holding title, status, pages and tags.")
                continue
            meta = {}
            for line in match[1].splitlines():
                key, colon, value = line.partition(":")
                if not colon:
                    errors.append(f'{rel(path)}: could not understand the line "{line}" at the top of the file.')
                meta[key.strip()] = value.strip()
            for key in ("title", "status"):
                if not meta.get(key):
                    errors.append(f'{rel(path)}: "{key}" is missing at the top of the file.')
            for key in meta:
                if key not in {"title", "status", "pages", "updated", "tags"}:
                    errors.append(f'{rel(path)}: "{key}" is not a known heading field.')
            if meta.get("status") and meta["status"] not in STATUSES:
                errors.append(f'{rel(path)}: status "{meta["status"]}" is not allowed. Use one of: {", ".join(sorted(STATUSES))}.')
            if meta.get("updated") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["updated"]):
                errors.append(f'{rel(path)}: "updated" should look like 2026-12-28.')
            if not match[2].strip():
                errors.append(f"{rel(path)}: the page has no rules text.")
            rule_id = re.sub(r"^\d+-", "", path.stem)
            if rule_id in seen:
                errors.append(f'{rel(path)}: another rules page is already called "{rule_id}" ({seen[rule_id]}). Rename one of them.')
            seen[rule_id] = rel(path)
            rules.append({
                "id": rule_id, "chapter": chapter, "title": meta.get("title", ""), "status": meta.get("status", ""),
                "pages": meta.get("pages", ""), "updated": meta.get("updated") or None,
                "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
                "body": match[2].strip(),
            })
    return rules


def report_errors():
    print(f"\nFound {len(errors)} problem(s) to fix:\n")
    for message in errors:
        print(f"  ✗ {message}")
    return 1


def main():
    config = Entry(ROOT / "config/game.json", {})
    try:
        config.data = json.loads(config.path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as problem:
        errors.append(f"config/game.json: could not be read ({problem}).")
    for name, kind in (("edition", str), ("rulesDate", str), ("setting", str), ("formats", list), ("uniqueUnits", bool), ("resources", dict),
                       ("suppression", dict), ("dice", dict), ("scoring", dict), ("eventRounds", dict), ("rounds", list)):
        config.field(name, kind)
    config.finish()

    factions, units = load_folder("factions"), load_folder("units", "*/*.json")
    shared, equipment = load_folder("shared-abilities"), load_folder("equipment")
    objectives, missions = load_folder("objectives"), load_folder("missions")
    events = load_folder("events", "*/*.json")

    if errors:  # unreadable files would cause a pile of misleading follow-on errors
        return report_errors()

    faction_ids, shared_ids = check_ids(factions, "faction"), check_ids(shared, "shared ability")
    unit_ids, event_ids = check_ids(units, "unit"), check_ids(events, "event card")
    check_ids(equipment, "equipment item"), check_ids(objectives, "objective"), check_ids(missions, "mission")

    for entry in shared:
        entry.field("name", str), entry.field("text", str)
        entry.field("frequency", str, required=False, choices=FREQUENCIES)
        entry.field("status", str, required=False, choices=STATUSES)
        entry.finish()

    check_numbering(factions, "order", "faction")
    for entry in factions:
        for name in ("name", "code", "title", "quote", "identity"):
            entry.field(name, str)
        entry.field("status", str, choices={"established", "provisional"})
        entry.field("history", list)
        passive = entry.field("armyPassive", dict, nullable=True)
        if passive is None:
            warnings.append(f"{rel(entry.path)}: no army passive has been printed yet.")
        else:
            part = Entry(entry.path, passive)
            part.field("name", str), part.field("text", str)
            part.field("frequency", str, required=False, choices=FREQUENCIES)
            part.finish()
        synergy = entry.field("synergy", dict, nullable=True)
        if synergy:
            part = Entry(entry.path, synergy)
            part.field("name", str), part.field("text", str)
            part.field("units", list, choices=unit_ids)
            part.field("status", str, required=False, choices=STATUSES)
            part.finish()
        entry.finish()

    check_units(units, faction_ids, shared_ids)

    check_numbering(equipment, "order", "item")
    for entry in equipment:
        entry.field("name", str), entry.field("text", str)
        entry.field("points", int, low=0, high=100)
        entry.field("status", str, required=False, choices=STATUSES)
        entry.field("weaponClasses", list, required=False, choices=WEAPON_CLASSES)
        entry.field("group", str, required=False)
        for name, value in (entry.field("effects", dict, required=False) or {}).items():
            if name not in EFFECTS:
                entry.fail(f'effect "{name}" is not one the app understands. Use one of: {", ".join(sorted(EFFECTS))}.')
            if not isinstance(value, int) or isinstance(value, bool):
                entry.fail(f'effect "{name}" should be a whole number.')
        entry.finish()

    check_numbering(objectives, "number", "objective")
    for entry in objectives:
        entry.field("name", str), entry.field("text", str)
        entry.field("vp", int, low=0, high=20)
        entry.field("redrawIf", str, required=False)
        entry.field("status", str, required=False, choices=STATUSES)
        entry.finish()

    for entry in events:
        deck = entry.field("deck", str, choices=DECKS)
        if deck and entry.path.parent.name != deck:
            entry.fail(f'the card says deck "{deck}" but the file is in the "{entry.path.parent.name}" folder.')
        entry.field("name", str), entry.field("text", str)
        entry.field("excludes", list, required=False, choices=event_ids)
        entry.field("status", str, required=False, choices=STATUSES)
    for deck in sorted(DECKS):
        check_numbering([e for e in events if e.data.get("deck") == deck], "number", "card")
    for entry in events:
        entry.finish()

    check_numbering(missions, "number", "mission")
    for entry in missions:
        for name in ("name", "subtitle", "brief", "scenarioRule"):
            entry.field(name, str)
        entry.field("layout", str, choices=LAYOUTS)
        points = entry.field("objectives", dict)
        if points is not None and set(points) != {"A", "B", "C"}:
            entry.fail('"objectives" must name exactly A, B and C.')
        entry.field("prioritySectors", list, choices={"Q1", "Q2", "Q3", "Q4"})
        for name in ("scenarioRuleStatus", "tasksStatus"):
            entry.field(name, str, required=False, choices=STATUSES)
        for task in entry.field("tasks", list) or []:
            part = Entry(entry.path, task)
            part.field("role", str, choices=MISSION_ROLES), part.field("objective", str, choices={"A", "B", "C"})
            part.finish()
        entry.finish()

    rules = load_rules()

    if errors:
        return report_errors()

    if warnings and "--quiet" not in sys.argv:
        print(f"{len(warnings)} known gaps (these do not stop the build). Run with --gaps to list them.")
        if "--gaps" in sys.argv:
            for message in warnings:
                print(f"  - {message}")

    def ordered(entries, *keys):
        return [e.data for e in sorted(entries, key=lambda e: [e.data[k] for k in keys])]

    faction_order = {f.data["id"]: f.data["order"] for f in factions}
    deck_order = {"main": 0, "desperate": 1, "support": 2}
    compendium = {
        "schemaVersion": SCHEMA_VERSION,
        "version": os.environ.get("DATA_VERSION", "dev"),
        "config": config.data,
        "factions": ordered(factions, "order"),
        "units": [u.data for u in sorted(units, key=lambda u: (faction_order[u.data["faction"]], u.data["order"]))],
        "sharedAbilities": ordered(shared, "id"),
        "equipment": ordered(equipment, "order"),
        "objectives": ordered(objectives, "number"),
        "events": [e.data for e in sorted(events, key=lambda e: (deck_order[e.data["deck"]], e.data["number"]))],
        "missions": ordered(missions, "number"),
        "rules": rules,
    }
    summary = ", ".join(f"{len(compendium[k])} {k}" for k in ("factions", "units", "equipment", "objectives", "events", "missions", "rules"))
    if "--check" in sys.argv:
        print(f"All good: {summary}.")
        return 0
    out = ROOT / "build/compendium.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(compendium, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"All good: {summary}.\nWrote {rel(out)} (version {compendium['version']}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
