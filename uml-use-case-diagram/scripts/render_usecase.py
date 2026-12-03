#!/usr/bin/env python3
"""Render a UML use case diagram from a JSON spec.

Usage:
  render_usecase.py spec.json -o diagram.svg [--png] [--plantuml diagram.puml]
  render_usecase.py spec.json --check          # validate only, no output files

The spec is documented in SKILL.md. Output is plain SVG (no dependencies);
PNG export uses cairosvg / rsvg-convert / inkscape if one is available.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from collections import defaultdict
from html import escape
from types import SimpleNamespace as NS

# ----------------------------------------------------------------- style ---
FONT = "'DejaVu Sans', Helvetica, Arial, sans-serif"
FS = 13            # base font size
LINE_H = 16        # line height inside use cases
INK = "#1f2937"
LINE = "#374151"
UC_FILL = "#eef2ff"
UC_STROKE = "#4338ca"
BOX_FILL = "#f8fafc"
MARGIN = 30

TYPE_ALIASES = {
    "association": "association", "assoc": "association", "link": "association",
    "include": "include", "includes": "include",
    "extend": "extend", "extends": "extend",
    "generalization": "generalization", "generalize": "generalization",
    "inherits": "generalization", "inheritance": "generalization",
    "specialization": "generalization",
}


def tw(s, fs=FS):
    """Rough text width in px (no font metrics available, so be generous)."""
    w = 0.0
    for ch in s:
        if ch in "il.,:;'|!j":
            w += 0.30
        elif ch in " ()[]-fIrt/":
            w += 0.38
        elif ch in "mwMW@":
            w += 0.95
        elif ch.isupper() or ch.isdigit():
            w += 0.70
        else:
            w += 0.58
    return w * fs


def wrap(text, max_w):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if tw(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [""]


# ------------------------------------------------------- parse / validate ---
def parse(spec):
    errors, warns = [], []
    actors, ucs, rels = [], [], []
    ids = {}

    for a in spec.get("actors", []):
        aid = str(a.get("id") or a.get("name") or "").strip()
        if not aid:
            errors.append("An actor has neither 'id' nor 'name'.")
            continue
        if aid in ids:
            errors.append(f"Duplicate id '{aid}'.")
            continue
        kind = a.get("kind", "person")
        if kind not in ("person", "system"):
            warns.append(f"Actor '{aid}': unknown kind '{kind}', using 'person'.")
            kind = "person"
        side = a.get("side", "left")
        if side not in ("left", "right"):
            warns.append(f"Actor '{aid}': side must be 'left' or 'right'.")
            side = "left"
        n = NS(id=aid, name=str(a.get("name", aid)), kind="actor", akind=kind, side=side)
        ids[aid] = n
        actors.append(n)

    for u in spec.get("use_cases", []):
        uid = str(u.get("id") or u.get("name") or "").strip()
        if not uid:
            errors.append("A use case has neither 'id' nor 'name'.")
            continue
        if uid in ids:
            errors.append(f"Duplicate id '{uid}'.")
            continue
        n = NS(id=uid, name=str(u.get("name", uid)), kind="uc")
        ids[uid] = n
        ucs.append(n)

    seen = set()
    for r in spec.get("relations", []):
        frm = r.get("from", r.get("source"))
        to = r.get("to", r.get("target"))
        raw = str(r.get("type", "association")).lower().strip().strip("<>«»")
        typ = TYPE_ALIASES.get(raw)
        if typ is None:
            errors.append(f"Relation {frm}->{to}: unknown type '{raw}'.")
            continue
        if frm not in ids or to not in ids:
            errors.append(f"Relation {frm}->{to}: unknown id.")
            continue
        a, b = ids[frm], ids[to]
        if a is b:
            errors.append(f"Relation on '{frm}' points to itself.")
            continue
        if typ == "association":
            if a.kind == b.kind == "actor":
                errors.append(f"'{frm}' - '{to}': actors cannot be associated with each other "
                              "in a use case diagram. Use 'generalization' if one is a "
                              "specialisation of the other.")
                continue
            if a.kind == b.kind == "uc":
                errors.append(f"'{frm}' - '{to}': two use cases cannot be associated. "
                              "Use 'include' or 'extend'.")
                continue
            if a.kind == "uc":
                a, b = b, a  # normalise to (actor, uc)
        elif typ in ("include", "extend"):
            if not (a.kind == b.kind == "uc"):
                errors.append(f"'{frm}' -> '{to}': {typ} only links two use cases.")
                continue
        elif typ == "generalization":
            if a.kind != b.kind:
                errors.append(f"'{frm}' -> '{to}': generalization needs two actors or two use cases.")
                continue
        key = (typ, a.id, b.id)
        if key in seen:
            warns.append(f"Duplicate {typ} relation {a.id} -> {b.id} ignored.")
            continue
        seen.add(key)
        rels.append(NS(type=typ, a=a, b=b, label=r.get("label")))

    model = NS(title=spec.get("title", ""), system=spec.get("system", ""),
               actors=actors, ucs=ucs, rels=rels, byid=ids)
    lint(model, warns)
    return model, errors, warns


def lint(m, warns):
    if not m.system:
        warns.append("No 'system' name: a use case diagram should name its system boundary.")
    if len(m.ucs) > 20:
        warns.append(f"{len(m.ucs)} use cases is a lot for one diagram; consider splitting by subsystem.")
    for u in m.ucs:
        if len(u.name.split()) > 7:
            warns.append(f"Use case '{u.name}' is long; prefer a short verb phrase.")
    # connectivity: every use case should hang off an actor somehow
    adj = defaultdict(set)
    for r in m.rels:
        adj[r.a.id].add(r.b.id)
        adj[r.b.id].add(r.a.id)
    seen = set()
    for n in m.actors + m.ucs:
        if n.id in seen:
            continue
        comp, stack = set(), [n.id]
        while stack:
            x = stack.pop()
            if x in comp:
                continue
            comp.add(x)
            stack.extend(adj[x] - comp)
        seen |= comp
        has_actor = any(m.byid[i].kind == "actor" for i in comp)
        if not has_actor:
            names = ", ".join(m.byid[i].name for i in comp)
            warns.append(f"Not reachable from any actor: {names}.")
        if len(comp) == 1 and n.kind == "actor":
            warns.append(f"Actor '{n.name}' has no relations.")
    # include cycles
    inc = defaultdict(list)
    for r in m.rels:
        if r.type == "include":
            inc[r.a.id].append(r.b.id)
    state = {}

    def dfs(x):
        state[x] = 1
        for y in inc[x]:
            if state.get(y) == 1:
                return True
            if y not in state and dfs(y):
                return True
        state[x] = 2
        return False

    for u in m.ucs:
        if u.id not in state and dfs(u.id):
            warns.append("Cyclic <<include>> chain detected; includes must form a hierarchy.")
            break
    pairs = defaultdict(set)
    for r in m.rels:
        if r.type in ("include", "extend"):
            pairs[frozenset((r.a.id, r.b.id))].add(r.type)
    for k, v in pairs.items():
        if len(v) > 1:
            warns.append("A pair of use cases is linked by both include and extend: " + " / ".join(sorted(k)))


# ----------------------------------------------------------------- layout ---
def layout(m, max_rows=12):
    actors, ucs, rels, byid = m.actors, m.ucs, m.rels, m.byid

    # --- sizes
    for u in ucs:
        lines = []
        for part in u.name.split("\n"):
            lines += wrap(part, 150)
        u.lines = lines
        tmax = max(tw(l) for l in lines)
        th = len(lines) * LINE_H
        u.rx = max(62, tmax / 2 * 1.42 + 8)
        u.ry = max(27, th / 2 * 1.45 + 9)
    for a in actors:
        if a.akind == "system":
            a.lines = wrap(a.name, 150)
            a.w = max(86, max(tw(l) for l in a.lines) + 28)
            a.h = 34 + 15 * len(a.lines)
        else:
            a.lines = wrap(a.name, 110)
            a.w = max(56, max(tw(l) for l in a.lines))
            a.h = 90 + 14 * (len(a.lines) - 1)

    nbrs = defaultdict(set)
    for r in rels:
        nbrs[r.a.id].add(r.b.id)
        nbrs[r.b.id].add(r.a.id)

    # --- depth: included / extending / specialised use cases sit further from actors
    cons = []
    for r in rels:
        if r.type == "include":
            cons.append((r.b.id, r.a.id))
        elif r.type == "extend":
            cons.append((r.a.id, r.b.id))
        elif r.type == "generalization" and r.a.kind == "uc":
            cons.append((r.a.id, r.b.id))
    depth = {u.id: 0 for u in ucs}
    cap = len(ucs)
    for _ in range(cap + 1):
        changed = False
        for c, p in cons:
            if depth[c] < min(depth[p] + 1, cap):
                depth[c] = min(depth[p] + 1, cap)
                changed = True
        if not changed:
            break

    # use cases reached only from right-hand actors are mirrored
    sides = {u.id: set() for u in ucs}
    for r in rels:
        if r.type == "association":
            sides[r.b.id].add(r.a.side)
    for _ in range(cap + 1):
        changed = False
        for c, p in cons:
            before = len(sides[c])
            sides[c] |= sides[p]
            changed |= len(sides[c]) != before
        if not changed:
            break
    maxd = max(depth.values(), default=0)
    logical = defaultdict(list)
    for u in ucs:
        mirrored = sides[u.id] == {"right"}
        logical[(maxd - depth[u.id]) if mirrored else depth[u.id]].append(u)

    # --- columns (split tall ones into staggered sub-columns)
    cols = []
    for lc in sorted(logical):
        mem = logical[lc]
        k = math.ceil(len(mem) / max_rows) if len(mem) > max_rows else 1
        # use cases tied to right-hand actors go in the last sub-column
        mem = sorted(mem, key=lambda u: ("right" in sides[u.id]) + ("left" not in sides[u.id]))
        for ci in range(k):
            lo, hi = ci * len(mem) // k, (ci + 1) * len(mem) // k
            cols.append(NS(items=mem[lo:hi], stagger=(k > 1 and ci % 2 == 1)))
    for ci, c in enumerate(cols):
        for i, u in enumerate(c.items):
            u.colidx = ci
            u.ey = (i + 0.5) / len(c.items)

    # --- barycentre ordering to cut crossings
    for _ in range(8):
        for a in actors:
            ys = [byid[n].ey for n in nbrs[a.id] if byid[n].kind == "uc"]
            a.ey = sum(ys) / len(ys) if ys else 0.5
        for c in cols:
            keyed = []
            for idx, u in enumerate(c.items):
                ys = [byid[n].ey for n in nbrs[u.id]
                      if getattr(byid[n], "colidx", None) != u.colidx]
                keyed.append((sum(ys) / len(ys) if ys else u.ey, idx, u))
            keyed.sort(key=lambda t: (t[0], t[1]))
            c.items = [t[2] for t in keyed]
            for i, u in enumerate(c.items):
                u.ey = (i + 0.5) / len(c.items)

    # --- geometry
    for c in cols:
        c.pitch = max(2 * u.ry for u in c.items) + 24
        c.width = max(2 * u.rx for u in c.items)
        c.height = len(c.items) * c.pitch + (c.pitch / 2 if c.stagger else 0)
    h_uc = max((c.height for c in cols), default=120)

    def span(group):
        return sum(a.h for a in group) + 16 * max(0, len(group) - 1) + 20 if group else 0

    left = [a for a in actors if a.side == "left"]
    right = [a for a in actors if a.side == "right"]
    H = max(h_uc, span(left), span(right), 160)

    left_w = max((a.w for a in left), default=0)
    right_w = max((a.w for a in right), default=0)
    PAD_X, PAD_Y, GAP_X, HEAD = 40, 22, 70, 40
    title_h = 38 if m.title else 0
    gen_sides = {r.a.side for r in rels if r.type == "generalization" and r.a.kind == "actor"}
    gut_l = 100 if "left" in gen_sides else 60
    gut_r = 100 if "right" in gen_sides else 60
    bx0 = MARGIN + (left_w + gut_l if left else 0)
    cursor = bx0 + PAD_X
    for c in cols:
        c.cx = cursor + c.width / 2
        cursor += c.width + GAP_X
    cursor = (cursor - GAP_X) if cols else (bx0 + 200)
    bx1 = cursor + PAD_X
    by0 = MARGIN + title_h
    top = by0 + HEAD + PAD_Y
    by1 = top + H + PAD_Y
    for a in left:
        a.x = MARGIN + left_w / 2
    for a in right:
        a.x = bx1 + gut_r + right_w / 2
    W = (bx1 + gut_r + right_w + MARGIN) if right else (bx1 + MARGIN)
    Ht = by1 + MARGIN

    for c in cols:
        start = top + (H - c.height) / 2 + (c.pitch / 2 if c.stagger else 0)
        for i, u in enumerate(c.items):
            u.cx = c.cx
            u.cy = start + c.pitch * (i + 0.5)

    # --- actor placement
    for a in actors:
        ys = [byid[n].cy for n in nbrs[a.id] if byid[n].kind == "uc"]
        a.dy = sum(ys) / len(ys) if ys else top + H / 2
    for r in rels:  # parent actor above child actor
        if r.type == "generalization" and r.a.kind == "actor":
            child, parent = r.a, r.b
            parent.dy = min(parent.dy, child.dy - (child.h + parent.h) / 2 - 30)

    def place(group):
        group.sort(key=lambda a: a.dy)
        gap = 16

        def fwd():
            prev = None
            for a in group:
                y = max(a.dy if not hasattr(a, "y") else a.y, top + a.h / 2)
                if prev:
                    y = max(y, prev.y + (prev.h + a.h) / 2 + gap)
                a.y = y
                prev = a

        fwd()
        nxt = None
        for a in reversed(group):
            y = min(a.y, top + H - a.h / 2)
            if nxt:
                y = min(y, nxt.y - (nxt.h + a.h) / 2 - gap)
            a.y = y
            nxt = a
        fwd()

    place(left)
    place(right)
    return NS(W=W, H=Ht, bx0=bx0, bx1=bx1, by0=by0, by1=by1, cols=cols)


# ---------------------------------------------------------------- drawing ---
def center(n):
    return (n.cx, n.cy) if n.kind == "uc" else (n.x, n.y)


def ellipse_pt(u, tx, ty):
    dx, dy = tx - u.cx, ty - u.cy
    if dx == 0 and dy == 0:
        return u.cx, u.cy
    t = 1 / math.sqrt((dx / u.rx) ** 2 + (dy / u.ry) ** 2)
    return u.cx + dx * t, u.cy + dy * t


def anchor(n, tx, ty, other_actor=False):
    if n.kind == "uc":
        return ellipse_pt(n, tx, ty)
    top = n.y - n.h / 2
    if other_actor and abs(tx - n.x) < abs(ty - n.y):
        return (n.x, top - 2) if ty < n.y else (n.x, n.y + n.h / 2 + 2)
    side = 1 if tx >= n.x else -1
    if n.akind == "system":
        return n.x + side * n.w / 2, n.y
    return n.x + side * 19, top + 29


def curve_pt(p0, c, p1, t):
    """Point on a line (c None), quadratic ('q', ctrl) or cubic ('c', c1, c2) curve."""
    if c is None:
        return p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
    u = 1 - t
    if c[0] == "q":
        q = c[1]
        return (u * u * p0[0] + 2 * u * t * q[0] + t * t * p1[0],
                u * u * p0[1] + 2 * u * t * q[1] + t * t * p1[1])
    a, b = c[1], c[2]
    return (u ** 3 * p0[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t ** 3 * p1[0],
            u ** 3 * p0[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t ** 3 * p1[1])


def end_tangent_from(p0, c):
    """The point the curve arrives from, to get the arrowhead direction."""
    if c is None:
        return p0
    return c[1] if c[0] == "q" else c[2]


def route(a, b, obstacles, bias=0):
    ac, bc = center(a), center(b)
    both_actors = a.kind == b.kind == "actor"
    p0 = anchor(a, *bc, both_actors)
    p1 = anchor(b, *ac, both_actors)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)

    def hits(q0, c, q1):
        """Number of sample points that fall inside some obstacle ellipse."""
        n = 0
        for i in range(1, 30):
            x, y = curve_pt(q0, c, q1, i / 30)
            for o in obstacles:
                if ((x - o.cx) / (o.rx + 6)) ** 2 + ((y - o.cy) / (o.ry + 6)) ** 2 < 1:
                    n += 1
                    break
        return n

    best = (hits(p0, None, p1), 0, (p0, None, p1))
    if best[0] == 0:
        return best[2]

    # actor <-> use case: a smooth S-curve that arrives horizontally at the ellipse
    if a.kind != b.kind:
        act, uc = (a, b) if a.kind == "actor" else (b, a)
        side = 1 if uc.cx > act.x else -1
        ua = anchor(act, uc.cx, uc.cy)
        ue = (uc.cx - side * uc.rx, uc.cy)
        w = ue[0] - ua[0]
        c1 = (ua[0] + w * 0.55, ua[1])
        c2 = (ue[0] - w * 0.55, ue[1])
        if act is a:
            cand = (hits(ua, ("c", c1, c2), ue), 1, (ua, ("c", c1, c2), ue))
        else:  # keep a -> b orientation
            cand = (hits(ue, ("c", c2, c1), ua), 1, (ue, ("c", c2, c1), ua))
        if cand[:2] < best[:2]:
            best = cand
        if cand[0] == 0:
            return cand[2]

    for rank, mag in enumerate((30, 60, 90, 120, 160), start=2):
        cands = [(mid[0] + nx * o, mid[1] + ny * o) for o in (mag, -mag)]
        if bias:  # prefer bending toward the diagram (into the gutter), never off the canvas
            cands.sort(key=lambda c: -bias * c[0])
        for c in cands:
            q0 = anchor(a, *c, both_actors)
            q1 = anchor(b, *c, both_actors)
            cand = (hits(q0, ("q", c), q1), rank, (q0, ("q", c), q1))
            if cand[:2] < best[:2]:
                best = cand
            if cand[0] == 0:
                return cand[2]
    return best[2]


def head(x, y, ang, s=11, spread=26):
    a = math.radians(spread)
    return ((x - s * math.cos(ang - a), y - s * math.sin(ang - a)),
            (x - s * math.cos(ang + a), y - s * math.sin(ang + a)))


def render_svg(m, g):
    out = []
    add = out.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {g.W:.0f} {g.H:.0f}" '
        f'width="{g.W:.0f}" height="{g.H:.0f}" font-family="{FONT}" font-size="{FS}">')
    add(f'<title>{escape(m.title or m.system or "Use case diagram")}</title>')
    add(f'<rect width="100%" height="100%" fill="#ffffff"/>')
    if m.title:
        add(f'<text x="{g.W / 2:.1f}" y="{MARGIN + 14}" text-anchor="middle" font-size="18" '
            f'font-weight="bold" fill="{INK}">{escape(m.title)}</text>')

    # system boundary
    add(f'<rect x="{g.bx0:.1f}" y="{g.by0:.1f}" width="{g.bx1 - g.bx0:.1f}" '
        f'height="{g.by1 - g.by0:.1f}" fill="#ffffff" stroke="{LINE}" stroke-width="1.8"/>')
    if m.system:
        add(f'<text x="{(g.bx0 + g.bx1) / 2:.1f}" y="{g.by0 + 25:.1f}" text-anchor="middle" '
            f'font-size="15" font-weight="bold" fill="{INK}">{escape(m.system)}</text>')

    # edges
    labels = []
    ucs = m.ucs
    for r in m.rels:
        obstacles = [u for u in ucs if u is not r.a and u is not r.b]
        bias = 0
        if r.type == "generalization" and r.a.kind == "actor":  # dodge other actors
            obstacles = [NS(cx=x.x, cy=x.y, rx=max(x.w / 2, 30) + 4, ry=x.h / 2)
                         for x in m.actors if x is not r.a and x is not r.b]
            bias = 1 if r.a.side == "left" else -1
        p0, c, p1 = route(r.a, r.b, obstacles, bias)
        tp = end_tangent_from(p0, c)
        ang = math.atan2(p1[1] - tp[1], p1[0] - tp[0])
        dashed = r.type in ("include", "extend")
        end = p1
        if r.type == "generalization":
            end = (p1[0] - 10 * math.cos(ang), p1[1] - 10 * math.sin(ang))
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        if c and c[0] == "q":
            d = f"M{p0[0]:.1f} {p0[1]:.1f} Q{c[1][0]:.1f} {c[1][1]:.1f} {end[0]:.1f} {end[1]:.1f}"
        elif c:
            d = (f"M{p0[0]:.1f} {p0[1]:.1f} C{c[1][0]:.1f} {c[1][1]:.1f} "
                 f"{c[2][0]:.1f} {c[2][1]:.1f} {end[0]:.1f} {end[1]:.1f}")
        else:
            d = f"M{p0[0]:.1f} {p0[1]:.1f} L{end[0]:.1f} {end[1]:.1f}"
        add(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.5"{dash}/>')
        if dashed:
            h1, h2 = head(p1[0], p1[1], ang)
            add(f'<polyline points="{h1[0]:.1f},{h1[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} {h2[0]:.1f},{h2[1]:.1f}" '
                f'fill="none" stroke="{LINE}" stroke-width="1.5"/>')
        elif r.type == "generalization":
            h1, h2 = head(p1[0], p1[1], ang, s=12, spread=28)
            add(f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {h1[0]:.1f},{h1[1]:.1f} {h2[0]:.1f},{h2[1]:.1f}" '
                f'fill="#ffffff" stroke="{LINE}" stroke-width="1.5" stroke-linejoin="round"/>')
        text = r.label or {"include": "«include»", "extend": "«extend»"}.get(r.type)
        if text:
            mx, my = curve_pt(p0, c, p1, 0.5)
            labels.append((mx, my, text, r.type in ("include", "extend")))
    for mx, my, text, italic in labels:
        w = tw(text, 11.5) + 8
        add(f'<rect x="{mx - w / 2:.1f}" y="{my - 9:.1f}" width="{w:.1f}" height="17" rx="3" '
            f'fill="#ffffff" fill-opacity="0.92"/>')
        st = ' font-style="italic"' if italic else ""
        add(f'<text x="{mx:.1f}" y="{my + 4:.1f}" text-anchor="middle" font-size="11.5"{st} '
            f'fill="{INK}">{escape(text)}</text>')

    # use cases
    for u in ucs:
        add(f'<ellipse cx="{u.cx:.1f}" cy="{u.cy:.1f}" rx="{u.rx:.1f}" ry="{u.ry:.1f}" '
            f'fill="{UC_FILL}" stroke="{UC_STROKE}" stroke-width="1.6"/>')
        y0 = u.cy - (len(u.lines) - 1) * LINE_H / 2 + 4.5
        for i, line in enumerate(u.lines):
            add(f'<text x="{u.cx:.1f}" y="{y0 + i * LINE_H:.1f}" text-anchor="middle" '
                f'fill="{INK}">{escape(line)}</text>')

    # actors
    for a in m.actors:
        top = a.y - a.h / 2
        if a.akind == "system":
            add(f'<rect x="{a.x - a.w / 2:.1f}" y="{top:.1f}" width="{a.w:.1f}" height="{a.h:.1f}" '
                f'fill="{BOX_FILL}" stroke="{LINE}" stroke-width="1.6"/>')
            add(f'<text x="{a.x:.1f}" y="{top + 15:.1f}" text-anchor="middle" font-size="10.5" '
                f'font-style="italic" fill="{INK}">«system»</text>')
            for i, line in enumerate(a.lines):
                add(f'<text x="{a.x:.1f}" y="{top + 31 + 15 * i:.1f}" text-anchor="middle" '
                    f'font-weight="bold" fill="{INK}">{escape(line)}</text>')
        else:
            x = a.x
            s = f'stroke="{LINE}" stroke-width="1.8" stroke-linecap="round"'
            add(f'<circle cx="{x:.1f}" cy="{top + 10:.1f}" r="9" fill="#fff" {s}/>')
            add(f'<path d="M{x:.1f} {top + 19:.1f} V{top + 47:.1f} M{x - 17:.1f} {top + 29:.1f} '
                f'H{x + 17:.1f} M{x:.1f} {top + 47:.1f} L{x - 14:.1f} {top + 69:.1f} '
                f'M{x:.1f} {top + 47:.1f} L{x + 14:.1f} {top + 69:.1f}" fill="none" {s}/>')
            for i, line in enumerate(a.lines):
                add(f'<text x="{x:.1f}" y="{top + 86 + 14 * i:.1f}" text-anchor="middle" '
                    f'font-weight="bold" fill="{INK}">{escape(line)}</text>')
    add("</svg>")
    return "\n".join(out)


# --------------------------------------------------------------- PlantUML ---
def to_plantuml(m):
    q = lambda s: s.replace('"', "'").replace("\n", " ")
    L = ["@startuml", "left to right direction", "skinparam packageStyle rectangle"]
    for a in m.actors:
        st = " <<system>>" if a.akind == "system" else ""
        L.append(f'actor "{q(a.name)}" as {safe(a.id)}{st}')
    L.append(f'rectangle "{q(m.system or "System")}" {{')
    for u in m.ucs:
        L.append(f'  usecase "{q(u.name)}" as {safe(u.id)}')
    L.append("}")
    for r in m.rels:
        a, b = safe(r.a.id), safe(r.b.id)
        lab = f" : {q(r.label)}" if r.label else ""
        if r.type == "association":
            if r.a.side == "right":
                L.append(f"{b} -- {a}{lab}")
            else:
                L.append(f"{a} -- {b}{lab}")
        elif r.type == "include":
            L.append(f"{a} .> {b} : <<include>>")
        elif r.type == "extend":
            L.append(f"{a} .> {b} : <<extend>>")
        else:
            L.append(f"{a} --|> {b}")
    L.append("@enduml")
    return "\n".join(L) + "\n"


def safe(s):
    out = "".join(ch if ch.isalnum() else "_" for ch in s)
    return out if out and not out[0].isdigit() else "n_" + out


# -------------------------------------------------------------------- png ---
def to_png(svg_path, png_path):
    try:
        import cairosvg
        cairosvg.svg2png(url=svg_path, write_to=png_path, scale=2)
        return True
    except ImportError:
        pass
    except Exception as e:  # pragma: no cover
        print(f"cairosvg failed: {e}", file=sys.stderr)
    for cmd in (["rsvg-convert", "-z", "2", "-o", png_path, svg_path],
                ["inkscape", svg_path, "--export-type=png", f"--export-filename={png_path}", "-d", "192"]):
        if shutil.which(cmd[0]):
            if subprocess.run(cmd).returncode == 0:
                return True
    print("PNG export skipped: install cairosvg (pip install cairosvg) or rsvg-convert.", file=sys.stderr)
    return False


def main():
    ap = argparse.ArgumentParser(description="Render a UML use case diagram from a JSON spec.")
    ap.add_argument("spec", help="JSON spec file, or - for stdin")
    ap.add_argument("-o", "--output", help="SVG output path")
    ap.add_argument("--png", action="store_true", help="also write a PNG next to the SVG")
    ap.add_argument("--plantuml", metavar="PATH", help="also write PlantUML source")
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--max-rows", type=int, default=12, help="use cases per column before wrapping (default 12)")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.spec == "-" else open(args.spec, encoding="utf-8").read()
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as e:
        sys.exit(f"Invalid JSON: {e}")

    model, errors, warns = parse(spec)
    for w in warns:
        print(f"warning: {w}", file=sys.stderr)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        sys.exit(2)
    if args.check:
        print("OK" if not warns else f"OK with {len(warns)} warning(s)")
        return
    if not args.output and not args.plantuml:
        sys.exit("Nothing to do: pass -o diagram.svg and/or --plantuml diagram.puml")

    if args.output:
        g = layout(model, args.max_rows)
        svg = render_svg(model, g)
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote {args.output}")
        if args.png:
            png = os.path.splitext(args.output)[0] + ".png"
            if to_png(args.output, png):
                print(f"wrote {png}")
    if args.plantuml:
        with open(args.plantuml, "w", encoding="utf-8") as f:
            f.write(to_plantuml(model))
        print(f"wrote {args.plantuml}")


if __name__ == "__main__":
    main()
