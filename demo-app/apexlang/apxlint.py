#!/usr/bin/env python3
"""Lint APEXlang (.apx) files against the oracle/skills APEXlang inventory.

Not a compiler. Checks, per component type (union of all its inventory docs):
  - the component type exists
  - every group exists, every property exists in that group (or in a direct group)
  - enum-valued properties use a documented enum key (references starting with @ skipped)
  - structural rules: one property per line, brackets on their own lines, balanced nesting
usage: apxlint.py <inventory assets dir> <app dir>
"""
import re, sys, pathlib, collections

inv, app = map(pathlib.Path, sys.argv[1:3])

# ---- index inventory: componentType -> {(group, prop): set(enum keys) or None}
props = collections.defaultdict(lambda: collections.defaultdict(set))
direct = collections.defaultdict(set)          # componentType -> direct group names
groups = collections.defaultdict(set)
for md in inv.rglob("*.md"):
    text = md.read_text(errors="ignore")
    m = re.search(r"- componentType: `([^`]+)`", text)
    if not m:
        continue
    ct = m.group(1)
    group = None
    for line in text.splitlines():
        if line.startswith("### "):
            g = line[4:].strip()
            if g.endswith("(direct group)"):
                group = ("", g.split()[0]); direct[ct].add(g.split()[0])
            else:
                group = (g, None); groups[ct].add(g)
            continue
        pm = re.match(r"- `([^`]+)` — (.*)", line)
        if pm and group:
            key = (group[0], pm.group(1))
            em = re.search(r"`<enum:\[(.*?)\]>`", pm.group(2))
            if em:
                keys = re.findall(r'(?:^|, )([^\s,:"]+)(?=:"|, |$)', em.group(1))
                props[ct][key].update(k.strip() for k in keys)
            else:
                props[ct][key].add("*")

errors = []
SKIP = {"componentSetting"}   # settings groups vary per plugin; not in the inventory
def err(f, n, msg): errors.append(f"{f}:{n}: {msg}")

for f in sorted(app.rglob("*.apx")):
    rel = f.relative_to(app)
    stack = []            # entries: ("comp", type) | ("group", name) | ("complex",) | ("array",)
    in_ml = False
    for n, raw in enumerate(f.read_text().splitlines(), 1):
        line = raw.strip()
        if in_ml:
            if line.endswith("```") and line != "```" or line == "```":
                in_ml = False
            continue
        if not line or line.startswith("//"):
            continue
        if line.startswith("```"):
            if not (line.endswith("```") and len(line) > 3 and line.count("```") >= 2):
                in_ml = True
            continue
        top = stack[-1] if stack else None
        if top and top[0] == "array":
            if line == "]": stack.pop()
            continue
        if top and top[0] == "complex":
            if line == "}": stack.pop(); continue
            if re.match(r"^[\w$#.\-()]+:\s*\{$", line): stack.append(("complex",)); continue
            if re.match(r"^[\w$#.\-()]+:\s*\[$", line): stack.append(("array",)); continue
            if re.match(r'^("?[^"]+"?|[^:\s]+):', line): continue
            err(rel, n, f"unexpected line in object: {line}"); continue
        if line == ")":
            if not stack or stack[-1][0] != "comp": err(rel, n, "unbalanced )")
            else: stack.pop()
            continue
        if line == "}":
            if not stack or stack[-1][0] != "group": err(rel, n, "unbalanced }")
            else: stack.pop()
            continue
        m = re.match(r"^([A-Za-z0-9_][\w.\-()$]*)\s+(?:(\"[^\"]*\"|[^\s{}\"]+)\s+)?\($", line)
        if m:
            ct = m.group(1)
            if ct not in props: err(rel, n, f"unknown componentType '{ct}'")
            stack.append(("comp", ct)); continue
        m = re.match(r"^([A-Za-z0-9_][\w.\-()$]*)\s+\{$", line)
        if m:
            comp = next((s[1] for s in reversed(stack) if s[0] == "comp"), None)
            if comp in props and comp not in SKIP and m.group(1) not in groups[comp] and m.group(1) != "settings":
                err(rel, n, f"{comp}: unknown group '{m.group(1)}'")
            stack.append(("group", m.group(1))); continue
        m = re.match(r"^([\w$#.\-()]+):\s*(.*)$", line)
        if not m:
            err(rel, n, f"unparseable: {line}"); continue
        name, val = m.group(1), m.group(2)
        comp = next((s[1] for s in reversed(stack) if s[0] == "comp"), None)
        grp = stack[-1][1] if stack and stack[-1][0] == "group" else ""
        if comp in props and comp is not None and comp not in SKIP and grp != "settings":
            cands = props[comp].get((grp, name)) if grp else next(
                (props[comp][(g, name)] for g in [""] if (g, name) in props[comp]), None)
            if cands is None and not grp:
                err(rel, n, f"{comp}: '{name}' is not a direct property (missing group?)")
            elif cands is None:
                err(rel, n, f"{comp}: unknown property '{grp}.{name}'")
            elif val and val not in ("{", "[") and not val.startswith(("```", "@")) and "*" not in cands and val not in cands:
                err(rel, n, f"{comp}: '{grp}.{name}: {val}' not in enum {sorted(cands)[:12]}")
        if val == "{": stack.append(("complex",))
        elif val == "[": stack.append(("array",))
        elif val.startswith("```") and not (val.endswith("```") and len(val) > 3):
            in_ml = True
        elif val == "" :
            # multiline string may start on the next line
            pass
    if stack:
        err(rel, "EOF", f"unclosed: {stack}")

# multiline strings that start on the line after "prop:" are handled by the ``` opener check
print("\n".join(errors) if errors else "OK: no lint errors")
sys.exit(1 if errors else 0)
