"""Genera il sito dai record di loreseed-workshop/catalog e da site.yml.

Uso, dalla radice del repository:
    python tools/build.py <cartella del catalogo>

Un titolo entra nel sito solo se nel catalogo publication.release_state è
"released" e c'è almeno uno store. "ready" non significa pubblicato.
"""
import sys
from html import escape as e
from pathlib import Path
import yaml

HERE = Path(__file__).parent
ROOT = HERE.parent
URL = "https://loreseed.zotiquestgames.com/"
MODES = {"solo": "Solo", "duet": "Two players", "group": "Group"}
MONTHS = "January February March April May June July August September October November December".split()


def load(catalog):
    site = yaml.safe_load((HERE / "site.yml").read_text("utf-8"))
    titles, missing = [], []
    for f in sorted(catalog.glob("titles/*/*.yml")):
        d = yaml.safe_load(f.read_text("utf-8"))
        stores = d.get("stores") or {}
        state = (d.get("publication") or {}).get("release_state")
        if state != "released" or not stores or d["id"] in site["exclude"]:
            continue
        t = site["titles"].get(d["id"])
        if not t:
            missing.append(d["id"])
            continue
        itch, trader = stores.get("itch") or {}, stores.get("rpgtrader") or {}
        titles.append({**t, "id": d["id"], "title": t.get("title") or itch.get("title") or d["title"],
                       "itch": itch.get("url"), "trader": trader.get("url"),
                       "released": str(d.get("released") or "")})
    if missing:
        sys.exit("Mancano i testi in tools/site.yml per: " + ", ".join(missing))
    return site, titles


def stores(t):
    links = [(t["itch"], "Free on itch.io"), (t["trader"], "RPG Trader")]
    return '<div class="stores">' + "".join(
        f'<a href="{e(u)}" aria-label="{e(t["title"])}: {n}">{n}</a>' for u, n in links if u) + "</div>"


def cover(t, color, lazy=True):
    if (ROOT / f"assets/covers/{t['id']}.jpg").exists():
        load_attr = ' loading="lazy"' if lazy else ""
        return (f'<div class="pack"><img src="assets/covers/{t["id"]}.jpg" width="630" height="500" '
                f'alt="Cover of {e(t["title"])}"{load_attr}></div>')
    return (f'<div class="pack" style="--c:{color}"><b aria-hidden="true">{e(t["title"])}</b>'
            '<svg viewBox="0 0 200 170" aria-hidden="true"><path d="M100 170V96M100 156q-34-2-42-28 34 0 42 28'
            'M100 146q34-2 42-28-34 0-42 28" stroke="#9ed37b" stroke-width="6" fill="#9ed37b"/>'
            '<g fill="#fff"><ellipse cx="100" cy="70" rx="14" ry="42"/><ellipse cx="100" cy="70" rx="14" ry="42" '
            'transform="rotate(60 100 70)"/><ellipse cx="100" cy="70" rx="14" ry="42" transform="rotate(120 100 70)"/>'
            '</g><circle cx="100" cy="70" r="13" fill="#f6b421"/></svg></div>')


def card(t, color):
    meta = ", ".join([MODES[m] for m in t["mode"]] + ([t["lang"]] if t.get("lang") else []))
    lang = ' lang="it"' if t.get("lang") == "Italian" else ""
    return (f'<article class="game" data-mode="{" ".join(t["mode"])}">{cover(t, color)}'
            f'<h3>{e(t["title"])}</h3><p{lang}>{e(t["text"])}</p>'
            + (f"<small>{e(meta)}</small>" if meta else "") + stores(t) + "</article>")


def site_card(s):
    return (f'<article class="site"><a href="{e(s["url"])}"><img src="assets/sites/{s["id"]}.jpg" width="800" height="420" '
            f'alt="" loading="lazy"><h3>{e(s["title"])}</h3></a><p>{e(s["text"])}</p><small>{e(s["kind"])}</small></article>')


def page(name, title, desc, body, robots=""):
    base = '<base href="/">' if name == "404.html" else ""
    html = (HERE / "page.html").read_text("utf-8")
    for k, v in {"BASE": base, "TITLE": title, "DESC": desc, "URL": URL + ("" if name == "index.html" else name),
                 "ROOT": URL, "ROBOTS": robots, "HOME": "" if name == "index.html" else "index.html",
                 "BODY": body}.items():
        html = html.replace(f"%{k}%", v)
    (ROOT / name).write_text(html, "utf-8")


def main():
    site, titles = load(Path(sys.argv[1]))
    colors = {s["id"]: s["color"] for s in site["shelves"]}
    latest = max((t for t in titles if t["released"]), key=lambda t: t["released"])
    y, m, d = latest["released"].split("-")
    shelves = ""
    for s in site["shelves"]:
        cards = "".join(card(t, s["color"]) for t in titles if t["shelf"] == s["id"])
        shelves += f'<section class="shelf"><h3>{e(s["name"])}</h3><div class="grid">{cards}</div></section>\n'
    home = (HERE / "home.html").read_text("utf-8")
    for k, v in {"HERO": (HERE / "hero.svg").read_text("utf-8"), "COUNT": str(len(titles)), "SHELVES": shelves,
                 "SITES": "".join(site_card(s) for s in site["sites"]),
                 "LATEST_COVER": cover(latest, colors[latest["shelf"]], lazy=False),
                 "LATEST_TITLE": e(latest["title"]), "LATEST_TEXT": e(latest["text"]),
                 "LATEST_DATE": f"{int(d)} {MONTHS[int(m) - 1]} {y}", "LATEST_STORES": stores(latest)}.items():
        home = home.replace(f"%{k}%", v)
    desc = ("Free experimental tabletop RPGs, narrative tools and worldbuilding curiosities by Roberto Bisceglie. "
            "Games to play alone or with friends.")
    page("index.html", "Loreseed Workshop: free tabletop roleplaying games", desc, home)
    page("privacy.html", "Privacy | Loreseed Workshop", "How the Loreseed Workshop site handles personal data.",
         (HERE / "privacy.html").read_text("utf-8"))
    page("404.html", "Page not found | Loreseed Workshop", "Page not found.",
         '<section class="band"><div class="in doc"><h1>Nothing grows here</h1>'
         '<p>This page does not exist, or it moved.</p><a class="btn" href="index.html#games">Browse the games</a>'
         "</div></section>", '<meta name="robots" content="noindex">')
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<url><loc>{URL}</loc></url><url><loc>{URL}privacy.html</loc></url></urlset>\n", "utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n", "utf-8")
    drawn = [t["id"] for t in titles if not (ROOT / f"assets/covers/{t['id']}.jpg").exists()]
    print(len(titles), "titoli. Senza copertina:", ", ".join(drawn) or "nessuno")


if __name__ == "__main__":
    main()
