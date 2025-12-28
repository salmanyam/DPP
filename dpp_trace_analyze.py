#!/usr/bin/env python3
import argparse
import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set, Tuple


TRACE_RE = re.compile(r"^DPP_TRACE\s+(\d+)\s+(\d+)\s*$")
DEFINE_RE = re.compile(r"^\s*define\b.*@([^(\s]+)\(")
LABEL_RE = re.compile(r"^\s*([A-Za-z$._][A-Za-z0-9$._-]*|[0-9]+):\s*(;.*)?$")
LOAD_RE = re.compile(r"^\s*(%[A-Za-z0-9$._-]+)\s*=\s*load\b.*,\s*.*\*\s*(%[A-Za-z0-9$._-]+)\b")
STORE_RE = re.compile(r"^\s*store\b.*\s(%[A-Za-z0-9$._-]+|null)\s*,\s*.*\*\s*(%[A-Za-z0-9$._-]+)\b")
CALL_ASSIGNED_RE = re.compile(r"^\s*(%[A-Za-z0-9$._-]+)\s*=\s*call\b.*@([^(\s]+)\(")
CALL_VOID_RE = re.compile(r"^\s*call\b.*@([^(\s]+)\(")


@dataclass(frozen=True)
class BlockId:
    func_id: int
    bb_index: int


@dataclass
class Finding:
    kind: str  # "DF" or "UAF" or "INTRA"
    life_id: int
    trace_line: int
    block: BlockId
    function_name: str = ""
    bb_name: str = ""
    detail: str = ""


def read_bb_map(path: str) -> Dict[BlockId, Tuple[str, str]]:
    result: Dict[BlockId, Tuple[str, str]] = {}
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            block = BlockId(int(row["funcId"]), int(row["bbIndex"]))
            result[block] = (row.get("functionName", "") or "", row.get("bbName", "") or "")
    return result


def read_lifespan(path: str) -> Dict[BlockId, Dict[int, Set[str]]]:
    block_events: Dict[BlockId, Dict[int, Set[str]]] = defaultdict(lambda: defaultdict(set))
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            life_id = int(row["lifeId"])
            kind = (row["eventKind"] or "").strip().upper()
            block = BlockId(int(row["funcId"]), int(row["bbIndex"]))
            if kind:
                block_events[block][life_id].add(kind)
    return block_events


def read_trace(path: str, start_line: int = 1, end_line: int = 0) -> List[Tuple[int, BlockId]]:
    out: List[Tuple[int, BlockId]] = []
    with open(path) as f:
        for line_no, line in enumerate(f, 1):
            if line_no < start_line:
                continue
            if end_line and line_no > end_line:
                break
            m = TRACE_RE.match(line.strip())
            if not m:
                continue
            out.append((line_no, BlockId(int(m.group(1)), int(m.group(2)))))
    return out


def _split_function_blocks(function_lines: List[str]) -> List[List[str]]:
    # A function body starts with "define ... {" and ends with "}".
    # The entry block has no explicit label, and subsequent blocks have "<label>:".
    blocks: List[List[str]] = []
    current: List[str] = []
    in_body = False
    for line in function_lines:
        if line.lstrip().startswith("define "):
            in_body = True
            continue
        if not in_body:
            continue
        if line.strip() == "}":
            break
        if LABEL_RE.match(line):
            if current:
                blocks.append(current)
            current = [line]
        else:
            current.append(line)
    if current:
        blocks.append(current)
    return blocks


def _read_ir_functions(ir_path: str, needed_funcs: Set[str]) -> Dict[str, List[List[str]]]:
    functions: Dict[str, List[str]] = {}
    current_name: Optional[str] = None
    current_lines: List[str] = []
    brace_depth = 0

    def flush() -> None:
        nonlocal current_name, current_lines, brace_depth
        if current_name and current_name in needed_funcs:
            functions[current_name] = list(current_lines)
        current_name = None
        current_lines = []
        brace_depth = 0

    with open(ir_path, errors="ignore") as f:
        for line in f:
            if current_name is None:
                m = DEFINE_RE.match(line)
                if not m:
                    continue
                name = m.group(1)
                current_name = name
                current_lines = [line.rstrip("\n")]
                brace_depth = line.count("{") - line.count("}")
                continue

            current_lines.append(line.rstrip("\n"))
            brace_depth += line.count("{") - line.count("}")
            if brace_depth == 0:
                flush()

    flush()
    return {name: _split_function_blocks(lines) for name, lines in functions.items()}


@dataclass
class RedefRule:
    # A redefinition block that frees a slot then stores a new alloc into the same slot.
    slot: str
    free_lives: Set[int]
    alloc_lives: Set[int]
    free_before_alloc: bool
    free_pos: int
    store_pos: int
    stored_reg: str
    stored_callee: str


def _infer_redef_rule_for_block(
    block_lines: List[str],
) -> Optional[Tuple[str, bool, int, int, str, str]]:
    """
    Detect pattern inside a basic block:
      %x = load ..., ...** %slot
      call void @*_free(... %x ...)
      %y = call ... @*(...)
      store ... %y, ...** %slot
    Returns (slot, free_before_alloc, free_pos, store_pos, stored_reg, stored_callee) if found.
    """
    reg_from_load: Dict[str, str] = {}
    call_result_regs: Set[str] = set()
    call_reg_to_name: Dict[str, str] = {}

    free_ops: List[Tuple[int, str]] = []   # (pos, slot)
    store_ops: List[Tuple[int, str, str]] = []  # (pos, slot, valRegOrNull)

    for pos, line in enumerate(block_lines):
        m = LOAD_RE.match(line)
        if m:
            reg_from_load[m.group(1)] = m.group(2)
            continue

        m = CALL_ASSIGNED_RE.match(line)
        if m:
            reg = m.group(1)
            call_result_regs.add(reg)
            call_reg_to_name[reg] = m.group(2)
            continue

        m = STORE_RE.match(line)
        if m:
            val = m.group(1)
            slot = m.group(2)
            store_ops.append((pos, slot, val))
            continue

        # crude free-call detection: callee name contains "free" and arg is a reg loaded from a slot
        m = CALL_VOID_RE.match(line)
        if m and "free" in m.group(1):
            # attempt to find a %reg token used in call
            regs = re.findall(r"%[A-Za-z0-9$._-]+", line)
            for r in regs:
                slot = reg_from_load.get(r)
                if slot:
                    free_ops.append((pos, slot))
                    break

    # Find a slot where a free happens before a store of a call result to same slot.
    matches: List[Tuple[str, int, int, str, str]] = []
    for free_pos, free_slot in free_ops:
        for store_pos, store_slot, store_val in store_ops:
            if store_slot != free_slot:
                continue
            if store_pos <= free_pos:
                continue
            if store_val == "null":
                continue
            if store_val not in call_result_regs:
                continue
            callee = call_reg_to_name.get(store_val, "")
            if not callee:
                continue
            # Ensure the stored value looks like allocation-ish to reduce false matches.
            if ("new" not in callee) and ("alloc" not in callee) and ("malloc" not in callee):
                continue
            matches.append((free_slot, free_pos, store_pos, store_val, callee))

    # Be strict: only accept blocks with exactly one matched chain, otherwise ambiguous.
    if len(matches) != 1:
        return None
    slot, free_pos, store_pos, stored_reg, stored_callee = matches[0]
    return slot, True, free_pos, store_pos, stored_reg, stored_callee

    return None


def build_redef_rules(
    ir_path: str,
    bb_map: Dict[BlockId, Tuple[str, str]],
    block_events: Dict[BlockId, Dict[int, Set[str]]],
) -> Dict[BlockId, RedefRule]:
    # Candidate blocks are those that include FREE and ALLOC for some lifespans.
    candidates: List[Tuple[BlockId, str, Set[int], Set[int]]] = []
    needed_funcs: Set[str] = set()
    for block, per_life in block_events.items():
        alloc_lives = {life for life, kinds in per_life.items() if "ALLOC" in kinds}
        free_lives = {life for life, kinds in per_life.items() if "FREE" in kinds}
        if not alloc_lives or not free_lives:
            continue
        func_name, _ = bb_map.get(block, ("", ""))
        if not func_name:
            continue
        candidates.append((block, func_name, free_lives, alloc_lives))
        needed_funcs.add(func_name)

    if not candidates:
        return {}

    ir_funcs = _read_ir_functions(ir_path, needed_funcs)
    rules: Dict[BlockId, RedefRule] = {}
    for block, func_name, free_lives, alloc_lives in candidates:
        blocks = ir_funcs.get(func_name)
        if not blocks:
            continue
        if block.bb_index < 0 or block.bb_index >= len(blocks):
            continue
        block_lines = blocks[block.bb_index]
        inferred = _infer_redef_rule_for_block(block_lines)
        if not inferred:
            continue
        slot, free_before_alloc, free_pos, store_pos, stored_reg, stored_callee = inferred

        # Be strict about life pairing: if multiple alloc/free lives map to this block,
        # we cannot reliably decide which one corresponds to this slot overwrite.
        if len(alloc_lives) != 1 or len(free_lives) != 1:
            continue

        rules[block] = RedefRule(
            slot=slot,
            free_lives=set(free_lives),
            alloc_lives=set(alloc_lives),
            free_before_alloc=free_before_alloc,
            free_pos=free_pos,
            store_pos=store_pos,
            stored_reg=stored_reg,
            stored_callee=stored_callee,
        )
    return rules


def analyze(
    trace: List[Tuple[int, BlockId]],
    bb_map: Dict[BlockId, Tuple[str, str]],
    block_events: Dict[BlockId, Dict[int, Set[str]]],
    focus_life_ids: Optional[Set[int]] = None,
    max_findings: int = 50,
    redef_rules: Optional[Dict[BlockId, RedefRule]] = None,
) -> Tuple[List[Finding], Dict[int, Dict[str, int]]]:
    # status per lifeId: UNSEEN -> ALLOC -> FREE -> (ALLOC resets)
    status: Dict[int, str] = defaultdict(lambda: "UNSEEN")
    counts: Dict[int, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    findings_by_kind: Dict[str, List[Finding]] = defaultdict(list)
    superseded: Dict[int, int] = {}

    def add_finding(f: Finding) -> None:
        bucket = findings_by_kind[f.kind]
        if max_findings <= 0 or len(bucket) < max_findings:
            bucket.append(f)

    def canonical_life(life_id: int) -> int:
        # Follow superseded chain.
        cur = life_id
        seen: Set[int] = set()
        while cur in superseded and cur not in seen:
            seen.add(cur)
            cur = superseded[cur]
        return cur

    for trace_line, block in trace:
        per_life = block_events.get(block)
        if not per_life:
            continue

        func_name, bb_name = bb_map.get(block, ("", ""))

        rule = redef_rules.get(block) if redef_rules else None

        # Build per-block deduplicated events, optionally canonicalizing lifeIds.
        events: Dict[int, Set[str]] = defaultdict(set)
        for life_id, kinds in per_life.items():
            if focus_life_ids is not None and life_id not in focus_life_ids:
                continue
            eff_life = canonical_life(life_id) if redef_rules else life_id
            events[eff_life].update(kinds)

        # Determine event processing order for this block.
        # Default: ALLOC -> USE -> FREE (conservative for DF).
        # If this is a detected redefinition block, and IR suggests FREE happens before ALLOC,
        # process FREE first, then ALLOC, then USE to match the in-block semantics.
        is_redef_block = bool(rule and rule.free_before_alloc)
        ordered_kinds = ["FREE", "ALLOC", "USE"] if is_redef_block else ["ALLOC", "USE", "FREE"]

        for life_id, kinds in events.items():
            # If this is a redefinition block, suppress USE for the old (freed) life:
            # the slot is overwritten with a new allocation in the same block, so block-level USE
            # attribution is ambiguous and frequently over-approximated.
            if rule and life_id in rule.free_lives and life_id not in rule.alloc_lives:
                if "USE" in kinds:
                    kinds = set(k for k in kinds if k != "USE")

            # Intra-block ambiguity: USE and FREE in the same basic block for same life.
            if "USE" in kinds and "FREE" in kinds:
                counts[life_id]["intra_use_free_blocks_hit"] += 1
                add_finding(
                    Finding(
                        kind="INTRA",
                        life_id=life_id,
                        trace_line=trace_line,
                        block=block,
                        function_name=func_name,
                        bb_name=bb_name,
                        detail="同一基本块同时标记为USE和FREE（块级插桩无法区分块内先后）",
                    )
                )

            for k in ordered_kinds:
                if k not in kinds:
                    continue
                if k == "ALLOC":
                    status[life_id] = "ALLOC"
                    counts[life_id]["alloc_hits"] += 1
                elif k == "USE":
                    counts[life_id]["use_hits"] += 1
                    # Conservative: if a block is both USE and FREE for this life, we can't
                    # determine in-block order from block-entry traces; don't report UAF here.
                    if status[life_id] == "FREE" and not ("FREE" in kinds and "USE" in kinds):
                        counts[life_id]["uaf_hits"] += 1
                        add_finding(
                            Finding(
                                kind="UAF",
                                life_id=life_id,
                                trace_line=trace_line,
                                block=block,
                                function_name=func_name,
                                bb_name=bb_name,
                                detail="FREE 之后再次进入 USE 块",
                            )
                        )
                elif k == "FREE":
                    counts[life_id]["free_hits"] += 1
                    if status[life_id] == "FREE":
                        counts[life_id]["df_hits"] += 1
                        add_finding(
                            Finding(
                                kind="DF",
                                life_id=life_id,
                                trace_line=trace_line,
                                block=block,
                                function_name=func_name,
                                bb_name=bb_name,
                                detail="FREE 之后再次进入 FREE 块（无中间 ALLOC）",
                            )
                        )
                    elif status[life_id] == "UNSEEN":
                        counts[life_id]["free_before_alloc_hits"] += 1
                    status[life_id] = "FREE"

        # Apply redefinition rule after processing this block: old lives are superseded by new lives.
        if rule:
            if rule.alloc_lives:
                # Choose a single representative new-life id to merge into (stable).
                new_life = min(rule.alloc_lives)
                new_life = canonical_life(new_life)
                for old in rule.free_lives:
                    old_eff = canonical_life(old)
                    if old_eff != new_life:
                        superseded[old_eff] = new_life

    # Flatten buckets while keeping per-kind chronological order.
    flat: List[Finding] = []
    for kind in ("DF", "UAF", "INTRA"):
        flat.extend(findings_by_kind.get(kind, []))
    return flat, counts


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(
        description=(
            "根据 DPP_TRACE 日志 + bb_map.csv + lifespan.csv 检测 double-free(UAF/DF)。"
            "注意：当前是基本块级事件映射，UAF 可能存在误报。"
        )
    )
    ap.add_argument("--trace", required=True, help="运行时日志，例如 cf-dpp-trace.log")
    ap.add_argument("--bb-map", required=True, help="bb_map.csv: funcId,bbIndex,functionName,bbName")
    ap.add_argument("--lifespan", required=True, help="lifespan.csv: lifeId,eventKind,funcId,bbIndex")
    ap.add_argument(
        "--ir",
        default="",
        help=(
            "可选：输入原始 LLVM IR(.ll) 用于识别“同一块内 free(old)+alloc(new) 覆盖同一变量”的重定义，"
            "以减少 DF/UAF 误报（例如 _zip_dirent_read 的 buffer 重分配场景）。"
        ),
    )
    ap.add_argument("--life", action="append", type=int, default=[], help="只分析指定 lifeId，可重复")
    ap.add_argument("--start-line", type=int, default=1, help="只分析 trace 从该行开始（用于日志追加导致的多次运行）")
    ap.add_argument("--end-line", type=int, default=0, help="只分析 trace 到该行结束（0 表示到文件末尾）")
    ap.add_argument("--max", type=int, default=50, help="最多打印多少条发现（0 表示不限制，默认50）")
    ap.add_argument("--only", choices=["df", "uaf", "all"], default="all", help="只输出 DF / UAF / 全部")
    ap.add_argument("--out-csv", default="", help="将匹配的发现输出为 CSV（不为空则写入）")
    ap.add_argument("--summary-csv", default="", help="将匹配的发现按 (lifeId,block) 聚合输出为 CSV（不为空则写入）")
    args = ap.parse_args(argv)

    bb_map = read_bb_map(args.bb_map)
    block_events = read_lifespan(args.lifespan)
    trace = read_trace(args.trace, start_line=args.start_line, end_line=args.end_line)

    redef_rules: Optional[Dict[BlockId, RedefRule]] = None
    if args.ir:
        redef_rules = build_redef_rules(args.ir, bb_map, block_events)
        print(f"redef_blocks={len(redef_rules)} (ir={args.ir})")
        if redef_rules:
            # Print a small preview for debugging.
            sample = list(redef_rules.items())[:5]
            for b, r in sample:
                fn, _ = bb_map.get(b, ("", ""))
                print(
                    f"  redef block=({b.func_id},{b.bb_index}) {fn} slot={r.slot} "
                    f"freeLives={sorted(r.free_lives)} allocLives={sorted(r.alloc_lives)} "
                    f"chain=free@{r.free_pos}->store@{r.store_pos} callee={r.stored_callee}"
                )
        print()

    focus = set(args.life) if args.life else None
    findings, counts = analyze(
        trace=trace,
        bb_map=bb_map,
        block_events=block_events,
        focus_life_ids=focus,
        max_findings=args.max,
        redef_rules=redef_rules,
    )

    # Summarize totals
    total_df = sum(c.get("df_hits", 0) for c in counts.values())
    total_uaf = sum(c.get("uaf_hits", 0) for c in counts.values())
    total_intra = sum(c.get("intra_use_free_blocks_hit", 0) for c in counts.values())

    print(f"trace_entries={len(trace)} mapped_blocks={len(block_events)} lifespans={len(counts)}")
    print(f"DF_hits={total_df} UAF_hits={total_uaf} INTRA_USE_FREE_hits={total_intra}")
    print()

    def want(f: Finding) -> bool:
        if args.only == "all":
            return True
        if args.only == "df":
            return f.kind == "DF"
        if args.only == "uaf":
            return f.kind == "UAF"
        return True

    printed = 0
    rows_for_csv: List[Finding] = []
    for f in findings:
        if not want(f):
            continue
        printed += 1
        rows_for_csv.append(f)
        print(
            f"{printed:03d} {f.kind} lifeId={f.life_id} traceLine={f.trace_line} "
            f"block=({f.block.func_id},{f.block.bb_index}) {f.function_name}:{f.bb_name} {f.detail}"
        )

    if printed == 0:
        print("no findings matched filter")

    if args.out_csv:
        with open(args.out_csv, "w", newline="") as fp:
            w = csv.writer(fp)
            w.writerow(
                [
                    "kind",
                    "lifeId",
                    "traceLine",
                    "funcId",
                    "bbIndex",
                    "functionName",
                    "bbName",
                    "detail",
                ]
            )
            for f in rows_for_csv:
                w.writerow(
                    [
                        f.kind,
                        f.life_id,
                        f.trace_line,
                        f.block.func_id,
                        f.block.bb_index,
                        f.function_name,
                        f.bb_name,
                        f.detail,
                    ]
                )

    if args.summary_csv and rows_for_csv:
        agg: Dict[Tuple[str, int, int, int], Dict[str, int]] = {}
        meta: Dict[Tuple[str, int, int, int], Tuple[str, str]] = {}
        for f in rows_for_csv:
            k = (f.kind, f.life_id, f.block.func_id, f.block.bb_index)
            if k not in agg:
                agg[k] = {"hits": 0, "firstTraceLine": f.trace_line}
                meta[k] = (f.function_name, f.bb_name)
            agg[k]["hits"] += 1
            agg[k]["firstTraceLine"] = min(agg[k]["firstTraceLine"], f.trace_line)

        rows = []
        for k, v in agg.items():
            kind, life, func, bb = k
            fn, bbn = meta.get(k, ("", ""))
            rows.append((kind, life, func, bb, fn, bbn, v["hits"], v["firstTraceLine"]))
        rows.sort(key=lambda x: (x[0], x[1], -x[6], x[2], x[3]))

        with open(args.summary_csv, "w", newline="") as fp:
            w = csv.writer(fp)
            w.writerow(
                ["kind", "lifeId", "funcId", "bbIndex", "functionName", "bbName", "hits", "firstTraceLine"]
            )
            w.writerows(rows)

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
