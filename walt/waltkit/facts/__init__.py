"""waltkit.facts (Phase 3a): an episode's numbers and where each one comes from, in one place.
  episodes/<ep>/sources.json   every source: what it backs, how it is named (cite: description, tag: chip, line: receipt), url, opened, expires
  episodes/<ep>/figures.py     every figure: F = Figures(__file__); F.src / F.example / F.const / F.calc / F.same / F.say; F.done()
From them come the chip "exact: ..." (F.exact, F.cite), a receipt line (F.item), the Sources block of the YouTube description (F.description)
and the list for the scheduled number check (F.due). A part reads them with `from episodes.<ep>.figures import F`; both files sit in the
episode folder, so build counts them as inputs of every part's events and render.
Expressions are written as on screen: × ÷ − + ( ), names of figures, plain numbers ("52", "0.10", "5%"). A name may carry its own number
of decimals for one mention: gross:.2 -> $1,232.00. Formats: "$" money (cents only when there are cents), "%" (0.062 -> 6.2%), "n" (7,800).
usage: walt facts <episode|folder> [--description] [--due YYYY-MM-DD] [--days N] [--json] [--show <part> ...]"""
import datetime, json, math, os, re, sys

MINUS = "−"
_TOK = re.compile(r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)(?::\.(?P<nd>\d))?|(?P<num>\d+(?:\.\d+)?)(?P<pct>%)?|(?P<op>[×÷−+*/()\-])|(?P<sp>\s+)")
_PY = {"×": "*", "÷": "/", "−": "-", "+": "+", "*": "*", "/": "/", "(": "(", ")": ")", "-": "-"}

NUM = re.compile(r"\$(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)([KkMm]?)|(\d+(?:\.\d+)?)%")      # $1,232 · $76.38 · $60K · 6.2%
def money(v, nd=None, sign=""):
    """$1,232 · $76.38 · nd=2: $1,232.00 · sign "−": −$61.60 (never on zero: $0.00)"""
    nd = (0 if abs(v - round(v)) < 1e-9 else 2) if nd is None else nd; s = f"${abs(v):,.{nd}f}"
    return MINUS + s if (v < 0 or sign == MINUS) and round(abs(v), nd) != 0 else s
def pct(v, nd=None):
    s = f"{v * 100:.{nd}f}" if nd is not None else f"{v * 100:.4f}".rstrip("0").rstrip("."); return s + "%"
def num(v, nd=None):
    nd = (0 if abs(v - round(v)) < 1e-9 else 2) if nd is None else nd; return f"{v:,.{nd}f}"
FMT = {"$": money, "%": pct, "n": num}
def fmt(v, kind, nd=None): return FMT[kind](v, nd)
def _date(s): return datetime.date.fromisoformat(s) if s else None
def span(dates):
    """Dec 3–6, 2026 · Nov 28 – Dec 6, 2026 · Dec 31, 2026 – Jan 2, 2027 · Dec 3, 2026"""
    a, b = min(dates), max(dates); m = lambda d: d.strftime("%b")
    if a == b: return f"{m(a)} {a.day}, {a.year}"
    if a.year != b.year: return f"{m(a)} {a.day}, {a.year} – {m(b)} {b.day}, {b.year}"
    if a.month != b.month: return f"{m(a)} {a.day} – {m(b)} {b.day}, {b.year}"
    return f"{m(a)} {a.day}–{b.day}, {a.year}"

class Source:
    FIELDS = ("id", "org", "what", "cite", "opened")
    def __init__(self, d):
        miss = [k for k in self.FIELDS if not d.get(k)]
        if miss: raise ValueError(f"source {d.get('id', '?')}: missing {', '.join(miss)}")
        self.__dict__.update(d); self.d = d; self.opened_on = _date(d["opened"]); self.expires = d.get("expires") or {}
        bad = [k for k in ("what", "cite", "tag", "line") if "#" in (d.get(k) or "")]
        if bad: raise ValueError(f"source {self.id}: '#' in {', '.join(bad)} (YouTube turns it into a hashtag)")
    def text(self): return f"{self.what}: {self.cite}" + (f" · {self.url}" if self.d.get("url") else "")
    @property
    def chip(self): return self.d.get("tag") or self.org
    @property
    def receipt(self): return self.d.get("line") or self.org

class Fig:
    def __init__(self, name, value, kind, fmt_, source=None, expr=None, why=""):
        self.name, self.value, self.kind, self.fmt, self.source, self.expr, self.why = name, value, kind, fmt_, source, expr, why; self.said = []

class Figures:
    def __init__(self, where, sources="sources.json"):
        d = where if os.path.isdir(where) else os.path.dirname(os.path.realpath(where)); self.dir = d; self.fig, self.order = {}, []
        p = os.path.join(d, sources); self.sources = {}
        if os.path.exists(p):
            for s in json.load(open(p))["sources"]:
                if s["id"] in self.sources: raise ValueError(f"source {s['id']} twice")
                self.sources[s["id"]] = Source(s)
    # ---------------------------------------------------------------- declaring
    def _add(self, f):
        if f.name in self.fig: raise ValueError(f"figure {f.name} twice")
        if f.fmt not in FMT: raise ValueError(f"figure {f.name}: format {f.fmt!r} (one of {' '.join(FMT)})")
        self.fig[f.name] = f; self.order.append(f.name); return f.value
    def src(self, name, value, source, fmt="$", why=""):
        """a number read at a source (sources.json id)"""
        if source not in self.sources: raise ValueError(f"figure {name}: no source {source!r} in sources.json")
        return self._add(Fig(name, float(value), "source", fmt, source, why=why))
    def example(self, name, value, fmt="$", why=""):
        """an assumption of the example (no source): on screen it must say so, e.g. "EXAMPLE RATE\""""
        return self._add(Fig(name, float(value), "example", fmt, why=why))
    def const(self, name, value, fmt="n", why=""):
        """a plain number of the arithmetic (52 weeks)"""
        return self._add(Fig(name, float(value), "const", fmt, why=why))
    def calc(self, name, expr, fmt="$", nd=2, why=""):
        """a figure computed from others, rounded to nd decimals (None: not rounded)"""
        v = self.eval(expr); return self._add(Fig(name, round(v, nd) if nd is not None else v, "calc", fmt, expr=expr, why=why))
    def same(self, name, expr, tol=0.005):
        """assert another way of getting the same figure (a chip can show it)"""
        v = self.eval(expr); assert abs(v - self[name]) <= tol, f"{name} = {self[name]}, but {expr} = {v}"; return v
    def say(self, name, nd=0, value=None):
        """the round figure the voice and the screen use: the rounding of the exact value (asserted when value is given)"""
        v = round(self[name], nd); v = int(v) if nd <= 0 else v
        if value is not None: assert abs(v - value) < 1e-9, f"{name}: {self[name]} rounds to {v} at {nd}, not {value}"
        self.fig[name].said.append((nd, v)); return v
    # ---------------------------------------------------------------- reading
    def __getitem__(self, name): return self.fig[name].value
    def __contains__(self, name): return name in self.fig
    def text(self, name, nd=None, sign=""):
        f = self.fig[name]; return money(f.value, nd, sign) if f.fmt == "$" else fmt(f.value, f.fmt, nd)
    def _walk(self, expr):
        for m in _TOK.finditer(expr): yield m
        if sum(len(m.group(0)) for m in _TOK.finditer(expr)) != len(expr): raise ValueError(f"cannot read {expr!r}")
    def names(self, expr): return [m.group("name") for m in self._walk(expr) if m.group("name")]
    def eval(self, expr):
        py = []
        for m in self._walk(expr):
            if m.group("name"):
                if m.group("name") not in self.fig: raise KeyError(f"{expr}: no figure {m.group('name')}")
                py.append(repr(self[m.group("name")]))
            elif m.group("num"): py.append(m.group("num") + ("/100" if m.group("pct") else ""))
            elif m.group("op"): py.append(_PY[m.group("op")])
        return eval(" ".join(py), {"__builtins__": {}}, {})
    def show(self, expr):
        """the expression as on screen: every name replaced by its value in its format"""
        out = []
        for m in self._walk(expr):
            if m.group("name"): out.append(self.text(m.group("name"), int(m.group("nd")) if m.group("nd") else None))
            else: out.append(m.group(0))
        return "".join(out)
    def exact(self, name, expr=None, src=None, tail=""):
        """the chip: "<tag> · exact: <expr> = <value><tail>". expr: another way to the same figure (asserted)"""
        e = expr or self.fig[name].expr
        if not e: raise ValueError(f"{name} is not computed: give the expression to show")
        if expr: self.same(name, expr)
        return (f"{self.sources[src].chip} · " if src else "") + f"exact: {self.show(e)} = {self.text(name)}{tail}"
    def cite(self, name, label, src=None):
        """the chip for a number read at a source: "<tag>: <label> = <value>\""""
        s = src or self.fig[name].source; return f"{self.sources[s].chip}: {label} = {self.text(name)}"
    def item(self, label, name, sign="−", note=None, src=None, nd=2):
        """a receipt line: (label, amount, source line). src defaults to the figure's own source; note goes after the source line"""
        s = src or self.fig[name].source; line = self.sources[s].receipt if s else ""
        if note: line = f"{line} · {note}" if line else note
        return (label, money(self[name], nd, sign) if self.fig[name].fmt == "$" else self.text(name, nd), line)
    def depends(self, name):
        """figures computed from this one, directly or not"""
        out, todo = [], [name]
        while todo:
            n = todo.pop()
            for k in self.order:
                if self.fig[k].expr and n in self.names(self.fig[k].expr) and k not in out: out.append(k); todo.append(k)
        return [k for k in self.order if k in out]
    def from_source(self, sid): return [k for k in self.order if self.fig[k].source == sid]
    # ---------------------------------------------------------------- outputs
    def description(self, ids=None):
        """the Sources block of the YouTube description; sources with the same "group" share one bullet"""
        ss = [self.sources[i] for i in ids] if ids else [s for s in self.sources.values() if s.d.get("description", True)]
        lines, groups = [], {}
        for s in ss:
            g = s.d.get("group")
            if g and g in groups: lines[groups[g]] += " · " + s.text(); continue
            if g: groups[g] = len(lines)
            lines.append(s.text())
        return f"Sources (each opened {span([s.opened_on for s in ss])})\n" + "\n".join("• " + l for l in lines)
    def due(self, today=None, days=30):
        """the list for the scheduled number check: every source with an expiry, its state on `today`, what it backs"""
        today = _date(today) if isinstance(today, str) else (today or datetime.date.today()); rows = []
        for s in self.sources.values():
            if not s.expires: continue
            on = _date(s.expires.get("on")); figs = self.from_source(s.id); dep = sorted({d for f in figs for d in self.depends(f)}, key=self.order.index)
            state = "date unknown: check" if on is None else ("expired" if on <= today else ("due soon" if (on - today).days <= days else "ok"))
            rows.append({"source": s.id, "state": state, "on": s.expires.get("on"), "when": s.expires.get("when", ""), "check": s.expires.get("check", ""),
                         "url": s.d.get("url", ""), "opened": s.d["opened"], "figures": {f: self[f] for f in figs}, "changes": dep})
        order = {"expired": 0, "due soon": 1, "date unknown: check": 2, "ok": 3}; return sorted(rows, key=lambda r: order[r["state"]])
    def numbers(self, text):
        """money and percentages in a text that no figure explains (exact value or a declared round figure); [] = all explained"""
        cash = [x for f in self.fig.values() if f.fmt != "%" for x in [f.value] + [v for _, v in f.said]]
        rate = [x for f in self.fig.values() if f.fmt == "%" for x in [f.value] + [v for _, v in f.said]]
        out = []
        for m in NUM.finditer(text):
            if m.group(1):                                                     # $1,232 · $76.38 · $60K (a round figure must be declared with say)
                v = float(m.group(1).replace(",", "")) * {"": 1, "k": 1e3, "m": 1e6}[m.group(2).lower()]; ok = any(abs(v - y) < 0.005 for y in cash)
            else: v = float(m.group(3)) / 100; ok = any(abs(v - y) < 5e-7 for y in rate)
            if not ok: out.append(m.group(0))
        return out
    def done(self):
        """the episode's checks, run when figures.py ends: every figure has a value, every source a figure or a description line"""
        for k in self.order:
            assert math.isfinite(self[k]), k
        return self
    def table(self):
        rows = []
        for k in self.order:
            f = self.fig[k]; how = {"source": f.source, "example": "example", "const": "", "calc": f.expr}[f.kind]
            rows.append(f"  {k:<14} {self.text(k):>12}  {f.kind:<7} {how}" + (f"   say {', '.join(str(v) for _, v in f.said)}" if f.said else ""))
        return "\n".join(rows)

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
    if "--description" in a: print(F.description()); return 0
    if "--due" in a:
        day = a[a.index("--due") + 1]; days = int(a[a.index("--days") + 1]) if "--days" in a else 30; rows = F.due(day, days)
        if js: print(json.dumps(rows, indent=1, ensure_ascii=False)); return 0
        for r in rows:
            print(f"[{r['state']}] {r['source']}: {r['when'] or r['on']}" + (f" (on {r['on']})" if r["on"] else ""))
            print(f"    check: {r['check']}" + (f" · {r['url']}" if r["url"] else "") + f" · opened {r['opened']}")
            print(f"    figures: {', '.join(f'{k} = {F.text(k)}' for k in r['figures']) or '-'}" + (f" · changes with them: {', '.join(r['changes'])}" if r["changes"] else ""))
        return 1 if any(r["state"] in ("expired", "due soon") for r in rows) else 0
    if "--show" in a:
        from .. import paths; ep = a[0]; bad = 0
        for part in a[a.index("--show") + 1:]:
            for c in json.load(open(os.path.join(paths.EPISODES, ep, part, "script.json")))["cues"]:
                miss = F.numbers(c.get("show", c["text"]))
                if miss: bad += len(miss); print(f"  {part} {c['id']}: {', '.join(miss)} not a figure")
        print("all numbers on screen are figures" if not bad else f"{bad} numbers on screen are not figures"); return 1 if bad else 0
    print(F.table()); print(f"{len(F.order)} figures · {len(F.sources)} sources"); return 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
