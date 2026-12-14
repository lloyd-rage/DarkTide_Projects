"""
Sanctuary Vault — Universal Multi-Class Vault Compiler.

Compiles `scripts/raw_db/<archetype>_digest.json` + `scripts/specs/<archetype>_spec.py`
into `src/data/<archetype>_vault.json` conforming strictly to `src/types/vault.ts`.

Usage (PowerShell):
    python scripts/compile_class_vault.py veteran
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = SCRIPT_DIR.parent  # sanctuary_vault/
RAW_DB_DIR = SCRIPT_DIR / "raw_db"
SPECS_DIR = SCRIPT_DIR / "specs"
DATA_OUT_DIR = VAULT_ROOT / "src" / "data"

sys.path.insert(0, str(SCRIPT_DIR))
from shared_keywords import (  # noqa: E402
    QUADRANTS,
    SHARED_EFFECT_FEEDS_TRIGGER,
    SHARED_KEYWORD_CAVEATS,
    SHARED_KEYWORDS,
    SHARED_MULTIPLICATIVE,
)


def load_spec_module(archetype: str) -> Any:
    spec_path = SPECS_DIR / f"{archetype}_spec.py"
    if not spec_path.exists():
        raise FileNotFoundError(f"Spec file not found: {spec_path}")
    spec = importlib.util.spec_from_file_location(f"{archetype}_spec", spec_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load spec module from {spec_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def assign_branch(
    node: dict[str, Any],
    root_node: dict[str, Any],
    bounds: dict[str, float],
    layout_mode: str,
) -> str:
    if node["type"] == "start" or node["id"] == 0:
        return "root"
    if layout_mode == "radial":
        dx = node["x"] - root_node["x"]
        dy = node["y"] - root_node["y"]
        if math.hypot(dx, dy) <= 185:
            return "center"
        if dy < 0:
            return "nw" if dx < 0 else "ne"
        return "sw" if dx < 0 else "se"
    span_x = max(1.0, bounds["maxX"] - bounds["minX"])
    left_cut = bounds["minX"] + span_x * 0.34
    right_cut = bounds["minX"] + span_x * 0.66
    if node["x"] < left_cut:
        return "left"
    if node["x"] <= right_cut:
        return "middle"
    return "right"


def lookup_by_node(mapping: dict[Any, Any], node: dict[str, Any]) -> Any:
    """Look up a spec dict entry by node id (int) first, then by talent key (str)."""
    if node["id"] in mapping:
        return mapping[node["id"]]
    t = node.get("talent")
    if t and t in mapping:
        return mapping[t]
    return None


def validate_preset(
    preset: dict[str, Any],
    nodes_by_id: dict[int, dict[str, Any]],
    exclusive_groups: dict[str, dict[str, Any]],
    point_budget: int,
) -> list[str]:
    errs: list[str] = []
    pid = preset.get("id", "<unnamed>")
    picked = list(preset.get("pickedIds", []))

    if len(picked) != len(set(picked)):
        errs.append(f"Preset '{pid}': contains duplicate node IDs")
        return errs

    for nid in picked:
        if nid not in nodes_by_id:
            errs.append(f"Preset '{pid}': unknown node ID {nid}")
    if errs:
        return errs

    picked_set = set(picked)
    # Budget check (root id=0 always costs 0)
    spent = sum(nodes_by_id[nid]["cost"] for nid in picked_set if nid != 0)
    if spent != point_budget:
        errs.append(f"Preset '{pid}': spends {spent}/{point_budget} points (expected {point_budget})")

    # Exclusive groups check
    for g_name, g_info in exclusive_groups.items():
        chosen = [nid for nid in g_info["nodes"] if nid in picked_set]
        if len(chosen) > g_info["max"]:
            errs.append(
                f"Preset '{pid}': exclusiveGroup '{g_name}' has {len(chosen)}/{g_info['max']} nodes ({chosen})"
            )

    # Incompatible talent check (bidirectional)
    picked_talents = {nodes_by_id[nid]["talent"] for nid in picked_set if nodes_by_id[nid]["talent"]}
    for nid in picked_set:
        inc = nodes_by_id[nid]["requirements"].get("incompatible_talent")
        if not inc:
            continue
        inc_list = [inc] if isinstance(inc, str) else list(inc)
        for bad_t in inc_list:
            if bad_t in picked_talents:
                errs.append(
                    f"Preset '{pid}': node {nid} ({nodes_by_id[nid]['name']}) is incompatible with '{bad_t}'"
                )

    # Directed monotone root reachability check (mirrors treeRules.ts isAllocatedGraphValid)
    target = {nid for nid in picked_set if nid != 0}
    reached = {0}
    reached_points = 0
    changed = True
    while changed:
        changed = False
        for nid in list(target - reached):
            nd = nodes_by_id[nid]
            reqs = nd["requirements"]
            if reached_points < reqs.get("min_points_spent", 0):
                continue
            parents = nd["parents"]
            if not parents:
                continue
            if reqs.get("all_parents_chosen"):
                ok = all(
                    p in reached
                    and (p == 0 or nodes_by_id[p]["cost"] >= nodes_by_id[p]["requirements"].get("children_unlock_points", 0))
                    for p in parents
                )
            else:
                ok = any(
                    p in reached
                    and (p == 0 or nodes_by_id[p]["cost"] >= nodes_by_id[p]["requirements"].get("children_unlock_points", 0))
                    for p in parents
                )
            if ok:
                reached.add(nid)
                reached_points += nd["cost"]
                changed = True

    unreached = sorted(target - reached)
    if unreached:
        names = [f"{i}:{nodes_by_id[i]['name']}" for i in unreached[:5]]
        errs.append(
            f"Preset '{pid}': {len(unreached)} unreachable/invalid node(s) from root: {', '.join(names)}"
        )

    return errs


def compile_class(archetype: str) -> int:
    sys.stdout.reconfigure(encoding="utf-8")

    digest_path = RAW_DB_DIR / f"{archetype}_digest.json"
    if not digest_path.exists():
        print(f"ERROR: Digest not found: {digest_path}. Run extract_class_raw.py {archetype} first.")
        return 1

    digest = json.loads(digest_path.read_text(encoding="utf-8"))
    spec = load_spec_module(archetype)

    meta_spec: dict[str, Any] = getattr(spec, "META", {})
    extra_keywords: dict[str, tuple[str, str, str, str, str]] = getattr(spec, "EXTRA_KEYWORDS", {})
    extra_mult: set[str] = set(getattr(spec, "EXTRA_MULTIPLICATIVE", set()))
    extra_feeds: dict[str, list[str]] = getattr(spec, "EXTRA_EFFECT_FEEDS_TRIGGER", {})
    extra_caveats: dict[str, list[str]] = getattr(spec, "EXTRA_KEYWORD_CAVEATS", {})
    name_overrides: dict[Any, str] = getattr(spec, "NAME_OVERRIDES", {})
    desc_overrides: dict[Any, str] = getattr(spec, "DESC_OVERRIDES", {})
    pairs_spec: dict[Any, list[tuple[Any, ...]]] = getattr(spec, "PAIRS", {})
    codex_spec: dict[Any, str] = getattr(spec, "CODEX", {})
    alerts_spec: dict[Any, list[dict[str, str]]] = getattr(spec, "ALERTS", {})
    presets_spec: list[dict[str, Any]] = getattr(spec, "PRESETS", [])
    auto_accept_stats: bool = bool(getattr(spec, "AUTO_ACCEPT_SUGGESTED_STATS", True))

    keywords = {**SHARED_KEYWORDS, **extra_keywords}
    multiplicative = SHARED_MULTIPLICATIVE | extra_mult
    effect_feeds: dict[str, list[str]] = {
        k: list(v) for k, v in SHARED_EFFECT_FEEDS_TRIGGER.items()
    }
    for k, v in extra_feeds.items():
        effect_feeds[k] = sorted(set(effect_feeds.get(k, []) + list(v)))
    keyword_caveats: dict[str, list[str]] = {
        k: list(v) for k, v in SHARED_KEYWORD_CAVEATS.items()
    }
    for k, v in extra_caveats.items():
        keyword_caveats[k] = list(keyword_caveats.get(k, [])) + list(v)

    raw_nodes: list[dict[str, Any]] = digest["nodes"]
    tree_meta: dict[str, Any] = digest["tree_meta"]
    bounds: dict[str, float] = tree_meta["bounds"]
    layout_mode: str = meta_spec.get("layoutMode", "columns")

    errors: list[str] = []

    # Invariant: ROOT_NODE_ID === 0
    if not raw_nodes or raw_nodes[0]["id"] != 0 or raw_nodes[0]["type"] != "start":
        errors.append("Node 0 must be id=0 with type='start'")

    root_node = raw_nodes[0]
    minx, maxx = bounds["minX"], bounds["maxX"]
    miny, maxy = bounds["minY"], bounds["maxY"]
    span_x = max(1.0, maxx - minx)
    span_y = max(1.0, maxy - miny)

    valid_ids = {n["id"] for n in raw_nodes}
    valid_talents = {n["talent"] for n in raw_nodes if n.get("talent")}
    valid_keys = valid_ids | valid_talents

    for dict_name, d in [("PAIRS", pairs_spec), ("CODEX", codex_spec), ("ALERTS", alerts_spec)]:
        unknown = [k for k in d if k not in valid_keys]
        if unknown:
            errors.append(f"{dict_name} contains unknown keys not in digest: {unknown[:10]}")

    edges: set[tuple[int, int]] = set()
    nodes_out: list[dict[str, Any]] = []

    for n in raw_nodes:
        nid = n["id"]
        t = n.get("talent")
        typ = n["type"]

        for rel in n["parents"] + n["children"]:
            if rel != nid and rel in valid_ids:
                edges.add((min(nid, rel), max(nid, rel)))

        name = lookup_by_node(name_overrides, n) or n.get("en_name") or f"Node {nid}"
        desc = lookup_by_node(desc_overrides, n)
        if desc is None:
            desc = n.get("en_desc") or ""

        branch = assign_branch(n, root_node, bounds, layout_mode)

        # Resolve pairs
        raw_pairs = lookup_by_node(pairs_spec, n)
        if raw_pairs is None and auto_accept_stats and n.get("suggested_pairs"):
            raw_pairs = [tuple(p) for p in n["suggested_pairs"]]

        pairs_out: list[dict[str, Any]] = []
        if typ != "start":
            if not raw_pairs:
                errors.append(f"[{nid}] {name} ({t}) has no Trigger -> Effect pairs")
            else:
                for p in raw_pairs:
                    trig, eff, cond, val, unit = p
                    if trig not in keywords or keywords[trig][0] not in (
                        "active_trigger",
                        "reactive_trigger",
                    ):
                        errors.append(f"[{nid}] {name}: invalid trigger '{trig}'")
                        continue
                    if eff not in keywords or keywords[eff][0] not in (
                        "active_effect",
                        "reactive_effect",
                    ):
                        errors.append(f"[{nid}] {name}: invalid effect '{eff}'")
                        continue
                    pairs_out.append({
                        "trigger": trig,
                        "effect": eff,
                        "condition": cond,
                        "statDelta": None
                        if val is None
                        else {
                            "value": val,
                            "unit": unit,
                            "kind": "base" if trig == "always_on" else "conditional",
                        },
                    })

        # Deduplicated per-node max stat contribution per effect
        effect_stats: dict[str, dict[str, Any]] = {}
        for p in pairs_out:
            sd = p["statDelta"]
            if not sd:
                continue
            ef = p["effect"]
            prev = effect_stats.get(ef)
            if (
                prev is None
                or sd["value"] > prev["value"]
                or (sd["value"] == prev["value"] and sd["kind"] == "base")
            ):
                effect_stats[ef] = dict(sd)

        codex_text = lookup_by_node(codex_spec, n)
        codex_obj = (
            {"source": f"{archetype}_spec.py", "md": codex_text.strip()}
            if codex_text
            else None
        )

        alerts_raw = lookup_by_node(alerts_spec, n) or []
        alerts_obj: list[dict[str, str]] = []
        for a_idx, a in enumerate(alerts_raw):
            if not isinstance(a, dict) or set(a.keys()) != {"level", "text"}:
                errors.append(
                    f"[{nid}] {name}: alert #{a_idx} must have exact keys {{'level', 'text'}}, got {list(a.keys()) if isinstance(a, dict) else type(a).__name__}"
                )
                continue
            lvl = a.get("level")
            txt = a.get("text")
            if lvl not in ("bug", "hidden", "note"):
                errors.append(
                    f"[{nid}] {name}: alert #{a_idx} invalid level '{lvl}' (must be 'bug'|'hidden'|'note')"
                )
            if not isinstance(txt, str) or not txt.strip():
                errors.append(f"[{nid}] {name}: alert #{a_idx} empty text")
            alerts_obj.append({"level": str(lvl), "text": str(txt).strip()})

        # Leak & empty description check
        for field_name, val_str in [("name", name), ("desc", desc)]:
            if typ != "start" and field_name == "desc" and not val_str.strip():
                errors.append(f"[{nid}] {name}: empty description")
            if (
                "loc_" in val_str
                or "{#color" in val_str
                or "CKWord(" in val_str
                or "CNumb(" in val_str
                or ("{" in val_str and "}" in val_str)
            ):
                errors.append(
                    f"[{nid}] {name}: unresolved localization/markup token in {field_name}: {val_str[:90]!r}"
                )

        reqs = dict(n["requirements"])

        nodes_out.append({
            "id": nid,
            "talent": t,
            "name": name.strip(),
            "type": typ,
            "branch": branch,
            "icon": n.get("icon"),
            "x": round(float(n["x"]), 1),
            "y": round(float(n["y"]), 1),
            "nx": round((n["x"] - minx) / span_x, 5),
            "ny": round((n["y"] - miny) / span_y, 5),
            "desc": desc.strip(),
            "parents": sorted(set(n["parents"])),
            "children": sorted(set(n["children"])),
            "exclusiveGroup": n.get("exclusiveGroup"),
            "requirements": reqs,
            "cost": n["cost"],
            "faithCost": None,
            "triggers": sorted({p["trigger"] for p in pairs_out}),
            "effects": sorted({p["effect"] for p in pairs_out}),
            "pairs": pairs_out,
            "effectStats": effect_stats,
            "alerts": alerts_obj,
            "codex": codex_obj,
        })

    # Undirected adjacency & root reachability check
    adj: dict[int, set[int]] = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    for nd in nodes_out:
        nd["neighbors"] = sorted(adj[nd["id"]])

    seen = {0}
    q = deque([0])
    while q:
        cur = q.popleft()
        for nb in adj[cur]:
            if nb not in seen:
                seen.add(nb)
                q.append(nb)
    if len(seen) != len(nodes_out):
        errors.append(f"Only {len(seen)}/{len(nodes_out)} nodes reachable from root id=0")

    # Bidirectional synergy partners
    by_trigger: dict[str, set[int]] = defaultdict(set)
    for nd in nodes_out:
        for tr in nd["triggers"]:
            by_trigger[tr].add(nd["id"])

    for nd in nodes_out:
        partners: set[int] = set()
        for ef in nd["effects"]:
            for tr in effect_feeds.get(ef, []):
                partners |= by_trigger[tr]
        if nd["type"] == "ability":
            partners |= by_trigger.get("combat_ability", set())
        if nd["type"] == "tactical":
            partners |= by_trigger.get("blitz_grenade", set())
        nd["synergyOut"] = partners - {nd["id"]}

    for nd in nodes_out:
        incoming = {o["id"] for o in nodes_out if nd["id"] in o["synergyOut"]}
        nd["synergy"] = sorted((nd["synergyOut"] | incoming) - {nd["id"]})
    for nd in nodes_out:
        nd["synergyOut"] = sorted(nd["synergyOut"])

    # Keyword registry: include ONLY keywords used by >= 1 node in this class
    used_kw_ids: set[str] = set()
    for nd in nodes_out:
        used_kw_ids.update(nd["triggers"])
        used_kw_ids.update(nd["effects"])

    keywords_out: list[dict[str, Any]] = []
    for kid, (quad, label, material, hexv, definition) in keywords.items():
        if kid not in used_kw_ids:
            continue
        side = QUADRANTS[quad]["side"]
        node_ids = sorted({
            nd["id"]
            for nd in nodes_out
            if kid in (nd["triggers"] if side == "trigger" else nd["effects"])
        })
        linked: dict[str, set[int]] = defaultdict(set)
        for nd in nodes_out:
            for p in nd["pairs"]:
                if side == "trigger" and p["trigger"] == kid:
                    linked[p["effect"]].add(nd["id"])
                if side == "effect" and p["effect"] == kid:
                    linked[p["trigger"]].add(nd["id"])

        entry: dict[str, Any] = {
            "id": kid,
            "label": label,
            "quadrant": quad,
            "finish": QUADRANTS[quad]["finish"],
            "side": side,
            "material": material,
            "hex": hexv,
            "definition": definition,
            "caveats": keyword_caveats.get(kid, []),
            "nodes": node_ids,
            ("linkedEffects" if side == "trigger" else "linkedTriggers"): {
                k: sorted(v) for k, v in sorted(linked.items())
            },
        }
        if side == "effect":
            entry["stackMode"] = "multiplicative" if kid in multiplicative else "additive"
            entry["feeds"] = [tr for tr in effect_feeds.get(kid, []) if tr in used_kw_ids]
        else:
            entry["fedBy"] = sorted(
                e for e, trs in effect_feeds.items() if kid in trs and e in used_kw_ids
            )
        keywords_out.append(entry)

    # Exclusive groups
    exclusive_groups: dict[str, dict[str, Any]] = {}
    for g in sorted({nd["exclusiveGroup"] for nd in nodes_out if nd["exclusiveGroup"]}):
        g_max = meta_spec.get("maxActsOfFaith", 1) if g == "ability_choice" else 1
        exclusive_groups[g] = {
            "max": g_max,
            "nodes": [nd["id"] for nd in nodes_out if nd["exclusiveGroup"] == g],
        }

    # Validate presets if defined
    point_budget = int(tree_meta.get("node_points", 30))
    nodes_by_id = {nd["id"]: nd for nd in nodes_out}
    for preset in presets_spec:
        errors.extend(validate_preset(preset, nodes_by_id, exclusive_groups, point_budget))

    # Build VaultMeta
    base_stats = meta_spec.get("baseStats", {"health": 150, "toughness": 100, "wounds": 3})
    crit_val = base_stats.get("critChance")
    if crit_val is not None and (not isinstance(crit_val, (int, float)) or 0 < crit_val < 1):
        errors.append(
            f"META.baseStats.critChance={crit_val!r} must be percentage points (e.g. 5 or 10 for 5%/10%), not a 0..1 fraction"
        )
    vault_meta: dict[str, Any] = {
        "archetype": archetype,
        "displayName": meta_spec.get("displayName", archetype.capitalize()),
        "patch": meta_spec.get("patch", "1.14.1"),
        "treeVersion": tree_meta.get("version", 1),
        "pointBudget": point_budget,
        "nodeCount": len(nodes_out),
        "edgeCount": len(edges),
        "bounds": bounds,
        "baseStats": base_stats,
    }
    if "branchLabels" in meta_spec:
        vault_meta["branchLabels"] = meta_spec["branchLabels"]
    if "innateAura" in meta_spec:
        vault_meta["innateAura"] = meta_spec["innateAura"]
    if "maxActsOfFaith" in meta_spec:
        vault_meta["maxActsOfFaith"] = meta_spec["maxActsOfFaith"]

    vault = {
        "meta": vault_meta,
        "quadrants": QUADRANTS,
        "keywords": keywords_out,
        "nodes": nodes_out,
        "edges": sorted([list(e) for e in edges]),
        "exclusiveGroups": exclusive_groups,
    }

    if errors:
        print(f"\nVALIDATION FAILED for '{archetype}' ({len(errors)} error(s)):")
        for e in errors:
            print(f"  - {e}")
        return 1

    DATA_OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_OUT_DIR / f"{archetype}_vault.json"
    out_path.write_text(json.dumps(vault, ensure_ascii=False, indent=1), encoding="utf-8")

    codex_count = sum(1 for nd in nodes_out if nd["codex"])
    alert_count = sum(len(nd["alerts"]) for nd in nodes_out)
    print(f"Compiled {out_path} ({out_path.stat().st_size:,} bytes)")
    print(
        f"  nodes={len(nodes_out)} edges={len(edges)} keywords={len(keywords_out)} "
        f"pairs={sum(len(n['pairs']) for n in nodes_out)} codex={codex_count}/{len(nodes_out) - 1} "
        f"alerts={alert_count} presets={len(presets_spec)}"
    )
    print("  exclusiveGroups:", {k: len(v["nodes"]) for k, v in exclusive_groups.items()})
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile a Darktide class spec into Vault JSON.")
    parser.add_argument("archetype", help="Class internal ID (e.g. veteran, zealot, psyker, ...)")
    args = parser.parse_args()
    return compile_class(args.archetype)


if __name__ == "__main__":
    raise SystemExit(main())
