#!/usr/bin/env python3
"""Génère un index.html dans chaque dossier de sons/ et un manifest.json à la racine.

Usage : python3 tools/build_index.py   (depuis la racine du dépôt)
"""
import html
import json
import os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONS = os.path.join(ROOT, "sons")
BASE = "https://yotiitaming.github.io/sfx/"
AUDIO = (".mp3", ".wav", ".ogg")

CSS = """
:root{--bg:#fafaf9;--fg:#1c1917;--muted:#78716c;--line:#e7e5e4;--card:#fff;--accent:#2563eb}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#161514;--fg:#f5f5f4;--muted:#a8a29e;--line:#2e2c2a;--card:#1f1d1c;--accent:#60a5fa}}
:root[data-theme="dark"]{--bg:#161514;--fg:#f5f5f4;--muted:#a8a29e;--line:#2e2c2a;--card:#1f1d1c;--accent:#60a5fa}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,sans-serif}
main{max-width:860px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:20px;margin:0 0 4px;word-break:break-word}
.crumbs{color:var(--muted);font-size:13px;margin-bottom:20px;word-break:break-word}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
h2{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);margin:24px 0 8px}
ul{list-style:none;margin:0;padding:0;border:1px solid var(--line);border-radius:10px;background:var(--card)}
li{padding:10px 14px;border-top:1px solid var(--line)}li:first-child{border-top:0}
.dir a{font-weight:600}.count{color:var(--muted);font-size:13px;margin-left:6px}
.file .name{font-weight:600;word-break:break-all}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:6px}
audio{height:34px;max-width:100%}
.url{font:12px ui-monospace,monospace;color:var(--muted);word-break:break-all;margin-top:4px}
button{font:inherit;font-size:12px;padding:4px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);cursor:pointer}
"""

JS = """
document.addEventListener('click',e=>{const b=e.target.closest('button[data-url]');if(!b)return;
navigator.clipboard.writeText(b.dataset.url).then(()=>{const t=b.textContent;b.textContent='Copié';setTimeout(()=>b.textContent=t,1200)});});
document.addEventListener('play',e=>{document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()})},true);
"""


def count_audio(path):
    return sum(1 for _, _, fs in os.walk(path) for f in fs if f.lower().endswith(AUDIO))


def rel_url(rel):
    return BASE + quote(rel.replace(os.sep, "/"))


def page(rel_dir, dirs, files):
    parts = [p for p in rel_dir.split("/") if p]
    crumbs, acc = [], ""
    depth = len(parts)
    crumbs.append(f'<a href="{"../" * depth or "./"}">sfx</a>')
    for i, p in enumerate(parts):
        up = "../" * (depth - i - 1) or "./"
        crumbs.append(f'<a href="{up}">{html.escape(p)}</a>')
    title = parts[-1] if parts else "sfx"
    out = [f'<!doctype html><html lang="fr"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>',
           f'<h1>{html.escape(title)}</h1><div class="crumbs">{" / ".join(crumbs)}'
           f' · <a href="{"../" * depth}manifest.json">manifest.json</a></div>']
    if dirs:
        out.append("<h2>Dossiers</h2><ul>")
        for d, n in dirs:
            out.append(f'<li class="dir"><a href="{quote(d)}/">{html.escape(d)}/</a>'
                       f'<span class="count">{n} son{"s" if n > 1 else ""}</span></li>')
        out.append("</ul>")
    if files:
        out.append("<h2>Fichiers</h2><ul>")
        for f, url in files:
            if f.lower().endswith(AUDIO):
                out.append(f'<li class="file"><div class="name">{html.escape(f)}</div><div class="row">'
                           f'<audio controls preload="none" src="{quote(f)}"></audio>'
                           f'<button data-url="{html.escape(url)}">Copier le lien</button></div>'
                           f'<div class="url">{html.escape(url)}</div></li>')
            else:
                out.append(f'<li class="file"><a class="name" href="{quote(f)}">{html.escape(f)}</a></li>')
        out.append("</ul>")
    out.append(f"</main><script>{JS}</script></body></html>")
    return "\n".join(out)


def tree(path, rel):
    node = {"name": os.path.basename(path) or "sfx", "path": rel + "/" if rel else "",
            "index": rel_url(rel + "/" if rel else ""), "folders": [], "files": []}
    entries = sorted(os.listdir(path))
    dirs = [e for e in entries if os.path.isdir(os.path.join(path, e)) and not e.startswith(".")]
    files = [e for e in entries if os.path.isfile(os.path.join(path, e))
             and e != "index.html" and not e.startswith(".")]
    for d in dirs:
        node["folders"].append(tree(os.path.join(path, d), f"{rel}/{d}" if rel else d))
    file_rows = []
    for f in files:
        r = f"{rel}/{f}" if rel else f
        file_rows.append((f, rel_url(r)))
        if f.lower().endswith(AUDIO):
            node["files"].append({"name": f, "path": r, "url": rel_url(r)})
    with open(os.path.join(path, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page(rel, [(d, count_audio(os.path.join(path, d))) for d in dirs], file_rows))
    return node


def main():
    t = tree(SONS, "sons")
    flat = []

    def walk(n):
        flat.extend(n["files"])
        for c in n["folders"]:
            walk(c)
    walk(t)
    manifest = {
        "description": "Index de tous les sons du dépôt yotiitaming/sfx. Chaque 'url' est directement lisible.",
        "base_url": BASE,
        "count": len(flat),
        "tree": t,
        "files": [f["url"] for f in flat],
    }
    with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    # Page d'accueil : redirige vers sons/
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=sons/">'
                 '<title>sfx</title><a href="sons/">sons/</a>')
    open(os.path.join(ROOT, ".nojekyll"), "w").close()
    print(f"{len(flat)} sons indexés")


if __name__ == "__main__":
    main()
