"""waltkit.facts (Phase 3a): an episode's numbers and where each one comes from, in one place.
  episodes/<ep>/sources.json   every source: what it backs, how it is named (cite: description, tag: chip, line: receipt), url, opened, expires
  episodes/<ep>/figures.py     every figure: F = Figures(__file__); F.src / F.example / F.const / F.calc / F.same / F.say; F.done()
This file is the core a part draws with: values, formats, the chip "exact: ..." (F.exact, F.cite), a receipt line (F.item). It is an input of
the events and the render of every part that reads F (`from episodes.<ep>.figures import F`). What is made besides the screen (the Sources
block of the description, the list for the scheduled number check, numbers no figure explains, the table, walt facts) is in
waltkit.facts.report, which no part imports, so a change there asks for no render. The build does not hash figures.py and sources.json: it
remembers what they can put on screen (report.screen), so a new opened or expires date asks for no render either (Phase 3a fix 3).
Expressions are written as on screen: × ÷ − + ( ), names of figures, plain numbers ("52", "0.10", "5%"). A name may carry its own number
of decimals for one mention: gross:.2 -> $1,232.00. Formats: "$" money (cents only when there are cents), "%" (0.062 -> 6.2%), "n" (7,800).
The arithmetic is decimal (a figure enters as its shortest form: 0.0145 is 0.0145) and every rounding is half up, away from zero, as a
calculator does it: 1.45% × $1,250 = $18.13, $18.50 said as $19 (fix 1). A percentage is one number: "÷ 5%" divides by 0.05 (fix 2).
Every source behind F.src, and every source that has expires, says when it is looked at again: {"on": "YYYY-MM-DD"} (the date of the next
look, always a date) or {"never": "why"}; F.done() stops without it (fix 4)."""
import datetime, json, math, os, re
from decimal import Decimal, ROUND_HALF_UP

MINUS = "−"
_TOK = re.compile(r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)(?::\.(?P<nd>\d))?|(?P<num>\d+(?:\.\d+)?)(?P<pct>%)?|(?P<op>[×÷−+*/()\-])|(?P<sp>\s+)")
_PY = {"×": "*", "÷": "/", "−": "-", "+": "+", "*": "*", "/": "/", "(": "(", ")": ")", "-": "-"}

def _dec(v): return v if isinstance(v, Decimal) else Decimal(repr(float(v)))
def _q(v, nd):
    """v rounded to nd decimals (nd < 0: to tens, hundreds), half up, away from zero: the calculator's rule (Phase 3a fix 1)"""
    return _dec(v).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
def rnd(v, nd): return float(_q(v, nd))
def money(v, nd=None, sign=""):
    """$1,232 · $76.38 · nd=2: $1,232.00 · sign "−": −$61.60 (never on zero: $0.00)"""
    nd = (0 if abs(v - round(v)) < 1e-9 else 2) if nd is None else nd; a = _q(abs(v), nd); s = f"${a:,.{nd}f}"
    return MINUS + s if (v < 0 or sign == MINUS) and a != 0 else s
def pct(v, nd=None):
    s = f"{_q(_dec(v) * 100, nd):.{nd}f}" if nd is not None else f"{v * 100:.4f}".rstrip("0").rstrip("."); return s + "%"
def num(v, nd=None):
    nd = (0 if abs(v - round(v)) < 1e-9 else 2) if nd is None else nd; return f"{_q(v, nd):,.{nd}f}"
FMT = {"$": money, "%": pct, "n": num}
def fmt(v, kind, nd=None): return FMT[kind](v, nd)
def _date(s): return datetime.date.fromisoformat(s) if s else None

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
    def expiry(self):
        """None when expires says when the source is looked at again ({"on": "YYYY-MM-DD"} or {"never": "why"}), else what is wrong (fix 4)"""
        e = self.expires; on, never = e.get("on"), e.get("never")
        if not e: return 'no expires: {"on": "YYYY-MM-DD"} (the next look) or {"never": "why"}'
        if on is not None and never is not None: return "both on and never"
        if never is not None: return None if isinstance(never, str) and never.strip() else "never without why"
        if on is None: return "no date: on is the date of the next look (YYYY-MM-DD), or never with why"
        try: datetime.date.fromisoformat(on); return None
        except (TypeError, ValueError): return f"on {on!r} is not a date (YYYY-MM-DD)"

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
        """a figure computed from others in decimal arithmetic, rounded half up to nd decimals (None: not rounded)"""
        v = self._deval(expr); return self._add(Fig(name, rnd(v, nd) if nd is not None else float(v), "calc", fmt, expr=expr, why=why))
    def same(self, name, expr, tol=0.005):
        """assert another way of getting the same figure (a chip can show it)"""
        v = self.eval(expr); assert abs(v - self[name]) <= tol, f"{name} = {self[name]}, but {expr} = {v}"; return v
    def say(self, name, nd=0, value=None):
        """the round figure the voice and the screen use: the exact value rounded half up (asserted when value is given)"""
        v = rnd(self[name], nd); v = int(v) if nd <= 0 else v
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
    def _deval(self, expr):
        """the expression in decimal arithmetic: a figure as its shortest form, "5%" as (5 / 100), so "÷ 5%" divides by 0.05 (fix 2)"""
        py = []
        for m in self._walk(expr):
            if m.group("name"):
                if m.group("name") not in self.fig: raise KeyError(f"{expr}: no figure {m.group('name')}")
                py.append(f"D({repr(self[m.group('name')])!r})")
            elif m.group("num"): n = f"D({m.group('num')!r})"; py.append(f"({n} / D(100))" if m.group("pct") else n)
            elif m.group("op"): py.append(_PY[m.group("op")])
        return eval(" ".join(py), {"__builtins__": {}}, {"D": Decimal})
    def eval(self, expr): return float(self._deval(expr))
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
    def done(self):
        """the episode's checks, run when figures.py ends: every figure has a finite value; every source behind F.src, and every source that
        has expires, says when it is looked at again (expires.on, a date, or expires.never, why: fix 4). Stops with every source that does not."""
        for k in self.order:
            assert math.isfinite(self[k]), k
        need = {}
        for k in self.order:
            if self.fig[k].kind == "source": need.setdefault(self.fig[k].source, []).append(k)
        bad = [f"{s.id}" + (f" ({', '.join(need[s.id])})" if s.id in need else "") + f": {w}" for s in self.sources.values() if (s.id in need or s.expires) and (w := s.expiry())]
        if bad: raise ValueError("sources without the date of the next look: " + "; ".join(bad))
        return self
