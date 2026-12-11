"""Build the PoE2 1.0 patch-notes site.

Reads ../patchnotes.txt, splits it into sections/entries, merges the ratings and
TL;DRs from annotations.py, downloads icons from poe2wiki.net (cached in
site/img/manifest.json) and writes site/data.js.

    python build/build.py            # build, fetching any icons not yet tried
    python build/build.py --no-fetch # build using only cached icons
    python build/build.py --retry-missing  # re-check icons the wiki lacked before
"""
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
import time
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import annotations as ann  # noqa: E402
import numcolor as nums  # noqa: E402
import ascendancies as asc  # noqa: E402
import fixes  # noqa: E402
import mechicons  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "patchnotes.txt"
SITE = ROOT / "site"
IMG = SITE / "img"
LINES = SRC.read_text(encoding="utf-8").splitlines()

# id, title, nav group, first line, last line, parse mode, icon kind
SECTIONS = [
    ("overview", "Campaign: Acts 5 & 6", "New Content", 2, 15, "para", None),
    ("league", "Conquerors of Wraeclast League", "New Content", 18, 46, "para", None),
    ("platforms", "Platforms & Languages", "New Content", 49, 51, "para", None),
    ("duelist", "New Class: The Duelist", "New Content", 54, 124, "class", "skill"),
    ("shadow", "New Class: The Shadow", "New Content", 127, 203, "class", "skill"),
    ("othernew", "Other New Skills", "New Content", 205, 212, "newlist", "skill"),
    ("player", "Core Mechanics", "Core Mechanics", 1078, 1186, "para", None),
    ("asc", "Ascendancy Changes", "Ascendancies", 1189, 1563, "asc", "skill"),
    ("passive", "Passive Skill Tree", "Passive Tree", 1566, 1638, "para", None),
    ("skill_general", "General Skill Changes", "Skills", 1641, 1707, "para", None),
    ("bow", "Bow Skills", "Skills", 1710, 1744, "named", "skill"),
    ("crossbow", "Crossbow Skills", "Skills", 1747, 1817, "named", "skill"),
    ("elemental", "Elemental Skills", "Skills", 1820, 1854, "named", "skill"),
    ("mace", "Mace Skills", "Skills", 1857, 1893, "named", "skill"),
    ("occult", "Occult Skills", "Skills", 1896, 1930, "named", "skill"),
    ("primal", "Primal Skills", "Skills", 1933, 1963, "named", "skill"),
    ("spear", "Spear Skills", "Skills", 1966, 1996, "named", "skill"),
    ("staff", "Quarterstaff Skills", "Skills", 1999, 2025, "named", "skill"),
    ("kalguur", "Kalguuran Skills", "Skills", 2028, 2038, "named", "skill"),
    ("spirit", "Spirit Skills", "Skills", 2041, 2077, "named", "skill"),
    ("itemskill", "Item Skills", "Skills", 2080, 2086, "named", "skill"),
    ("sup_new", "New Support Gems", "Support Gems", 2089, 2255, "newlist", "support"),
    ("sup_general", "General Support Changes", "Support Gems", 2257, 2263, "para", None),
    ("sup_changes", "Support Gem Changes", "Support Gems", 2265, 2699, "named", "support"),
    ("uq_new", "New Uniques", "Uniques", 215, 349, "newlist", "unique"),
    ("uq_rework", "Reworked Uniques", "Uniques", 351, 715, "unique", "unique"),
    ("uq_rebal", "Rebalanced Uniques", "Uniques", 717, 1059, "unique", "unique"),
    ("uq_misc", "Other Unique Changes", "Uniques", 1061, 1075, "para", None),
    ("items", "Items, Runes & Crafting", "Items & Crafting", 2702, 3210, "para", None),
    ("endgame", "Endgame & Atlas", "Endgame & Leagues", 3213, 3249, "para", None),
    ("leagues", "Past League Mechanics", "Endgame & Leagues", 3252, 3270, "para", None),
    ("monsters", "Monsters", "Endgame & Leagues", 3273, 3281, "para", None),
    ("quest", "Quests", "Endgame & Leagues", 3284, 3290, "para", None),
    ("ui", "User Interface", "UI & QoL", 3293, 3357, "para", None),
    ("general", "General Improvements", "UI & QoL", 3373, 3405, "para", None),
    ("mtx", "Microtransactions", "UI & QoL", 3360, 3370, "para", None),
    ("bugs", "Bug Fixes", "Bug Fixes", 3408, 3793, "bugs", None),
]

ASC_HEADERS = {
    "Warbringer", "Smith of Kitava", "Titan", "Oracle", "Tactician", "Witch Hunter",
    "Gemling Legionnaire", "Deadeye", "Pathfinder", "Spirit Walker", "Ritualist",
    "Blood Mage", "Infernalist", "Lich", "Abyssal Lich", "Disciple of Varashta",
    "Acolyte of Chayula", "Martial Artist", "Invoker", "Stormweaver",
}

NAME_RE = re.compile(r"^([A-Z][A-Za-z0-9'’ ,\-\.()&!]{0,50}?):\s+(.*)$")
NEW_RE = re.compile(
    r"^New (?:(Lineage) )?(?:[A-Za-z]+ )?(?:[A-Za-z]+ )?(Skill|Support|Unique item)\s*:\s*(.+?)\.?\s*$"
)
UNIQUE_RE = re.compile(r"^(?:Reworked|Rebalanced|New) [Uu]nique [Ii]tem:?\s*(.+?)\.?\s*$")
SKIP_NAMES = {"New Skill", "Grants Skill"}


def make(sec, line, name=None, text=None, group=None):
    return {
        "id": f"{sec}-{line}",
        "line": line,
        "name": name,
        "text": [text if text is not None else LINES[line - 1].strip()],
        "group": group,
    }


def parse(sec):
    sid, _title, _nav, start, end, mode, _kind = sec
    entries, cur, group = [], None, None
    by_name = {}
    for ln in range(start, end + 1):
        raw = LINES[ln - 1].strip()
        if not raw:
            continue
        if mode == "asc" and raw in ASC_HEADERS:
            group = raw
            continue
        if mode == "bugs" and raw.startswith("Bug Fixes"):
            group = raw.split("—")[-1].strip()
            continue
        if mode in ("newlist", "class"):
            m = NEW_RE.match(raw)
            if m:
                lineage, kind, name = m.groups()
                e = make(sid, ln, name.split(",")[0].strip(), raw, group or (("Lineage " if lineage else "") + kind + "s"))
                e["new"] = True
                entries.append(e)
                continue
            if mode == "newlist":
                continue  # section intro text such as the Uniques blurb
        if mode == "unique":
            m = UNIQUE_RE.match(raw)
            if m:
                cur = make(sid, ln, m.group(1).strip(), raw)
                cur["text"] = []
                entries.append(cur)
            elif cur:
                cur["text"].append(raw)
            continue
        if mode in ("named", "asc"):
            m = NAME_RE.match(raw)
            if m and re.search(r": \d+ Mana at gem level", raw):
                m = None  # a line in a list of mana costs, not a change to that skill
            if m and m.group(1) not in SKIP_NAMES:
                name = m.group(1).strip()
                key = (group, name)
                if key in by_name:
                    by_name[key]["text"].append(raw)
                    continue
                e = make(sid, ln, name, raw, group)
                by_name[key] = e
                entries.append(e)
                continue
        entries.append(make(sid, ln, None, raw, group))
    return entries


def apply_annotations(sid, entries, kind):
    notes = ann.A.get(sid, {})
    used = set()
    by_line = {e["line"]: e for e in entries}
    drop = set()
    for e in entries:
        key = e["name"] if e["name"] in notes else e["line"]
        if key not in notes:
            e["r"] = "new" if e.get("new") else ""
            e["tile"] = bool(e.get("new"))
            e["unrated"] = not e.get("new")
            continue
        used.add(key)
        spec = notes[key]
        if isinstance(spec, str):
            spec = (spec,)
        e["r"] = spec[0]
        strs = [s for s in spec[1:] if isinstance(s, str)]
        for s in spec[1:]:
            if isinstance(s, list):
                for ml in s:
                    if ml in by_line:
                        e["text"].extend(by_line[ml]["text"])
                        drop.add(ml)
                    else:
                        print(f"  !! {sid}: merge line {ml} not found")
            if isinstance(s, dict):
                e.update(s)
        if len(strs) == 2:
            e["title"], e["s"] = strs
        elif len(strs) == 1:
            if e["name"]:
                e["s"] = strs[0]
            else:
                e["title"] = strs[0]
        if e["r"] == "skip":
            drop.add(e["line"])
    for k in notes:
        if k not in used:
            print(f"  !! {sid}: annotation '{k}' matched nothing")
    out = [e for e in entries if e["line"] not in drop]
    for e in out:
        e["kind"] = kind if e["name"] else None
    return out


# ---------------------------------------------------------------- images
def wiki_url(filename):
    key = filename.replace(" ", "_")
    h = hashlib.md5(key.encode("utf-8")).hexdigest()
    return f"https://www.poe2wiki.net/images/{h[0]}/{h[:2]}/{urllib.parse.quote(key)}"


def candidates(name, kind, extra=None):
    names = [n for n in ([extra] if extra else []) + [name] if n]
    out = []
    for n in names:
        base = re.split(r",| and ", n)[0].strip()
        base = re.sub(r"\s+Support$", "", base)
        root = re.sub(r"\s+(I|II|III|IV)$", "", base)
        variants = [base, root + " I", root] if kind == "support" else [base]
        for v in variants:
            if kind == "unique":
                out.append(f"{v} inventory icon.png")
            elif kind == "support":
                out.append(f"{v} inventory icon.png")
            else:
                out += [f"{v} skill icon.png", f"{v} inventory icon.png"]
    return list(dict.fromkeys(out))


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


class RateLimited(Exception):
    pass


def fetch_icon(job):
    """Try each candidate filename once, politely. Raises RateLimited if the
    wiki keeps answering 429 so the caller can stop without caching a miss."""
    key, cands = job
    for fn in cands:
        for attempt in range(6):
            time.sleep(1.2)
            try:
                req = urllib.request.Request(wiki_url(fn), headers={"User-Agent": "Mozilla/5.0 (static patch-notes builder)"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    if r.headers.get("Content-Type", "").startswith("image/"):
                        out = IMG / (slug(key) + ".png")
                        out.write_bytes(r.read())
                        return key, {"file": "img/" + out.name, "src": fn}
                break  # served a page, not an image: file doesn't exist
            except urllib.error.HTTPError as e:
                if e.code != 429:
                    break
                wait = int(e.headers.get("Retry-After") or 0) or 60 * (attempt + 1)
                print(f"  429 on {fn}, waiting {wait}s")
                time.sleep(wait)
            except Exception:
                break
        else:
            raise RateLimited(key)
    return key, None


def poe2db_slugs(name, kind):
    base = re.split(r",| and ", name)[0].strip()
    base = re.sub(r"\s+Support$", "", base)
    s = base.replace("'", "").replace("’", "").replace(" ", "_")
    out = [s]
    if kind == "support":
        root = re.sub(r"_(I|II|III|IV)$", "", s)
        out += [s + "_Support", root, root + "_Support"]
    return list(dict.fromkeys(out))


def fetch_poe2db(key):
    """key is 'kind:Name'. Returns {'file','src','page'} or None. One request every ~0.7s."""
    kind, name = key.split(":", 1)
    ua = {"User-Agent": "Mozilla/5.0 (static patch-notes builder)"}
    for slug in poe2db_slugs(name, kind):
        page = "https://poe2db.tw/us/" + urllib.parse.quote(slug)
        time.sleep(0.7)
        try:
            with urllib.request.urlopen(urllib.request.Request(page, headers=ua), timeout=25) as r:
                html = r.read().decode("utf-8", "ignore")
        except Exception:
            continue
        i = html.find('class="itemboximage"')
        m = re.search(r'<img[^>]*?src="([^"]+)"', html[i:i + 800]) if i != -1 else None
        if not m:
            continue
        src = m.group(1).replace("&amp;", "&")
        try:
            time.sleep(0.3)
            with urllib.request.urlopen(urllib.request.Request(src, headers=ua), timeout=25) as r:
                ctype = r.headers.get("Content-Type", "")
                if not ctype.startswith("image/"):
                    continue
                ext = {"image/webp": ".webp", "image/png": ".png", "image/jpeg": ".jpg"}.get(ctype.split(";")[0], ".png")
                out = IMG / (slug_name(key) + ext)
                out.write_bytes(r.read())
                return {"file": "img/" + out.name, "src": src, "page": page}
        except Exception:
            continue
    return None


def slug_name(key):
    return "db-" + slug(key)


def main():
    fetch = "--no-fetch" not in sys.argv
    IMG.mkdir(parents=True, exist_ok=True)
    manifest_path = IMG / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    if "--retry-missing" in sys.argv:  # look again for icons the wiki didn't have last time
        manifest = {k: v for k, v in manifest.items() if v}

    sections = []
    used_fixes = set()
    for sec in SECTIONS:
        sid, title, nav, *_rest, kind = sec
        entries = apply_annotations(sid, parse(sec), kind)
        for e in entries:  # fuller summaries that keep every number from the notes
            fx = fixes.FIX.get((sid, e.get("name") or "")) or fixes.FIX.get((sid, e.get("title") or ""))
            if fx:
                e["s"] = fx
                used_fixes.add((sid, e.get("name") if (sid, e.get("name")) in fixes.FIX else e.get("title")))
        for e in entries:  # attach transcribed ascendancy trees
            a = asc.ASC.get((sid, e["line"]))
            if a:
                a = dict(a)
                a["images"] = [f"img/asc/{n}" for n in a["images"] if (IMG / "asc" / f"{n}.jpg").exists()]
                e["asc"], e["s"] = a, a["tldr"]
        sections.append({"id": sid, "title": title, "nav": nav, "intro": ann.INTRO.get(sid, ""), "entries": entries})

    # icons for core-mechanics entries (downloaded once into site/img/mech-*.webp)
    for s in sections:
        for e in s["entries"]:
            key = mechicons.USE.get((s["id"], e["line"]))
            if not key:
                continue
            url = mechicons.ICONS[key]
            if url.startswith("wiki:"):
                url = wiki_url(url[5:])
            out = IMG / f"mech-{key}{Path(url).suffix}"
            if not out.exists() and fetch:
                try:
                    time.sleep(0.4)
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (static patch-notes builder)"})
                    with urllib.request.urlopen(req, timeout=20) as r:
                        out.write_bytes(r.read())
                except Exception as ex:
                    print(f"  !! mech icon {key}: {ex}")
            if out.exists():
                e["mechimg"] = "img/" + out.name

    for k in fixes.FIX:
        if k not in used_fixes:
            print(f"  !! fix {k} matched nothing")

    jobs = {}
    for s in sections:
        for e in s["entries"]:
            if e.get("kind") and e.get("name") and not e.get("noimg"):
                k = f'{e["kind"]}:{e.get("imgname") or e["name"]}'
                e["imgkey"] = k
                if k not in manifest:
                    jobs[k] = candidates(e.get("imgname") or e["name"], e["kind"], e.get("oldname"))
    if fetch and jobs:
        print(f"fetching {len(jobs)} icons (one at a time)...")
        try:
            for i, job in enumerate(jobs.items(), 1):
                k, v = fetch_icon(job)
                manifest[k] = v
                if i % 25 == 0:
                    manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True))
                    print(f"  {i}/{len(jobs)}  found so far: {sum(1 for x in manifest.values() if x)}")
        except RateLimited as e:
            print(f"  still rate-limited at {e}; stopping. Re-run later to continue.")
        manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True))

    # second source: poe2db.tw, for icons the wiki doesn't have (new 1.0 content) and ascendancy skills
    db_path = IMG / "manifest-poe2db.json"
    db = json.loads(db_path.read_text()) if db_path.exists() else {}
    asc_skills = [sk for s in sections for e in s["entries"] if e.get("asc")
                  for n in e["asc"]["nodes"] for sk in n.get("skills", [])]
    wanted = {e["imgkey"] for s in sections for e in s["entries"] if e.get("imgkey") and not manifest.get(e["imgkey"])}
    wanted |= {f"skill:{sk['name']}" for sk in asc_skills}
    db_jobs = sorted(k for k in wanted if k not in db)
    if fetch and db_jobs:
        print(f"poe2db: looking up {len(db_jobs)} icons...")
        for i, k in enumerate(db_jobs, 1):
            db[k] = fetch_poe2db(k)
            if i % 25 == 0:
                db_path.write_text(json.dumps(db, indent=1, sort_keys=True))
                print(f"  {i}/{len(db_jobs)}  found so far: {sum(1 for x in db.values() if x)}")
        db_path.write_text(json.dumps(db, indent=1, sort_keys=True))
    for sk in asc_skills:
        hit = db.get(f"skill:{sk['name']}")
        if hit:
            sk["img"], sk["link"] = hit["file"], hit["page"]

    for s in sections:
        for e in s["entries"]:
            k = e.pop("imgkey", None)
            if k and manifest.get(k):
                e["img"] = manifest[k]["file"]
                e["wiki"] = "https://www.poe2wiki.net/wiki/" + urllib.parse.quote(manifest[k]["src"].split(" skill icon")[0].split(" inventory icon")[0].replace(" ", "_"))
            elif k and db.get(k):
                e["img"], e["wiki"], e["wikiname"] = db[k]["file"], db[k]["page"], "poe2db"
            elif e.get("name") and e.get("kind"):
                e["wiki"] = "https://www.poe2wiki.net/wiki/" + urllib.parse.quote(e["name"].replace(" ", "_"))
            if e.get("mechimg"):
                e["img"], e["kind"] = e.pop("mechimg"), "mech"
            for f in ("new", "noimg", "imgname", "oldname"):
                e.pop(f, None)

    # colour the numbers: summaries, TL;DR, and the verbatim one-line rows
    for s in sections:
        for e in s["entries"]:
            if e.get("s"):
                e["s"] = nums.colorize(e["s"], e["r"])
                if not e.get("asc"):  # one change per line, like item mods
                    e["s"] = nums.one_per_line(e["s"])
            elif not e.get("title") and not e.get("tile") and e["r"] in nums.AUTO and e["r"] != "":
                paras = list(e["text"])
                if e.get("name") and paras[0].startswith(e["name"] + ":"):
                    paras[0] = paras[0][len(e["name"]) + 1:].strip()
                    e["rowname"] = True
                e["rh"] = [nums.colorize_plain(p, e["r"]) for p in paras]
            for node in (e.get("asc") or {}).get("nodes", []):
                node["s"] = nums.one_per_line(node["s"])
    tldr =[[r, nums.colorize(t, r)] for r, t in ann.TLDR]

    data = {"tldr": tldr, "sections": sections}
    (SITE / "data.js").write_text("window.PATCH = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")

    n = sum(len(s["entries"]) for s in sections)
    got = sum(1 for v in manifest.values() if v)
    print(f"wrote site/data.js: {len(sections)} sections, {n} entries, icons {got}/{len(manifest)}")
    for s in sections:
        unrated = [e for e in s["entries"] if e.pop("unrated", False) and e.get("name")]
        if unrated:
            print(f"  .. {s['id']}: unrated named → {[e['name'] for e in unrated][:12]}")


if __name__ == "__main__":
    main()
