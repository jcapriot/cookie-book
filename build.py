#!/usr/bin/env python3
"""Build recipes.md and cookie-book.html from src/recipes.py + src/template.html.

    python3 build.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from recipes import CATEGORY_ORDER, DB, RECIPES  # noqa: E402


def apply_corrections():
    """Layer src/corrections.json (merged from reviewed correction PRs) on top of recipes.py."""
    path = ROOT / "src" / "corrections.json"
    if not path.exists():
        return
    c = json.loads(path.read_text())
    DB.update(c.get("db", {}))
    gone = set(c.get("removed", []))
    RECIPES[:] = [r for r in RECIPES if r["id"] not in gone]
    index = {r["id"]: n for n, r in enumerate(RECIPES)}
    for rid, r in c.get("recipes", {}).items():
        if rid in index:
            RECIPES[index[rid]] = r
        else:
            RECIPES.append(r)
    for r in RECIPES:
        r["pairs"] = [p for p in r.get("pairs", []) if p not in gone]
        if r["cat"] not in CATEGORY_ORDER:
            CATEGORY_ORDER.append(r["cat"])


apply_corrections()


def qty_value(q):
    """Numeric value of a quantity string (upper end of a range)."""
    last = re.split(r"\s*-\s*", q.strip())[-1]
    total = 0.0
    for tok in last.split():
        if "/" in tok:
            a, b = tok.split("/")
            total += float(a) / float(b)
        else:
            total += float(tok)
    return total


UNIT_WORDS = {"cup": "cup", "tbsp": "tbsp", "tsp": "tsp", "pinch": "pinch",
              "stick": "stick", "ml": "ml", "g": "g", "oz": "oz", "lb": "lb"}


def ing_line(i):
    d = DB[i["k"]]
    parts = []
    q = i["q"]
    if q:
        parts.append(q)
        if i["u"] == "each":
            label = d.get("label")
            if label and label[0]:
                parts.append(label[0] if qty_value(q) <= 1 else label[1])
        else:
            w = UNIT_WORDS[i["u"]]
            if qty_value(q) > 1 and w in ("cup", "stick"):
                w += "s"
            if qty_value(q) > 1 and w == "pinch":
                w = "pinches"
            parts.append(w)
    parts.append(d["name"])
    s = " ".join(parts)
    if i["eq"]:
        s += f" ({i['eq']})"
    if i["note"]:
        s += f", {i['note']}"
    return "- " + s


def markdown():
    out = ["# Cookie Recipes", "",
           "Transcribed from the handwritten notebook pages (photos IMG_9982 - IMG_9991). "
           "Anything marked ⚠️ was hard to read or looked inconsistent - worth a second look.",
           "", "The number in each recipe's *Notebook margin* line is the small number written "
           "beside the title in the notebook.", ""]
    by_id = {r["id"]: r for r in RECIPES}
    for cat in CATEGORY_ORDER:
        recs = [r for r in RECIPES if r["cat"] == cat]
        if not recs:
            continue
        out += [f"## {cat}", ""]
        for r in recs:
            out += [f"### {r['title']}", ""]
            meta = []
            if r["margin"] is not None:
                meta.append(f"Notebook margin: {r['margin']}")
            if r["src"]:
                meta.append(f"Photo: {r['src']}")
            if meta:
                out += ["*" + " · ".join(meta) + "*", ""]
            if r["pairs"]:
                out += ["Pairs with: " + ", ".join(by_id[p]["title"] for p in r["pairs"] if p in by_id), ""]
            groups = []
            for i in r["ings"]:
                if i["grp"] not in groups:
                    groups.append(i["grp"])
            for g in groups:
                if g:
                    out += [f"**{g.capitalize()}**", ""]
                out += [ing_line(i) for i in r["ings"] if i["grp"] == g]
                out.append("")
            if r["steps"]:
                out += ["**Steps**", ""]
                out += [f"{n}. {s}" for n, s in enumerate(r["steps"], 1)]
                out.append("")
            if r["notes"]:
                out += [f"> {r['notes']}", ""]
    return "\n".join(out).rstrip() + "\n"


def html():
    data = {"db": DB, "recipes": RECIPES, "categories": CATEGORY_ORDER}
    tpl = (ROOT / "src" / "template.html").read_text()
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return tpl.replace("/*__DATA__*/null", blob)


if __name__ == "__main__":
    (ROOT / "recipes.md").write_text(markdown())
    (ROOT / "cookie-book.html").write_text(html())
    (ROOT / "index.html").write_text(html())
    print(f"{len(RECIPES)} recipes -> recipes.md, cookie-book.html")
