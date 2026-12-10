"""Colour the numbers in summaries by what the change means.

Output classes:  n up  (good / buffed value)   n dn  (bad / nerfed value)
                 n ch  (changed, neither)       n old (the previous value)

Automatic rules, applied to text outside tags:
  * a number before "→" (also "X/s →", "X total →", "X more →", "A to B →"),
    after "from" / "instead of", or inside "(was …)" / "(previously …)" is the old value
  * any other number takes the entry's verdict: ++/+ green, --/- red, ~/neutral yellow
  * numbers that are just context ("gem 20", "Act 2", "level 16") stay plain
Explicit markup in annotation strings wins: {g:…} {r:…} {y:…} {o:…} {n:…}
(green, red, yellow, old, no colour). Markup content is not auto-coloured.
"""
import html as htmlmod
import re

_N = r"[+\-−]?\d+(?:,\d{3})*(?:\.\d+)?"
NUM = re.compile(rf"(?<![\w.])(?:×\s?)?{_N}(?:\s?[–-]\s?{_N})?(?:%|s\b|m\b|×)?(?!\w)")
CONTEXT = re.compile(
    r"(?:\b(?:gem|gems|Gem|Act|Acts|level|levels|Level)\s+"
    r"|\b(?:gem|level)s?\s+\d+(?:\s*(?:/|,|to|and|-|–)\s*\d+)*\s*(?:/|to|and|-|–)\s*)$"
)
OLD_AFTER = re.compile(
    r"^(?:/s|\s+total|\s+more)?\s*(?:→|->)"
    rf"|^\s*to\s*{_N}%?\s*(?:→|->)"
)
OLD_BEFORE = re.compile(r"(?:\bfrom\s+(?:about\s+)?|\binstead of\s+)$")
MARK = re.compile(r"\{([gryon]):(.*?)\}")
CLS = {"g": "up", "r": "dn", "y": "ch", "o": "old"}
AUTO = {"++": "up", "+": "up", "--": "dn", "-": "dn", "~": "ch", "": "ch"}


def _is_old(seg, m):
    if OLD_AFTER.match(seg[m.end():m.end() + 24]) or OLD_BEFORE.search(seg[max(0, m.start() - 20):m.start()]):
        return True
    lp = seg.rfind("(", 0, m.start())
    if lp != -1 and ")" not in seg[lp:m.start()]:
        if seg[lp:m.start()].lower().startswith(("(was", "(were", "(previously", "(from")):
            return True
    return False


def _auto(seg, cls):
    out, last = [], 0
    for m in NUM.finditer(seg):
        if CONTEXT.search(seg[max(0, m.start() - 30):m.start()]):
            continue
        out.append(seg[last:m.start()])
        c = "old" if _is_old(seg, m) else cls
        out.append(f'<span class="n {c}">{m.group(0)}</span>')
        last = m.end()
    out.append(seg[last:])
    return "".join(out)


def colorize(text, rating):
    """text may contain simple HTML tags; returns HTML."""
    if not text:
        return text
    cls = AUTO.get(rating)  # None for new / removed: only explicit markup is coloured
    keep = []

    def stash(m):
        k, body = m.groups()
        keep.append(f'<span class="n {CLS[k]}">{body}</span>' if k in CLS else body)
        return f"\x00{len(keep) - 1}\x00"

    text = MARK.sub(stash, text)
    parts = re.split(r"(<[^>]+>|\x00\d+\x00)", text)
    res = "".join(p if (not p or p[0] in "<\x00" or not cls) else _auto(p, cls) for p in parts)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], res)


def colorize_plain(text, rating):
    """For verbatim patch-note text: escape first, then colour."""
    return colorize(htmlmod.escape(text, quote=False), rating)


_SPLIT = re.compile(r"(?<=[.!?])(?:</[a-z]+>)?\s+(?=(?:<[^>]+>)*[A-Z0-9+\-−(“'\"])")


def one_per_line(html_text):
    """Split a multi-sentence summary into one line per change (like item mods).
    Splits after sentence-ending punctuation, never after 'e.g.' / 'i.e.'."""
    if not html_text:
        return html_text
    parts, last = [], 0
    for m in _SPLIT.finditer(html_text):
        head = html_text[last:m.start()]
        if re.search(r"\b(?:e\.g|i\.e|vs)\.(?:</[a-z]+>)?$", head):
            continue
        # keep any closing tag that sits between the period and the space with the sentence
        close = re.match(r"(</[a-z]+>)?", html_text[m.start():]).group(0)
        parts.append(head + close)
        last = m.end()
    parts.append(html_text[last:])
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) < 2:
        return html_text
    return "".join(f'<span class="ml">{p}</span>' for p in parts)
