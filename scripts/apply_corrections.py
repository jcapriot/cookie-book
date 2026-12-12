#!/usr/bin/env python3
"""Merge a "Recipe corrections" issue into src/corrections.json.

Reads the issue body from the ISSUE_BODY environment variable. The body is only ever
parsed as JSON and checked field by field; it is never executed or put in a shell.
Exit code 1 (with a message on stdout) means the issue could not be applied.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from recipes import DB as BASE_DB  # noqa: E402

UNITS = {"cup", "tbsp", "tsp", "pinch", "stick", "ml", "g", "oz", "lb", "each"}
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
START, END = "<!-- corrections-json -->", "<!-- /corrections-json -->"


def fail(msg):
    print(msg)
    sys.exit(1)


def text(v, field, limit=2000, allow_none=False):
    if v is None and allow_none:
        return v
    if not isinstance(v, str) or len(v) > limit:
        fail(f"{field}: expected text of at most {limit} characters")
    return v


def num_or_none(v, field):
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 < v < 100000:
        fail(f"{field}: expected a positive number or empty")
    return v


def check_db_entry(k, d):
    if not ID_RE.fullmatch(k):
        fail(f"ingredient key {k!r} is not valid")
    if not isinstance(d, dict):
        fail(f"ingredient {k}: bad entry")
    out = {"name": text(d.get("name"), f"{k}.name", 80), "cat": text(d.get("cat"), f"{k}.cat", 80),
           "cup": num_or_none(d.get("cup"), f"{k}.cup"), "each": num_or_none(d.get("each"), f"{k}.each")}
    if d.get("label"):
        lab = d["label"]
        if not (isinstance(lab, list) and len(lab) == 2 and all(isinstance(x, str) and len(x) < 40 for x in lab)):
            fail(f"{k}.label: bad")
        out["label"] = lab
    if d.get("detail"):
        out["detail"] = text(d["detail"], f"{k}.detail", 200)
    if d.get("pref"):
        if d["pref"] not in ("stick", "oz"):
            fail(f"{k}.pref: bad")
        out["pref"] = d["pref"]
    return out


def check_recipe(rid, r, db_keys):
    if not ID_RE.fullmatch(rid) or not isinstance(r, dict) or r.get("id") != rid:
        fail(f"recipe id {rid!r} is not valid")
    margin = r.get("margin")
    if isinstance(margin, bool) or not (margin is None or isinstance(margin, (int, float, str))):
        fail(f"{rid}.margin: bad value")
    if isinstance(margin, str):
        margin = text(margin, f"{rid}.margin", 20)
    ings = r.get("ings")
    if not isinstance(ings, list) or len(ings) > 100:
        fail(f"{rid}.ings: expected a list")
    clean_ings = []
    for n, i in enumerate(ings, 1):
        if not isinstance(i, dict) or i.get("u") not in UNITS or i.get("k") not in db_keys:
            fail(f"{rid}: ingredient {n} has an unknown unit or ingredient")
        clean_ings.append({f: text(i.get(f, ""), f"{rid}.ings[{n}].{f}", 200) for f in ("q", "k", "eq", "note", "grp")}
                          | {"u": i["u"]})
    steps = r.get("steps", [])
    pairs = r.get("pairs", [])
    if not (isinstance(steps, list) and len(steps) <= 100 and isinstance(pairs, list) and len(pairs) <= 20):
        fail(f"{rid}: bad steps or pairs")
    return {"id": rid, "title": text(r.get("title"), f"{rid}.title", 200), "cat": text(r.get("cat"), f"{rid}.cat", 80),
            "margin": margin, "src": text(r.get("src", ""), f"{rid}.src", 200),
            "pairs": [text(p, f"{rid}.pairs", 40) for p in pairs], "notes": text(r.get("notes", ""), f"{rid}.notes", 5000),
            "ings": clean_ings, "steps": [text(s, f"{rid}.steps", 2000) for s in steps]}


def main():
    body = os.environ.get("ISSUE_BODY", "")
    m = re.search(re.escape(START) + r"\s*```json\s*(.*?)\s*```\s*" + re.escape(END), body, re.S)
    if not m:
        fail("I could not find the corrections data in this issue. Please send it again from the Cookie Book page "
             "using the “Send corrections” button, and don't edit the text between the markers.")
    try:
        new = json.loads(m.group(1))
    except ValueError:
        fail("The corrections data in this issue is not valid JSON. If it was pasted, it may have been cut off.")
    if not isinstance(new, dict):
        fail("The corrections data has the wrong shape.")

    path = ROOT / "src" / "corrections.json"
    cur = json.loads(path.read_text()) if path.exists() else {}
    cur.setdefault("recipes", {})
    cur.setdefault("removed", [])
    cur.setdefault("db", {})

    db = {k: check_db_entry(k, d) for k, d in (new.get("db") or {}).items()}
    all_keys = set(BASE_DB) | set(cur["db"]) | set(db)
    recipes = {rid: check_recipe(rid, r, all_keys) for rid, r in (new.get("recipes") or {}).items()}
    removed = new.get("removed") or []
    if not (isinstance(removed, list) and all(isinstance(x, str) and ID_RE.fullmatch(x) for x in removed)):
        fail("removed: expected a list of recipe ids")
    if not (recipes or removed or db):
        fail("There are no changes in this issue.")

    cur["db"].update(db)
    cur["recipes"].update(recipes)
    for rid in removed:
        cur["recipes"].pop(rid, None)
        if rid not in cur["removed"]:
            cur["removed"].append(rid)
    cur["removed"] = [x for x in cur["removed"] if x not in recipes]
    path.write_text(json.dumps(cur, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    print(f"Applied {len(recipes)} recipe(s), {len(removed)} removal(s), {len(db)} ingredient conversion(s).")


main()
