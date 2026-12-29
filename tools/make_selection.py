#!/usr/bin/env python3
"""Écrit selection.json dans un dossier de sélection validée.

Usage : python3 tools/make_selection.py <dossier> <pack> <style>
Le dossier doit être organisé en <Catégorie>/<Emplacement>/<fichier>.mp3.
"""
import json
import os
import sys
from urllib.parse import quote

BASE = "https://yotiitaming.github.io/sfx/"


def main(d, pack, style):
    slots = {}
    for root, _, files in sorted(os.walk(d)):
        for f in sorted(files):
            if f.endswith(".mp3"):
                rel = os.path.relpath(os.path.join(root, f), d).split(os.sep)
                slots.setdefault(rel[0], {})[rel[1]] = BASE + quote("/".join([d.rstrip("/"), *rel]))
    out = {"pack": pack, "style": style, "status": "validated selection",
           "slots": {k: dict(sorted(v.items())) for k, v in sorted(slots.items())}}
    with open(os.path.join(d, "selection.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(sum(len(v) for v in slots.values()), "emplacements")


if __name__ == "__main__":
    main(*sys.argv[1:4])
