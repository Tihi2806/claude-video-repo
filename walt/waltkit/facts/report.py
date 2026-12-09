"""waltkit.facts.report: what is made from an episode's figures and sources besides the screen. Split from the core (waltkit.facts) in the
Phase 3a fixes (fix 3): no part imports this module, so a change here asks for no render.
  description(F)        the Sources block of the YouTube description
  due(F, day, days)     the list for the scheduled number check (walt facts <ep> --due: exit 1 when a date is past, near or missing)
  numbers(F, text)      money and percentages in a text that no figure explains (walt check, walt facts --show)
  screen(F)             what the build remembers of the figures and sources for events and render: what can reach the screen
  table(F), load(where), main   walt facts
usage: walt facts <episode|folder> [--description] [--due YYYY-MM-DD] [--days N] [--json] [--show <part> ...]"""
import datetime, json, os, re, sys
from . import _date

NUM = re.compile(r"\$(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)([KkMm]?)|(\d+(?:\.\d+)?)%")      # $1,232 · $76.38 · $60K · 6.2%
def span(dates):
    """Dec 3–6, 2026 · Nov 28 – Dec 6, 2026 · Dec 31, 2026 – Jan 2, 2027 · Dec 3, 2026"""
    a, b = min(dates), max(dates); m = lambda d: d.strftime("%b")
    if a == b: return f"{m(a)} {a.day}, {a.year}"
    if a.year != b.year: return f"{m(a)} {a.day}, {a.year} – {m(b)} {b.day}, {b.year}"
    if a.month != b.month: return f"{m(a)} {a.day} – {m(b)} {b.day}, {b.year}"
    return f"{m(a)} {a.day}–{b.day}, {a.year}"
def depends(F, name):
    """figures computed from this one, directly or not"""
    out, todo = [], [name]
    while todo:
        n = todo.pop()
        for k in F.order:
            if F.fig[k].expr and n in F.names(F.fig[k].expr) and k not in out: out.append(k); todo.append(k)
    return [k for k in F.order if k in out]
def from_source(F, sid): return [k for k in F.order if F.fig[k].source == sid]
def description(F, ids=None):
    """the Sources block of the YouTube description; sources with the same "group" share one bullet"""
    ss = [F.sources[i] for i in ids] if ids else [s for s in F.sources.values() if s.d.get("description", True)]
    lines, groups = [], {}
    for s in ss:
        g = s.d.get("group")
        if g and g in groups: lines[groups[g]] += " · " + s.text(); continue
        if g: groups[g] = len(lines)
        lines.append(s.text())
    return f"Sources (each opened {span([s.opened_on for s in ss])})\n" + "\n".join("• " + l for l in lines)
def due(F, today=None, days=30):
    """the list for the scheduled number check: every source with the date of its next look, its state on `today`, what it backs.
    A source with expires.never is not on it; a date that is missing or not a date is "date unknown: check" (F.done() stops on it first)."""
    today = _date(today) if isinstance(today, str) else (today or datetime.date.today()); rows = []
    for s in F.sources.values():
        if not s.expires or s.expires.get("never") is not None: continue
        try: on = _date(s.expires.get("on"))
        except (TypeError, ValueError): on = None
        figs = from_source(F, s.id); dep = sorted({d for f in figs for d in depends(F, f)}, key=F.order.index)
        state = "date unknown: check" if on is None else ("expired" if on <= today else ("due soon" if (on - today).days <= days else "ok"))
        rows.append({"source": s.id, "state": state, "on": s.expires.get("on"), "when": s.expires.get("when", ""), "check": s.expires.get("check", ""),
                     "url": s.d.get("url", ""), "opened": s.d["opened"], "figures": {f: F[f] for f in figs}, "changes": dep})
    order = {"expired": 0, "due soon": 1, "date unknown: check": 2, "ok": 3}; return sorted(rows, key=lambda r: order[r["state"]])
def numbers(F, text):
    """money and percentages in a text that no figure explains (exact value or a declared round figure); [] = all explained"""
    cash = [x for f in F.fig.values() if f.fmt != "%" for x in [f.value] + [v for _, v in f.said]]
    rate = [x for f in F.fig.values() if f.fmt == "%" for x in [f.value] + [v for _, v in f.said]]
    out = []
    for m in NUM.finditer(text):
        if m.group(1):                                                     # $1,232 · $76.38 · $60K (a round figure must be declared with say)
            v = float(m.group(1).replace(",", "")) * {"": 1, "k": 1e3, "m": 1e6}[m.group(2).lower()]; ok = any(abs(v - y) < 0.005 for y in cash)
        else: v = float(m.group(3)) / 100; ok = any(abs(v - y) < 5e-7 for y in rate)
        if not ok: out.append(m.group(0))
    return out
def table(F):
    rows = []
    for k in F.order:
        f = F.fig[k]; how = {"source": f.source, "example": "example", "const": "", "calc": f.expr}[f.kind]
        rows.append(f"  {k:<14} {F.text(k):>12}  {f.kind:<7} {how}" + (f"   say {', '.join(str(v) for _, v in f.said)}" if f.said else ""))
    return "\n".join(rows)

def screen(F):
    """what the build remembers of an episode's figures and sources for every part's events and render (Phase 3a fix 3): what can reach the
    screen, not the files. Figures: value, format, source, expression (a chip shows it), the round figures said (F.say). Sources: the chip
    name (tag, else org) and the receipt line (line, else org). Not here: opened, expires, what, cite, url, group (the description and the
    scheduled check), so writing them asks for no render."""
    return {"figures": {k: [F[k], f.fmt, f.source, f.expr, [list(x) for x in f.said]] for k, f in ((k, F.fig[k]) for k in F.order)},
            "sources": {i: [s.chip, s.receipt] for i, s in F.sources.items()}}

def load(where):
    """an episode name (episodes/<ep>) or a folder with figures.py (and sources.json)"""
    import importlib.util
    from .. import paths
    d = where if os.path.isdir(where) else os.path.join(paths.EPISODES, where)
    p = os.path.join(d, "figures.py")
    if not os.path.exists(p): raise SystemExit(f"no figures.py in {d}")
    spec = importlib.util.spec_from_file_location("_figures", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.F

def main(a):
    if not a: print(__doc__); return 0
    F = load(a[0]); js = "--json" in a
    if "--description" in a: print(description(F)); return 0
    if "--due" in a:
        day = a[a.index("--due") + 1]; days = int(a[a.index("--days") + 1]) if "--days" in a else 30; rows = due(F, day, days)
        code = 1 if any(r["state"] in ("expired", "due soon", "date unknown: check") for r in rows) else 0
        if js: print(json.dumps(rows, indent=1, ensure_ascii=False)); return code
        for r in rows:
            print(f"[{r['state']}] {r['source']}: {r['when'] or r['on']}" + (f" (on {r['on']})" if r["on"] else ""))
            print(f"    check: {r['check']}" + (f" · {r['url']}" if r["url"] else "") + f" · opened {r['opened']}")
            print(f"    figures: {', '.join(f'{k} = {F.text(k)}' for k in r['figures']) or '-'}" + (f" · changes with them: {', '.join(r['changes'])}" if r["changes"] else ""))
        return code
    if "--show" in a:
        from .. import paths; ep = a[0]; bad = 0
        for part in a[a.index("--show") + 1:]:
            for c in json.load(open(os.path.join(paths.EPISODES, ep, part, "script.json")))["cues"]:
                miss = numbers(F, c.get("show", c["text"]))
                if miss: bad += len(miss); print(f"  {part} {c['id']}: {', '.join(miss)} not a figure")
        print("all numbers on screen are figures" if not bad else f"{bad} numbers on screen are not figures"); return 1 if bad else 0
    print(table(F)); print(f"{len(F.order)} figures · {len(F.sources)} sources"); return 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))