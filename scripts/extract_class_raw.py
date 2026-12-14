"""
Sanctuary Vault — Universal Offline Darktide Lua Extractor.

Parses local decompiled Darktide Lua files (`darktide_lua_data/`) for any
archetype and produces a compact, LLM-friendly JSON digest at:
    sanctuary_vault/scripts/raw_db/<archetype>_digest.json

Usage (PowerShell):
    python scripts/extract_class_raw.py veteran
    python scripts/extract_class_raw.py --all
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import deque
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = SCRIPT_DIR.parent  # sanctuary_vault/
LUA_ROOT = VAULT_ROOT.parent / "darktide_lua_data"
OUT_DIR = SCRIPT_DIR / "raw_db"

ALL_ARCHETYPES = ["veteran", "zealot", "psyker", "ogryn", "adamant", "broker", "cryptic"]

LOC_FILE_BY_ARCHETYPE: dict[str, str | None] = {
    "veteran": "TALENTS_Veteran.lua",
    "zealot": "TALENTS_Zealot.lua",
    "psyker": "TALENTS_Psyker.lua",
    "ogryn": "TALENTS_Ogryn.lua",
    "adamant": "TALENTS_Arbites.lua",
    "broker": "TALENTS_Scum.lua",
    "cryptic": None,
}

# Well-known Darktide CPhrs(...) phrase expansions from Enhanced_descriptions
CPHRS_MAP: dict[str, str] = {
    "Cant_Crit": "• Cannot Critically Hit.",
    "Doesnt_Stack_Vet_Aura": "• Does not stack with the same Aura from another Veteran.",
    "Doesnt_Stack_Zea_Aura": "• Does not stack with the same Aura from another Zealot.",
    "Doesnt_Stack_Psy_Aura": "• Does not stack with the same Aura from another Psyker.",
    "Doesnt_Stack_Ogr_Aura": "• Does not stack with the same Aura from another Ogryn.",
    "Doesnt_Stack_Arb_Aura": "• Does not stack with the same Aura from another Arbitrator.",
    "Doesnt_Stack_Scum_Aura": "• Does not stack with the same Aura from another Hive Scum.",
    "Doesnt_Stack_Aura": "• Does not stack with the same Aura from another operative.",
    "Can_Be_Refreshed": "• Duration can be refreshed while active.",
    "Can_Proc_Mult": "• Can proc multiple times per attack.",
    "Can_Proc_Once": "• Can only proc once per attack.",
    "No_Stack": "• Does not stack.",
}


# ---------------------------------------------------------------------------
# Low-level Lua scanning helpers
# ---------------------------------------------------------------------------

def strip_lua_comments(text: str) -> str:
    """Remove Lua -- line and --[[ ]] block comments while preserving strings."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ('"', "'"):
            quote = ch
            out.append(ch)
            i += 1
            while i < n:
                c = text[i]
                out.append(c)
                if c == "\\" and i + 1 < n:
                    out.append(text[i + 1])
                    i += 2
                    continue
                i += 1
                if c == quote:
                    break
            continue
        if ch == "-" and i + 1 < n and text[i + 1] == "-":
            if i + 3 < n and text[i + 2 : i + 4] == "[[":
                end = text.find("]]", i + 4)
                i = n if end == -1 else end + 2
            else:
                nl = text.find("\n", i + 2)
                if nl == -1:
                    break
                out.append("\n")
                i = nl + 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def find_matching_brace(text: str, open_pos: int) -> int:
    """Given index of '{', return index of matching '}', respecting strings/comments."""
    assert text[open_pos] == "{"
    depth = 0
    i = open_pos
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ('"', "'"):
            quote = ch
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == "-" and i + 1 < n and text[i + 1] == "-":
            if i + 3 < n and text[i + 2 : i + 4] == "[[":
                end = text.find("]]", i + 4)
                i = n if end == -1 else end + 2
            else:
                nl = text.find("\n", i + 2)
                i = n if nl == -1 else nl + 1
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def extract_named_table_block(text: str, pattern: str) -> str | None:
    """Find regex `pattern` immediately before '{', return balanced '{...}' block."""
    m = re.search(pattern, text)
    if not m:
        return None
    open_pos = text.find("{", m.end() - 1)
    if open_pos == -1:
        return None
    close_pos = find_matching_brace(text, open_pos)
    if close_pos == -1:
        return None
    return text[open_pos : close_pos + 1]


def split_top_level_entries(table_body: str) -> list[tuple[str | None, str]]:
    """
    Split the inner body of a Lua table `{ ... }` into top-level `(key, value_expr)` pairs.
    Handles `ident = expr`, `["key"] = expr`, `[expr] = expr`, and positional `expr`.
    """
    entries: list[tuple[str | None, str]] = []
    i = 0
    n = len(table_body)
    depth_brace = 0
    depth_paren = 0
    depth_bracket = 0
    start = 0

    def flush(end_idx: int) -> None:
        chunk = table_body[start:end_idx].strip()
        if not chunk:
            return
        # Find top-level '='
        eq_pos = -1
        b = p = k = 0
        j = 0
        while j < len(chunk):
            c = chunk[j]
            if c in ('"', "'"):
                q = c
                j += 1
                while j < len(chunk):
                    if chunk[j] == "\\" and j + 1 < len(chunk):
                        j += 2
                        continue
                    if chunk[j] == q:
                        j += 1
                        break
                    j += 1
                continue
            if c == "{":
                b += 1
            elif c == "}":
                b -= 1
            elif c == "(":
                p += 1
            elif c == ")":
                p -= 1
            elif c == "[":
                k += 1
            elif c == "]":
                k -= 1
            elif c == "=" and b == 0 and p == 0 and k == 0:
                if j + 1 < len(chunk) and chunk[j + 1] == "=":
                    j += 2
                    continue
                if j > 0 and chunk[j - 1] in ("~", "<", ">", "="):
                    j += 1
                    continue
                eq_pos = j
                break
            j += 1
        if eq_pos != -1:
            raw_k = chunk[:eq_pos].strip()
            val = chunk[eq_pos + 1 :].strip()
            if raw_k.startswith("[") and raw_k.endswith("]"):
                inner = raw_k[1:-1].strip()
                if (inner.startswith('"') and inner.endswith('"')) or (
                    inner.startswith("'") and inner.endswith("'")
                ):
                    raw_k = inner[1:-1]
                else:
                    raw_k = inner
            entries.append((raw_k, val))
        else:
            entries.append((None, chunk))

    while i < n:
        ch = table_body[i]
        if ch in ('"', "'"):
            q = ch
            i += 1
            while i < n:
                if table_body[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if table_body[i] == q:
                    i += 1
                    break
                i += 1
            continue
        if ch == "{":
            depth_brace += 1
        elif ch == "}":
            depth_brace -= 1
        elif ch == "(":
            depth_paren += 1
        elif ch == ")":
            depth_paren -= 1
        elif ch == "[":
            depth_bracket += 1
        elif ch == "]":
            depth_bracket -= 1
        elif ch in (",", ";") and depth_brace == 0 and depth_paren == 0 and depth_bracket == 0:
            flush(i)
            start = i + 1
        i += 1
    flush(n)
    return entries


def parse_lua_literal(expr: str) -> Any:
    """Parse simple Lua literals (numbers, strings, bools, nil, tables) into Python."""
    s = expr.strip()
    if not s or s == "nil":
        return None
    if s == "true":
        return True
    if s == "false":
        return False
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        try:
            return bytes(s[1:-1], "utf-8").decode("unicode_escape")
        except Exception:
            return s[1:-1]
    # Pure number or simple numeric arithmetic (e.g. -0.25, 1 - 0.15, 0.05 * 2)
    if re.fullmatch(r"[\d\.\s\+\-\*/\(\)eE]+", s):
        try:
            val = eval(s, {"__builtins__": {}}, {})  # noqa: S307
            if isinstance(val, (int, float)):
                return val
        except Exception:
            pass
    if s.startswith("{") and s.endswith("}"):
        body = s[1:-1].strip()
        if not body:
            return {}
        items = split_top_level_entries(body)
        if all(k is None for k, _ in items):
            return [parse_lua_literal(v) for _, v in items]
        out: dict[str, Any] = {}
        idx = 1
        for k, v in items:
            if k is None:
                out[str(idx)] = parse_lua_literal(v)
                idx += 1
            else:
                out[k] = parse_lua_literal(v)
        return out
    return s  # Keep unresolved Lua expressions as strings


# ---------------------------------------------------------------------------
# 1. Tree Parser
# ---------------------------------------------------------------------------

def parse_tree(archetype: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    path = LUA_ROOT / "trees" / f"{archetype}_tree.lua"
    raw = strip_lua_comments(path.read_text(encoding="utf-8"))
    block = extract_named_table_block(raw, r"return\s*\{")
    if not block:
        raise RuntimeError(f"Could not find return table in {path}")

    parsed = parse_lua_literal(block)
    if not isinstance(parsed, dict):
        raise RuntimeError(f"Tree root is not a table in {path}")

    tree_meta = {
        "archetype_name": parsed.get("archetype_name", archetype),
        "name": parsed.get("name", f"{archetype}_tree"),
        "node_points": int(parsed.get("node_points", parsed.get("talent_points", 30))),
        "version": int(parsed.get("version", 1)),
        "background_height": parsed.get("background_height"),
    }

    raw_nodes = parsed.get("nodes", [])
    if not isinstance(raw_nodes, list):
        raise RuntimeError(f"nodes is not a list in {path}")

    # Guarantee `type == "start"` is placed at index 0 (ROOT_NODE_ID === 0 invariant)
    start_nodes = [n for n in raw_nodes if n.get("type") == "start"]
    other_nodes = [n for n in raw_nodes if n.get("type") != "start"]
    if len(start_nodes) != 1:
        raise RuntimeError(f"Expected 1 start node in {path}, found {len(start_nodes)}")
    ordered = start_nodes + other_nodes

    valid_widgets = {n["widget_name"] for n in ordered if "widget_name" in n}
    w2i = {n["widget_name"]: idx for idx, n in enumerate(ordered)}

    nodes_clean: list[dict[str, Any]] = []
    for idx, n in enumerate(ordered):
        typ = n.get("type", "default")
        reqs = n.get("requirements") or {}
        if not isinstance(reqs, dict):
            reqs = {}

        # Filter stale editor UUIDs from parents & children
        parents_raw = n.get("parents") or []
        children_raw = n.get("children") or []
        if isinstance(parents_raw, dict):
            parents_raw = list(parents_raw.values())
        if isinstance(children_raw, dict):
            children_raw = list(children_raw.values())

        parents = sorted({w2i[w] for w in parents_raw if w in valid_widgets and w2i[w] != idx})
        children = sorted({w2i[w] for w in children_raw if w in valid_widgets and w2i[w] != idx})

        # Normalize incompatible_talent (string, list of strings, or None)
        incompat = reqs.get("incompatible_talent")
        if isinstance(incompat, dict):
            incompat = list(incompat.values())
        if incompat == "" or incompat == []:
            incompat = None

        excl = reqs.get("exclusive_group")
        if not excl or excl == "":
            excl = None

        cost = 0 if idx == 0 else int(n.get("cost", 1))
        children_unlock = 0 if idx == 0 else int(reqs.get("children_unlock_points", 0))

        nodes_clean.append({
            "id": idx,
            "widget_name": n.get("widget_name"),
            "talent": n.get("talent"),
            "type": typ,
            "x": round(float(n.get("x", 0)), 1),
            "y": round(float(n.get("y", 0)), 1),
            "cost": cost,
            "max_points": int(n.get("max_points", 1)),
            "icon": n.get("icon"),
            "parents": parents,
            "children": children,
            "exclusiveGroup": excl,
            "requirements": {
                "min_points_spent": int(reqs.get("min_points_spent", 0)),
                "children_unlock_points": children_unlock,
                "all_parents_chosen": bool(reqs.get("all_parents_chosen", False)),
                **({"incompatible_talent": incompat} if incompat is not None else {}),
            },
        })

    # Verify 100% reachability from id=0
    adj: dict[int, set[int]] = {n["id"]: set() for n in nodes_clean}
    for n in nodes_clean:
        for p in n["parents"]:
            adj[n["id"]].add(p)
            adj[p].add(n["id"])
        for c in n["children"]:
            adj[n["id"]].add(c)
            adj[c].add(n["id"])

    seen = {0}
    q = deque([0])
    while q:
        cur = q.popleft()
        for nb in adj[cur]:
            if nb not in seen:
                seen.add(nb)
                q.append(nb)
    if len(seen) != len(nodes_clean):
        raise RuntimeError(
            f"{archetype}: only {len(seen)}/{len(nodes_clean)} nodes reachable from root id=0"
        )

    xs = [n["x"] for n in nodes_clean]
    ys = [n["y"] for n in nodes_clean]
    tree_meta["bounds"] = {
        "minX": min(xs),
        "maxX": max(xs),
        "minY": min(ys),
        "maxY": max(ys),
    }
    tree_meta["edge_count"] = sum(len(v) for v in adj.values()) // 2
    return tree_meta, nodes_clean


# ---------------------------------------------------------------------------
# 2. Talent Settings & Archetype / Abilities Parsers
# ---------------------------------------------------------------------------

def parse_talent_settings(archetype: str) -> dict[str, Any]:
    """Load talent_settings_<archetype>.lua + talent_settings_shared.lua into a nested dict."""
    combined: dict[str, Any] = {}
    for fname in ["talent_settings_shared.lua", f"talent_settings_{archetype}.lua"]:
        p = LUA_ROOT / "talent_settings" / fname
        if not p.exists():
            continue
        raw = strip_lua_comments(p.read_text(encoding="utf-8"))
        block = extract_named_table_block(raw, r"local\s+talent_settings\s*=\s*\{")
        if not block:
            block = extract_named_table_block(raw, r"return\s*\{")
        if block:
            parsed = parse_lua_literal(block)
            if isinstance(parsed, dict):
                combined.update(parsed)
    return combined


def parse_archetype_base_stats(archetype: str) -> dict[str, Any]:
    p = LUA_ROOT / "archetypes" / f"{archetype}_archetype.lua"
    if not p.exists():
        return {}
    raw = strip_lua_comments(p.read_text(encoding="utf-8"))
    out: dict[str, Any] = {}
    for key, out_key in [
        ("health", "health"),
        ("base_critical_strike_chance", "critChance"),
        ("toughness", "toughnessTemplate"),
        ("stamina", "staminaTemplate"),
        ("num_companions", "numCompanions"),
    ]:
        m = re.search(rf"\b{key}\s*=\s*([^\n,]+)", raw)
        if m:
            out[out_key] = parse_lua_literal(m.group(1).strip())
    return out


def parse_abilities(archetype: str, settings: dict[str, Any]) -> dict[str, dict[str, Any]]:
    p = LUA_ROOT / "player_abilities" / f"{archetype}_abilities.lua"
    if not p.exists():
        return {}
    raw = strip_lua_comments(p.read_text(encoding="utf-8"))
    aliases = parse_settings_aliases(raw, settings)
    abilities: dict[str, dict[str, Any]] = {}

    # Parse inline `local abilities = { ... }`
    block = extract_named_table_block(raw, r"local\s+abilities\s*=\s*\{")
    if block:
        for k, v in split_top_level_entries(block[1:-1]):
            if k and v.startswith("{"):
                abilities[k] = _extract_ability_fields(v, aliases)

    # Also capture post-hoc mutations like `abilities.foo.resource_cost_per_charge = ...`
    for m in re.finditer(
        r"abilities\.([a-zA-Z0-9_]+)(?:\.([a-zA-Z0-9_]+))?\s*=\s*([^\n]+)", raw
    ):
        ab_name, field, rhs = m.group(1), m.group(2), m.group(3).strip()
        if ab_name not in abilities:
            abilities[ab_name] = {}
        if field in ("resource_cost_per_charge", "max_charges", "cooldown", "ability_group"):
            val = resolve_expr(rhs, aliases)
            abilities[ab_name][field] = val
    return abilities


def _extract_ability_fields(block: str, aliases: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in split_top_level_entries(block[1:-1]):
        if k in ("resource_cost_per_charge", "max_charges", "cooldown", "ability_group", "stat_buff"):
            out[k] = resolve_expr(v, aliases)
    return out


def parse_settings_aliases(raw_lua: str, settings: dict[str, Any]) -> dict[str, Any]:
    """Map local variable aliases like `local talent_settings_2 = TalentSettings.veteran_2`."""
    aliases: dict[str, Any] = {"TalentSettings": settings}
    for m in re.finditer(
        r"local\s+([a-zA-Z0-9_]+)\s*=\s*TalentSettings\.([a-zA-Z0-9_\.]+)", raw_lua
    ):
        var_name, dotted = m.group(1), m.group(2)
        cur: Any = settings
        for part in dotted.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                cur = None
                break
        if cur is not None:
            aliases[var_name] = cur
    return aliases


def resolve_expr(expr: str, aliases: dict[str, Any]) -> Any:
    """Resolve a Lua expression referencing talent_settings aliases + basic math."""
    s = expr.strip()
    lit = parse_lua_literal(s)
    if isinstance(lit, (int, float, bool)) or lit is None:
        return lit
    if not isinstance(lit, str):
        return lit

    # Replace dotted alias paths like `talent_settings_2.combat_ability.cooldown`
    def repl(m: re.Match[str]) -> str:
        parts = m.group(0).split(".")
        if parts[0] not in aliases:
            return m.group(0)
        cur: Any = aliases[parts[0]]
        for part in parts[1:]:
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                return m.group(0)
        if isinstance(cur, (int, float)):
            return repr(cur)
        return m.group(0)

    replaced = re.sub(r"\b[a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)+\b", repl, s)
    if re.fullmatch(r"[\d\.\s\+\-\*/\(\)eE]+", replaced):
        try:
            val = eval(replaced, {"__builtins__": {}}, {})  # noqa: S307
            if isinstance(val, (int, float)):
                return round(val, 6) if isinstance(val, float) else val
        except Exception:
            pass
    # Also support math.abs / math.round / math_round
    if "math" in replaced:
        safe_expr = replaced.replace("math_round", "round").replace("math.round", "round").replace("math.abs", "abs").replace("math.floor", "math.floor").replace("math.ceil", "math.ceil")
        if re.fullmatch(r"[a-zA-Z0-9_\.\s\+\-\*/\(\)]+", safe_expr):
            try:
                val = eval(safe_expr, {"__builtins__": {}}, {"abs": abs, "round": round, "math": math})  # noqa: S307
                if isinstance(val, (int, float)):
                    return round(val, 6) if isinstance(val, float) else val
            except Exception:
                pass
    return s


# ---------------------------------------------------------------------------
# 3. Buff Templates Extractor
# ---------------------------------------------------------------------------

def extract_buff_templates(archetype: str) -> dict[str, str]:
    """Return {template_name: raw_lua_block_str} from archetype + shared buff_templates."""
    templates: dict[str, str] = {}
    files = [
        LUA_ROOT / "buff_templates" / "shared_archetype_buff_templates.lua",
        LUA_ROOT / "buff_templates" / f"{archetype}_buff_templates.lua",
    ]
    for path in files:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        # Match `templates.foo = {` or `templates["foo"] = {`
        for m in re.finditer(
            r'^(?:templates\.([a-zA-Z0-9_]+)|templates\["([^"]+)"\])\s*=\s*\{',
            text,
            flags=re.MULTILINE,
        ):
            name = m.group(1) or m.group(2)
            open_pos = m.end() - 1
            close_pos = find_matching_brace(text, open_pos)
            if close_pos != -1:
                templates[name] = text[m.start() : close_pos + 1]
    return templates


def lookup_buff_template_value(
    tmpl_text: str, path_parts: list[str], aliases: dict[str, Any]
) -> Any:
    """Best-effort extraction of a numeric/string value at `path_parts` inside a buff template."""
    if not tmpl_text or not path_parts:
        return None
    clean = strip_lua_comments(tmpl_text)
    open_pos = clean.find("{")
    if open_pos == -1:
        return None
    cur_block = clean[open_pos:]
    for idx, part in enumerate(path_parts):
        # Clean `stat_buffs.foo` -> `foo`
        key = part.split(".")[-1].strip().strip('"').strip("'")
        # Search for `[stat_buffs.key] = expr` or `key = expr`
        patterns = [
            rf"\[[^\]]*\.{re.escape(key)}\]\s*=\s*",
            rf"\b{re.escape(key)}\s*=\s*",
        ]
        found_val: str | None = None
        for pat in patterns:
            m = re.search(pat, cur_block)
            if m:
                rest = cur_block[m.end() :].lstrip()
                if rest.startswith("{"):
                    end = find_matching_brace(rest, 0)
                    found_val = rest[: end + 1] if end != -1 else rest
                else:
                    # Read until comma or newline
                    end_m = re.search(r"[,\n\}]", rest)
                    found_val = rest[: end_m.start()].strip() if end_m else rest.strip()
                break
        if found_val is None:
            return None
        if idx == len(path_parts) - 1:
            return resolve_expr(found_val, aliases)
        if found_val.startswith("{"):
            cur_block = found_val
        else:
            return None
    return None


# ---------------------------------------------------------------------------
# 4. Talents Parser (<archetype>_talents.lua + base_talents.lua)
# ---------------------------------------------------------------------------

def parse_talents_file(
    path: Path, settings: dict[str, Any], buff_templates: dict[str, str], buff_aliases: dict[str, Any]
) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    raw = strip_lua_comments(path.read_text(encoding="utf-8"))
    aliases = parse_settings_aliases(raw, settings)
    merged_aliases = {**buff_aliases, **aliases}

    block = extract_named_table_block(raw, r"\btalents\s*=\s*\{")
    if not block:
        return {}

    talents: dict[str, dict[str, Any]] = {}
    for t_key, t_val in split_top_level_entries(block[1:-1]):
        if not t_key or not t_val.startswith("{"):
            continue
        fields = dict(split_top_level_entries(t_val[1:-1]))
        display_name = parse_lua_literal(fields.get("display_name", "nil"))
        description = parse_lua_literal(fields.get("description", "nil"))
        icon = parse_lua_literal(fields.get("icon", "nil"))
        dev_name = parse_lua_literal(fields.get("name", "nil"))

        # Collect all referenced buff_template_names
        buff_names: list[str] = []
        for section_key in ("passive", "coherency"):
            sec = fields.get(section_key)
            if sec and sec.startswith("{"):
                sec_map = dict(split_top_level_entries(sec[1:-1]))
                bt = parse_lua_literal(sec_map.get("buff_template_name", "nil"))
                if isinstance(bt, str):
                    buff_names.append(bt)
                elif isinstance(bt, list):
                    buff_names.extend([x for x in bt if isinstance(x, str)])

        # Also check special_rule & player_ability
        special_rule = None
        if "special_rule" in fields and fields["special_rule"].startswith("{"):
            sr_map = dict(split_top_level_entries(fields["special_rule"][1:-1]))
            sr_id = sr_map.get("identifier")
            if sr_id:
                special_rule = parse_lua_literal(sr_id)

        player_ability = None
        if "player_ability" in fields:
            m = re.search(r"PlayerAbilities\.([a-zA-Z0-9_]+)", fields["player_ability"])
            if m:
                player_ability = m.group(1)

        # Parse & resolve format_values
        fmt_resolved: dict[str, str] = {}
        if "format_values" in fields and fields["format_values"].startswith("{"):
            fv_entries = split_top_level_entries(fields["format_values"][1:-1])
            for fv_key, fv_body in fv_entries:
                if not fv_key or not fv_body.startswith("{"):
                    continue
                fv_map = dict(split_top_level_entries(fv_body[1:-1]))
                fmt_type = parse_lua_literal(fv_map.get("format_type", "nil"))
                prefix = parse_lua_literal(fv_map.get("prefix", "nil")) or ""
                suffix = parse_lua_literal(fv_map.get("suffix", "nil")) or ""
                raw_val = None

                if "value" in fv_map:
                    raw_val = resolve_expr(fv_map["value"], merged_aliases)
                elif "find_value" in fv_map and fv_map["find_value"].startswith("{"):
                    find_map = dict(split_top_level_entries(fv_map["find_value"][1:-1]))
                    bt_name = parse_lua_literal(find_map.get("buff_template_name", "nil"))
                    if isinstance(bt_name, str):
                        if bt_name not in buff_names:
                            buff_names.append(bt_name)
                        path_val = parse_lua_literal(find_map.get("path", "nil"))
                        if isinstance(path_val, list) and bt_name in buff_templates:
                            raw_val = lookup_buff_template_value(
                                buff_templates[bt_name],
                                [str(p) for p in path_val],
                                merged_aliases,
                            )
                    if not prefix:
                        prefix = parse_lua_literal(find_map.get("prefix", "nil")) or ""
                    if not suffix:
                        suffix = parse_lua_literal(find_map.get("suffix", "nil")) or ""

                # Apply common value_manipulation patterns
                manip = fv_map.get("value_manipulation", "")
                if isinstance(raw_val, (int, float)) and manip:
                    raw_val = _apply_value_manipulation(raw_val, manip)

                if raw_val is not None:
                    fmt_resolved[fv_key] = _format_value(raw_val, fmt_type, prefix, suffix)

        # Deduplicate buff_names preserving order
        seen_bt: set[str] = set()
        dedup_bt = []
        for b in buff_names:
            if b not in seen_bt:
                seen_bt.add(b)
                dedup_bt.append(b)

        talents[t_key] = {
            "display_name": display_name if isinstance(display_name, str) else None,
            "description": description if isinstance(description, str) else None,
            "icon": icon if isinstance(icon, str) else None,
            "dev_name": dev_name if isinstance(dev_name, str) else None,
            "buff_templates": dedup_bt,
            "special_rule": special_rule,
            "player_ability": player_ability,
            "format_values": fmt_resolved,
        }
    return talents


def _apply_value_manipulation(val: float, manip_lua: str) -> float:
    """Handle the most common Darktide `value_manipulation = function(value) ... end` forms."""
    s = manip_lua
    if "1 - value" in s or "1 - math.abs(value)" in s:
        res = (1.0 - abs(val)) * (100.0 if "* 100" in s else 1.0)
        return round(res, 4)
    if "math.abs(value) * 100" in s or "abs(value) * 100" in s:
        return round(abs(val) * 100.0, 4)
    if "value * 100" in s:
        return round(val * 100.0, 4)
    if "math.abs(value)" in s:
        return round(abs(val), 4)
    if "-value" in s:
        return round(-val, 4)
    return val


def _format_value(val: Any, fmt_type: Any, prefix: str, suffix: str) -> str:
    if isinstance(val, (int, float)):
        num = float(val)
        if fmt_type == "percentage":
            if abs(num) <= 2.0 and num != 0:
                num = num * 100.0
            s = f"{num:.2f}".rstrip("0").rstrip(".")
            return f"{prefix}{s}%{suffix}"
        s = f"{num:.2f}".rstrip("0").rstrip(".")
        return f"{prefix}{s}{suffix}"
    return f"{prefix}{val}{suffix}"


# ---------------------------------------------------------------------------
# 5. Localization Parser (NAMES_Talents_Blessings + TALENTS_<Class> + Modular)
# ---------------------------------------------------------------------------

def clean_lua_loc_expr(expr: str) -> str:
    """Evaluate a Lua localization string expression (CKWord, CNumb, Dot_*, CPhrs, ..)."""
    # Strip commented-out continuation lines first
    lines = []
    for line in expr.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("--"):
            continue
        # Remove trailing -- comment outside quotes
        lines.append(_strip_trailing_line_comment(line))
    s = " ".join(lines)

    # Replace helper calls
    s = re.sub(r'CKWord\(\s*"([^"]*)"\s*,\s*"[^"]*"\s*\)', r'"\1"', s)
    s = re.sub(r'CNumb\(\s*"([^"]*)"\s*,\s*"[^"]*"\s*\)', r'"\1"', s)
    s = re.sub(
        r'CPhrs\(\s*"([^"]*)"\s*\)',
        lambda m: '"' + CPHRS_MAP.get(m.group(1), "") + '"',
        s,
    )
    s = re.sub(r'CNote\(\s*"([^"]*)"\s*\)', '""', s)
    s = re.sub(r"\bDot_green\b|\bDot_red\b|\bDot_nc\b", '"•"', s)

    # Extract and concatenate all double-quoted string literals
    parts: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == '"':
            j = i + 1
            buf: list[str] = []
            while j < n:
                if s[j] == "\\" and j + 1 < n:
                    nxt = s[j + 1]
                    if nxt == "n":
                        buf.append("\n")
                    elif nxt == "t":
                        buf.append("\t")
                    else:
                        buf.append(nxt)
                    j += 2
                    continue
                if s[j] == '"':
                    break
                buf.append(s[j])
                j += 1
            parts.append("".join(buf))
            i = j + 1
        else:
            i += 1
    text = "".join(parts)
    # Strip Darktide color/reset tags
    text = re.sub(r"\{#color\([^)]*\)\}", "", text)
    text = re.sub(r"\{#reset\(\)\}", "", text)
    # Collapse excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _strip_trailing_line_comment(line: str) -> str:
    in_str = False
    quote = ""
    i = 0
    while i < len(line):
        c = line[i]
        if in_str:
            if c == "\\" and i + 1 < len(line):
                i += 2
                continue
            if c == quote:
                in_str = False
        else:
            if c in ('"', "'"):
                in_str = True
                quote = c
            elif c == "-" and i + 1 < len(line) and line[i + 1] == "-":
                return line[:i]
        i += 1
    return line


def parse_localization_file(path: Path) -> tuple[dict[str, str], dict[str, str]]:
    """
    Parse an Enhanced_descriptions Lua file.
    Returns:
      - `en_texts`: {loc_key: cleaned_english_text}
      - `header_names`: {loc_key: english_name_from_header_comment}
    """
    if not path.exists():
        return {}, {}
    text = path.read_text(encoding="utf-8", errors="replace")
    en_texts: dict[str, str] = {}
    header_names: dict[str, str] = {}

    # Find each `["loc_..."] = { ... }` and look at the comment line(s) right before it
    for m in re.finditer(r'\["(loc_[^"]+)"\]\s*=\s*\{', text):
        loc_key = m.group(1)
        open_pos = m.end() - 1
        close_pos = find_matching_brace(text, open_pos)
        if close_pos == -1:
            continue

        # Inspect up to 220 chars preceding `["loc_..."]` for `--[+ ... - Name +]--` or `--[+ Name +]--`
        pre = text[max(0, m.start() - 220) : m.start()]
        pre_lines = [ln.strip() for ln in pre.splitlines() if ln.strip()]
        for ln in reversed(pre_lines[-3:]):
            hm = re.search(r"--\[\+\s*(?:[^+\-\n]+?-\s*)?([^+\n]+?)\s*\+\]--", ln)
            if hm:
                cand = hm.group(1).strip()
                # Ignore ALL-CAPS section headers like "BLITZ" or "VETERAN"
                if cand and not cand.startswith("+") and len(cand) > 1:
                    header_names[loc_key] = cand
                break

        body = text[open_pos + 1 : close_pos]
        # Extract `en = <expr>` up to next language key (`ru =`, `fr =`, `["zh-tw"]`, etc.) or end
        en_m = re.search(r"(?:^|\n)\s*en\s*=\s*", body)
        if en_m:
            rest = body[en_m.end() :]
            # Stop at next language entry at line start
            stop_m = re.search(
                r'\n\s*(?:ru|fr|de|it|ja|ko|pl|es|\["zh-tw"\]|\["zh-cn"\]|\["pt-br"\])\s*=',
                rest,
            )
            en_expr = rest[: stop_m.start()] if stop_m else rest
            cleaned = clean_lua_loc_expr(en_expr)
            if cleaned:
                en_texts[loc_key] = cleaned

    return en_texts, header_names


def load_localization(archetype: str) -> tuple[dict[str, str], dict[str, str]]:
    en_texts: dict[str, str] = {}
    header_names: dict[str, str] = {}
    files = [
        LUA_ROOT / "localization" / "NAMES_Talents_Blessings.lua",
        LUA_ROOT / "localization" / "TALENTS_Modular.lua",
    ]
    cls_file = LOC_FILE_BY_ARCHETYPE.get(archetype)
    if cls_file:
        files.append(LUA_ROOT / "localization" / cls_file)
    for f in files:
        t, h = parse_localization_file(f)
        en_texts.update(t)
        header_names.update(h)
    return en_texts, header_names


def resolve_desc_placeholders(
    desc: str, fmt_values: dict[str, str], en_texts: dict[str, str]
) -> str:
    """Substitute `{key:%s}` placeholders using resolved `format_values`."""
    def repl(m: re.Match[str]) -> str:
        key = m.group(1)
        if key in fmt_values:
            val = fmt_values[key]
            if val.startswith("loc_") and val in en_texts:
                return en_texts[val]
            return val
        return m.group(0)

    return re.sub(r"\{([a-zA-Z0-9_]+):[^}]+\}", repl, desc)


def humanize_talent_id(talent_id: str, archetype: str) -> str:
    s = talent_id
    for pref in (f"{archetype}_", "base_"):
        if s.startswith(pref):
            s = s[len(pref) :]
    return " ".join(w.capitalize() for w in s.split("_") if w)


# ---------------------------------------------------------------------------
# 6. Auto-Tagger for Generic `stat` / `base_*` Nodes
# ---------------------------------------------------------------------------

def auto_tag_stat_node(
    node_type: str, talent_id: str, name: str, desc: str
) -> list[list[Any]]:
    """
    Pre-populate suggested `(trigger, effect, condition, value, unit)` pairs
    for trivial `stat` / `base_*` passive stat nodes.
    """
    if node_type != "stat" and not (talent_id or "").startswith("base_"):
        return []
    key = f"{talent_id or ''} {name} {desc}".lower()

    # Extract first numeric value from desc or name
    num_m = re.search(r"[+\-]?\s*(\d+(?:\.\d+)?)\s*(%|s\b)?", desc or name)
    val: float | int | None = None
    unit: str | None = None
    if num_m:
        raw_num = float(num_m.group(1))
        val = int(raw_num) if raw_num.is_integer() else raw_num
        u = num_m.group(2)
        unit = "%" if u == "%" else ("s" if u == "s" else "flat")

    cond = (desc.splitlines()[0].strip() if desc else name).strip()
    if len(cond) > 90:
        cond = cond[:87].rstrip() + "..."

    rules: list[tuple[list[str], str]] = [
        (["toughness_damage_reduction", "toughness damage reduction", "tdr"], "tdr"),
        (["damage_reduction", "damage taken"], "all_dr"),
        (["toughness_boost", "toughness_node", "max toughness", "toughness"], "max_stats"),
        (["health_boost", "health_node", "max health", "health"], "max_stats"),
        (["stamina_regen", "stamina regen", "block_cost", "block cost", "sprint_cost", "sprint cost", "dodge"], "block_stamina"),
        (["stamina_boost", "stamina_node", "max stamina", "stamina"], "max_stats"),
        (["crit_chance", "critical_strike_chance", "critical strike chance", "crit chance"], "crit_chance"),
        (["reload_speed", "reload speed", "ammo", "recoil", "spread", "sway"], "ammo_reload"),
        (["attack_speed", "attack speed"], "attack_speed"),
        (["movement_speed", "movement speed", "sprint_speed", "sprint speed"], "mobility_utility"),
        (["melee_damage", "ranged_damage", "weakspot_damage", "finesse", "toxin", "damage"], "damage_bonus"),
        (["impact", "cleave", "stagger"], "cleave_impact"),
        (["rending"], "rending"),
        (["suppression"], "stagger_suppress"),
        (["peril", "warp_charge"], "cooldown_reduction"),
        (["cooldown"], "cooldown_reduction"),
        (["corruption"], "corruption_defense"),
        (["coherency", "revive"], "team_utility"),
    ]
    for needles, eff in rules:
        if any(nd in key for nd in needles):
            return [["always_on", eff, cond, val, unit]]
    return []


# ---------------------------------------------------------------------------
# 7. Main Extraction Pipeline
# ---------------------------------------------------------------------------

def extract_class(archetype: str) -> dict[str, Any]:
    tree_meta, nodes = parse_tree(archetype)
    settings = parse_talent_settings(archetype)
    base_stats_raw = parse_archetype_base_stats(archetype)
    abilities = parse_abilities(archetype, settings)
    buff_templates = extract_buff_templates(archetype)

    # Parse buff_templates top-level settings aliases for lookup_buff_template_value
    bt_path = LUA_ROOT / "buff_templates" / f"{archetype}_buff_templates.lua"
    buff_aliases = (
        parse_settings_aliases(strip_lua_comments(bt_path.read_text(encoding="utf-8")), settings)
        if bt_path.exists()
        else {}
    )

    talents: dict[str, dict[str, Any]] = {}
    talents.update(
        parse_talents_file(
            LUA_ROOT / "talents" / "base_talents.lua", settings, buff_templates, buff_aliases
        )
    )
    talents.update(
        parse_talents_file(
            LUA_ROOT / "talents" / f"{archetype}_talents.lua",
            settings,
            buff_templates,
            buff_aliases,
        )
    )

    en_texts, header_names = load_localization(archetype)

    matched_names = 0
    matched_descs = 0
    matched_buffs = 0
    auto_tagged = 0

    digest_nodes: list[dict[str, Any]] = []
    for n in nodes:
        t_id = n["talent"]
        t_def = talents.get(t_id, {}) if t_id else {}
        disp_key = t_def.get("display_name")
        desc_key = t_def.get("description")

        # Resolve English name: priority = en_texts[disp_key] > header_names[desc_key] > header_names[disp_key] > prefix fallback > dev_name > humanized
        en_name = None
        if disp_key and disp_key in en_texts:
            en_name = en_texts[disp_key]
        elif desc_key and desc_key in header_names:
            en_name = header_names[desc_key]
        elif disp_key and disp_key in header_names:
            en_name = header_names[disp_key]
        elif disp_key:
            for suffix in ("_desc", "_description"):
                if f"{disp_key}{suffix}" in header_names:
                    en_name = header_names[f"{disp_key}{suffix}"]
                    break

        name_source = "loc"
        if not en_name:
            dev = t_def.get("dev_name")
            if dev and not dev.startswith("[dev]") and dev != t_id and "_" not in dev:
                en_name = dev
                name_source = "dev_name"
            elif t_id:
                en_name = humanize_talent_id(t_id, archetype)
                name_source = "humanized"
            else:
                en_name = f"Node {n['id']}"
                name_source = "fallback"
        else:
            matched_names += 1

        # Resolve English description (with fallback to display_name + _desc/_description)
        en_desc = ""
        resolved_desc_key = desc_key if (desc_key and desc_key in en_texts) else None
        if not resolved_desc_key and disp_key:
            for suffix in ("_desc", "_description"):
                if f"{disp_key}{suffix}" in en_texts:
                    resolved_desc_key = f"{disp_key}{suffix}"
                    break
        if resolved_desc_key:
            en_desc = resolve_desc_placeholders(
                en_texts[resolved_desc_key], t_def.get("format_values", {}), en_texts
            )
            matched_descs += 1

        # Gather compact Lua snippet for referenced buff_templates
        bt_names = t_def.get("buff_templates", [])
        snippets: list[str] = []
        for bt in bt_names:
            if bt in buff_templates:
                blk = buff_templates[bt]
                lines = blk.splitlines()
                if len(lines) > 65:
                    blk = "\n".join(lines[:60]) + f"\n-- ... ({len(lines) - 60} more lines)"
                snippets.append(blk)
        if snippets:
            matched_buffs += 1

        ab_key = t_def.get("player_ability")
        ab_info = abilities.get(ab_key) if ab_key else None

        suggested = auto_tag_stat_node(n["type"], t_id or "", en_name, en_desc)
        if suggested:
            auto_tagged += 1

        digest_nodes.append({
            "id": n["id"],
            "talent": t_id,
            "type": n["type"],
            "x": n["x"],
            "y": n["y"],
            "cost": n["cost"],
            "max_points": n["max_points"],
            "icon": n["icon"] or t_def.get("icon"),
            "parents": n["parents"],
            "children": n["children"],
            "exclusiveGroup": n["exclusiveGroup"],
            "requirements": n["requirements"],
            "en_name": en_name,
            "name_source": name_source,
            "en_desc": en_desc,
            "display_name_key": disp_key,
            "description_key": desc_key,
            "format_values": t_def.get("format_values", {}),
            "special_rule": t_def.get("special_rule"),
            "player_ability": ab_key,
            "ability_info": ab_info,
            "buff_templates": bt_names,
            "lua_snippet": "\n\n".join(snippets) if snippets else None,
            "suggested_pairs": suggested,
        })

    non_root = len(digest_nodes) - 1
    report = {
        "archetype": archetype,
        "nodes": len(digest_nodes),
        "edges": tree_meta["edge_count"],
        "root_id_0_verified": digest_nodes[0]["id"] == 0 and digest_nodes[0]["type"] == "start",
        "localized_names": f"{matched_names}/{len(digest_nodes)}",
        "localized_descs": f"{matched_descs}/{len(digest_nodes)}",
        "buff_templates_matched": f"{matched_buffs}/{non_root}",
        "auto_tagged_stat_nodes": auto_tagged,
    }

    digest = {
        "tree_meta": tree_meta,
        "base_stats_raw": base_stats_raw,
        "abilities": abilities,
        "coverage": report,
        "nodes": digest_nodes,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"{archetype}_digest.json"
    out_path.write_text(json.dumps(digest, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Extract Darktide class Lua digest.")
    parser.add_argument("archetype", nargs="?", help="Class internal ID (e.g. veteran)")
    parser.add_argument("--all", action="store_true", help="Extract all 7 expansion classes")
    args = parser.parse_args()

    targets = ALL_ARCHETYPES if args.all else ([args.archetype] if args.archetype else [])
    if not targets:
        parser.print_help()
        return 1

    for arch in targets:
        if arch not in ALL_ARCHETYPES:
            print(f"Unknown archetype: {arch} (valid: {', '.join(ALL_ARCHETYPES)})")
            return 1
        rep = extract_class(arch)
        size_kb = (OUT_DIR / f"{arch}_digest.json").stat().st_size / 1024
        print(
            f"[{arch:8s}] nodes={rep['nodes']:2d} edges={rep['edges']:3d} "
            f"root0={rep['root_id_0_verified']} names={rep['localized_names']:>6s} "
            f"descs={rep['localized_descs']:>6s} buffs={rep['buff_templates_matched']:>6s} "
            f"auto_stat={rep['auto_tagged_stat_nodes']:2d} ({size_kb:.1f} KB)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
