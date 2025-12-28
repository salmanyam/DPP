#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析 C/C++ 项目中的堆分配 / 堆释放包装函数，并导出 CSV。

逻辑对应你的说明：

1. 扫描所有源文件，找到使用 malloc/calloc/mmap/new/new[] 以及 free/munmap/delete/delete[] 的函数。
2. 基于“形参参与 + 返回值模式”的规则，递归识别堆分配包装函数。
3. 基于“指针形参与 free/munmap/delete/delete[] + 返回值为 void 或 NULL/0”的规则，
   递归识别堆释放包装函数。
4. 输出 CSV，字段为：
   file, kind, function_name, function_start_line, function_end_line,
   called_alloc_or_free_functions, alloc_or_free_call_line_numbers
"""

import os
import re
import csv
import argparse
import collections
from typing import Dict, List, Tuple, Set, Any


# ----------------- 辅助：解析 C 风格函数 ----------------- #

def parse_c_functions(source: str) -> List[Dict[str, Any]]:
    """
    非常简陋的 C 函数解析器：
    - 找 pattern: <名字>(...) { ... }
    - 忽略 if/for/while/switch 等关键字
    - 不处理宏展开/复杂语法，只对普通 C 项目做启发式分析
    """
    line_starts = [0]
    for i, ch in enumerate(source):
        if ch == '\n':
            line_starts.append(i + 1)

    import bisect

    def line_no(pos: int) -> int:
        return bisect.bisect_right(line_starts, pos)

    funcs: List[Dict[str, Any]] = []
    n = len(source)
    i = 0
    keywords = {'if', 'for', 'while', 'switch', 'return', 'sizeof', 'case', 'else', 'do'}

    while i < n:
        if source[i] == '(':
            # 向左找函数名
            j = i - 1
            while j >= 0 and source[j].isspace():
                j -= 1
            while j >= 0 and source[j] in '*':
                j -= 1
            k = j
            while k >= 0 and (source[k].isalnum() or source[k] == '_'):
                k -= 1
            name = source[k + 1:j + 1]
            if not name or name in keywords:
                i += 1
                continue
            # 排除 obj.method / ptr->method
            if k >= 0 and source[k] in '.>':
                i += 1
                continue

            # 向右匹配参数括号
            depth_paren = 1
            p = i + 1
            while p < n and depth_paren > 0:
                if source[p] == '(':
                    depth_paren += 1
                elif source[p] == ')':
                    depth_paren -= 1
                p += 1
            if depth_paren != 0:
                i += 1
                continue

            # 找 '{'
            q = p
            while q < n and source[q].isspace():
                q += 1
            if q >= n or source[q] != '{':
                i += 1
                continue

            body_start = q
            depth_brace = 1
            r = body_start + 1
            while r < n and depth_brace > 0:
                if source[r] == '{':
                    depth_brace += 1
                elif source[r] == '}':
                    depth_brace -= 1
                r += 1
            body_end = r

            funcs.append({
                "name": name,
                "name_pos": k + 1,
                "start_line": line_no(k + 1),
                "body_start_pos": body_start,
                "end_line": line_no(body_end - 1),
                "body_end_pos": body_end,
            })
            i = body_end
        else:
            i += 1
    return funcs


def analyze_function_signature(source: str, func: Dict[str, Any]):
    """
    返回：
    - pointer_return: 返回类型是否包含 '*'
    - is_void_return: 返回类型是否是 void（允许 static/宏前缀）
    - param_names: 参数名字列表
    - pointer_params: 形参中指针参数名集合（声明部分带 '*'）
    - header: 函数头部文本（返回类型 + 名字 + 参数列表）
    """
    name_pos = func["name_pos"]
    ls = source.rfind('\n', 0, name_pos)
    if ls == -1:
        ls = 0
        prev_ls = -1
    else:
        prev_ls = source.rfind('\n', 0, ls)
    if prev_ls == -1:
        prev_ls = 0
    ret_line = source[prev_ls + 1:ls] if ls > 0 else source[:ls]
    pointer_return = '*' in ret_line

    stripped = ret_line.strip()
    # 关键修正：只要这一行里有 'void' 单词，且没 '*', 就认为是 void 返回
    is_void_return = bool(re.search(r'\bvoid\b', stripped)) and '*' not in stripped

    header_start = prev_ls + 1
    header_end = func["body_start_pos"]
    header = source[header_start:header_end]

    # 解析参数列表
    p1 = header.find('(')
    p2 = header.rfind(')')
    param_names: List[str] = []
    pointer_params: Set[str] = set()
    if p1 != -1 and p2 != -1 and p2 > p1:
        params_str = header[p1 + 1:p2]
        params_str_clean = re.sub(r'/\*.*?\*/', '', params_str, flags=re.S)
        for part in params_str_clean.split(','):
            part = part.strip()
            if not part or part == 'void' or part == '...':
                continue
            part_no_default = part.split('=')[0].strip()
            # 粗糙匹配： [声明部分][名字][数组后缀]
            m = re.search(r'(.*?)([A-Za-z_]\w*)(\s*(\[[^\]]*\])?\s*)$', part_no_default)
            if not m:
                continue
            decl = m.group(1)
            name = m.group(2)
            param_names.append(name)
            if '*' in decl:
                pointer_params.add(name)

    return pointer_return, is_void_return, param_names, pointer_params, header


def get_body_text(source: str, func: Dict[str, Any]) -> str:
    return source[func["body_start_pos"]:func["body_end_pos"]]


def find_return_exprs(body_text: str) -> List[str]:
    """
    返回所有 'return xxx;' 中的 xxx（去掉末尾分号）
    对 void 函数中 'return;'，我们会得到空字符串 ""。
    """
    return [m.group(1).strip() for m in re.finditer(r'\breturn\b([^;]*);', body_text)]


# ----------------- 主分析逻辑 ----------------- #

def collect_functions_and_calls(root: str):
    """
    扫描 root 下所有 .c/.cc/.cpp/.h/.hpp 文件，
    返回：
    - file_texts: {file_path: text}
    - funcs_by_file: {file_path: [func_desc, ...]}
    - calls_by_func: {(file,fname,sline,eline): [call_site, ...]}
      其中 call_site = {"file","line","callee","line_text"}
    """
    src_files: List[str] = []
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if any(fn.endswith(ext) for ext in [".c", ".cc", ".cpp", ".cxx", ".C", ".h", ".hpp"]):
                src_files.append(os.path.join(dirpath, fn))

    file_texts: Dict[str, str] = {}
    funcs_by_file: Dict[str, List[Dict[str, Any]]] = {}
    calls_by_func: Dict[Tuple[str, str, int, int], List[Dict[str, Any]]] = collections.defaultdict(list)

    control_keywords = {'if', 'for', 'while', 'switch', 'return', 'sizeof', 'case', 'else', 'do'}

    for path in src_files:
        text = open(path, 'r', errors='ignore').read()
        file_texts[path] = text
        funcs = parse_c_functions(text)
        funcs_by_file[path] = funcs

        # 建立行号 -> 函数 映射
        line_to_func: Dict[int, Dict[str, Any]] = {}
        for f in funcs:
            for ln in range(f["start_line"], f["end_line"] + 1):
                line_to_func.setdefault(ln, f)

        lines = text.splitlines()
        for ln, line in enumerate(lines, 1):
            func = line_to_func.get(ln)
            if not func:
                continue
            key = (path, func["name"], func["start_line"], func["end_line"])

            # 1) 识别普通函数调用：identifier(...)
            for m in re.finditer(r'\b([A-Za-z_]\w*)\s*\(', line):
                callee = m.group(1)
                if callee in control_keywords:
                    continue
                calls_by_func[key].append({
                    "file": path,
                    "line": ln,
                    "callee": callee,
                    "line_text": line,
                })

            # 2) 简单识别 C++ new / delete 关键字
            if re.search(r'\bnew\b', line):
                calls_by_func[key].append({
                    "file": path,
                    "line": ln,
                    "callee": "new",
                    "line_text": line,
                })
            if re.search(r'\bdelete\b', line):
                calls_by_func[key].append({
                    "file": path,
                    "line": ln,
                    "callee": "delete",
                    "line_text": line,
                })

    return file_texts, funcs_by_file, calls_by_func


# ---------- 规则 2：递归识别堆分配（包装）函数 ---------- #

ALLOC_LIBS = {"malloc", "calloc", "mmap", "new"}  # new/new[] 简单视为 "new"

def is_alloc_wrapper(source: str,
                     func: Dict[str, Any],
                     alloc_calls: List[Dict[str, Any]],
                     alloc_callees: Set[str]) -> bool:
    """
    判断一个函数是否为“堆分配包装函数”（包括多层包装），规则对应你给的第 2 步。
    """
    pointer_return, is_void_return, param_names, pointer_params, header = analyze_function_signature(source, func)
    # 1. 返回类型必须是指针
    if not pointer_return:
        return False
    # 2. 必须有形参
    if not param_names:
        return False
    # 3. 必须调用至少一个“已知分配函数”
    if not alloc_calls:
        return False

    # 4. 至少一个形参出现在这些分配相关调用的实参中
    param_used = False
    for cs in alloc_calls:
        line = cs["line_text"]
        for p in param_names:
            if re.search(r'\b' + re.escape(p) + r'\b', line):
                param_used = True
                break
        if param_used:
            break
    if not param_used:
        return False

    body = get_body_text(source, func)
    return_exprs = find_return_exprs(body)
    if not return_exprs:
        return False

    # 5. 找到由分配函数返回值赋值的局部变量
    assigned_vars: Set[str] = set()
    for cs in alloc_calls:
        line = cs["line_text"]
        callee = cs["callee"]

        if callee == "new":
            # 支持形如 p = new Type(...)
            m = re.search(r'([A-Za-z_]\w*)\s*=\s*.*\bnew\b', line)
        else:
            m = re.search(r'([A-Za-z_]\w*)\s*=\s*.*\b' + re.escape(callee) + r'\s*\(', line)

        if m:
            assigned_vars.add(m.group(1))

    # 6. 返回值模式：NULL / 0 / (type)0 / 直接返回分配调用 / 返回上面赋值的指针变量
    for expr in return_exprs:
        expr_strip = expr.strip()
        # NULL / null / 0 / (type)0
        if expr_strip in ("NULL", "null", "0"):
            return True
        if re.fullmatch(r'\([^)]*\)\s*0', expr_strip):
            return True

        # 直接 return malloc(...)/calloc(...)/mmap(...)/new ...
        for callee in alloc_callees:
            if callee == "new":
                if re.search(r'\bnew\b', expr_strip):
                    return True
            else:
                if re.search(r'\b' + re.escape(callee) + r'\s*\(', expr_strip):
                    return True

        # return var; 其中 var 之前被赋值为分配调用结果
        for v in assigned_vars:
            if re.fullmatch(r'\**\s*' + re.escape(v) + r'\s*', expr_strip):
                return True

    return False


def find_all_alloc_wrappers(file_texts, funcs_by_file, calls_by_func):
    """
    递归找出所有堆分配包装函数，返回：
    - alloc_wrappers: {key: True}
    - final_alloc_callees: 所有被视为“分配函数”的名字集合（基础库 + 包装函数）
    """
    known_alloc_callees: Set[str] = set(ALLOC_LIBS)
    alloc_wrappers: Dict[Tuple[str, str, int, int], bool] = {}

    changed = True
    while changed:
        changed = False
        for key, callsites in calls_by_func.items():
            if key in alloc_wrappers:
                continue
            file_path, fname, sline, eline = key
            source = file_texts[file_path]
            alloc_calls = [cs for cs in callsites if cs["callee"] in known_alloc_callees]
            if not alloc_calls:
                continue
            func_obj = None
            for f in funcs_by_file[file_path]:
                if f["name"] == fname and f["start_line"] == sline:
                    func_obj = f
                    break
            if func_obj is None:
                continue
            if is_alloc_wrapper(source, func_obj, alloc_calls, known_alloc_callees):
                alloc_wrappers[key] = True
                known_alloc_callees.add(fname)
                changed = True

    return alloc_wrappers, known_alloc_callees


# ---------- 规则 3：递归识别堆释放（包装）函数 ---------- #

FREE_LIBS = {"free", "munmap", "delete"}  # delete/delete[] 简单视为 "delete"

def is_null_like(expr: str) -> bool:
    """
    判定返回表达式是否“NULL/0 风格”：
    - NULL, null, 0
    - (type)0
    """
    expr_strip = expr.strip()
    if expr_strip in ("NULL", "null", "0"):
        return True
    if re.fullmatch(r'\([^)]*\)\s*0', expr_strip):
        return True
    return False


def is_free_wrapper(source: str,
                    func: Dict[str, Any],
                    free_calls: List[Dict[str, Any]],
                    free_callees: Set[str]) -> bool:
    """
    判断函数是否为“堆释放包装函数”，对应你最新的第 3 步规则：
    - 使用 free/munmap/delete 等释放原语或其包装函数；
    - 存在指针形参参与这些释放调用；
    - 返回类型：
      * 要么是 void（不能出现 'return expr;'），
      * 要么所有返回值都是 NULL/0/(type)0。
    - 且绝不会返回指针/非零常数/其他值。
    """
    pointer_return, is_void_return, param_names, pointer_params, header = analyze_function_signature(source, func)

    # 1. 返回类型不能是指针（避免把分配包装函数误判为释放包装函数）
    if pointer_return:
        return False
    # 2. 必须有形参
    if not param_names:
        return False
    # 3. 必须有 free/munmap/delete 或其包装函数调用
    if not free_calls:
        return False
    # 4. 必须有“指针形参”
    if not pointer_params:
        return False

    # 5. 至少一个指针形参与释放调用有关
    param_used = False
    for cs in free_calls:
        line = cs["line_text"]
        for p in pointer_params:
            if re.search(r'\b' + re.escape(p) + r'\b', line):
                param_used = True
                break
        if param_used:
            break
    if not param_used:
        return False

    # 6. 返回值模式
    body = get_body_text(source, func)
    return_exprs = find_return_exprs(body)

    if is_void_return:
        # void 函数允许没有 return，或只有 'return;'
        for expr in return_exprs:
            if expr.strip() != "":
                # void 函数里出现 'return something;' 视为非包装函数
                return False
        return True
    else:
        # 非 void：必须至少有一个 return，且所有 return expr 必须是 NULL/0
        if not return_exprs:
            return False
        for expr in return_exprs:
            if not is_null_like(expr):
                return False
        return True


def find_all_free_wrappers(file_texts, funcs_by_file, calls_by_func,
                           alloc_wrappers: Dict[Tuple[str, str, int, int], bool]):
    """
    递归找出所有堆释放包装函数。
    注意：已经是 alloc_wrappers 的函数不会再被标记成 free_wrappers。
    """
    known_free_callees: Set[str] = set(FREE_LIBS)
    free_wrappers: Dict[Tuple[str, str, int, int], bool] = {}

    changed = True
    while changed:
        changed = False
        for key, callsites in calls_by_func.items():
            # 不允许一个函数同时是 alloc-wrapper 和 free-wrapper
            if key in free_wrappers or key in alloc_wrappers:
                continue
            file_path, fname, sline, eline = key
            source = file_texts[file_path]
            free_calls = [cs for cs in callsites if cs["callee"] in known_free_callees]
            if not free_calls:
                continue
            func_obj = None
            for f in funcs_by_file[file_path]:
                if f["name"] == fname and f["start_line"] == sline:
                    func_obj = f
                    break
            if func_obj is None:
                continue
            if is_free_wrapper(source, func_obj, free_calls, known_free_callees):
                free_wrappers[key] = True
                known_free_callees.add(fname)
                changed = True

    return free_wrappers, known_free_callees


# ----------------- CSV 输出 ----------------- #

def write_csv(output_csv: str,
              root: str,
              calls_by_func,
              alloc_wrappers,
              free_wrappers,
              final_alloc_callees,
              final_free_callees):
    """
    输出 CSV：
    file, kind, function_name, function_start_line, function_end_line,
    called_alloc_or_free_functions, alloc_or_free_call_line_numbers
    """
    with open(output_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "file",
            "kind",
            "function_name",
            "function_start_line",
            "function_end_line",
            "called_alloc_or_free_functions",
            "alloc_or_free_call_line_numbers",
        ])

        # 分配包装函数
        for key in sorted(alloc_wrappers.keys()):
            file_path, fname, sline, eline = key
            rel_file = os.path.relpath(file_path, root)
            all_calls = calls_by_func.get(key, [])
            alloc_calls_final = [cs for cs in all_calls
                                 if cs["callee"] in final_alloc_callees]
            callees = sorted({cs["callee"] for cs in alloc_calls_final})
            lines = sorted({cs["line"] for cs in alloc_calls_final})
            writer.writerow([
                rel_file,
                "alloc",
                fname,
                sline,
                eline,
                ";".join(callees),
                ";".join(str(ln) for ln in lines),
            ])

        # 释放包装函数
        for key in sorted(free_wrappers.keys()):
            file_path, fname, sline, eline = key
            rel_file = os.path.relpath(file_path, root)
            all_calls = calls_by_func.get(key, [])
            free_calls_final = [cs for cs in all_calls
                                if cs["callee"] in final_free_callees]
            callees = sorted({cs["callee"] for cs in free_calls_final})
            lines = sorted({cs["line"] for cs in free_calls_final})
            writer.writerow([
                rel_file,
                "free",
                fname,
                sline,
                eline,
                ";".join(callees),
                ";".join(str(ln) for ln in lines),
            ])


# ----------------- main ----------------- #

def main():
    ap = argparse.ArgumentParser(
        description="递归分析堆分配/释放包装函数，并导出 CSV。"
    )
    ap.add_argument("root", help="项目根目录（包含源码）")
    ap.add_argument("-o", "--output", default="heap_alloc_free_functions.csv",
                    help="输出 CSV 路径（默认：heap_alloc_free_functions.csv）")
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    output_csv = os.path.abspath(args.output)

    print(f"[+] 扫描源码目录: {root}")
    file_texts, funcs_by_file, calls_by_func = collect_functions_and_calls(root)

    print("[+] 递归识别堆分配包装函数 (alloc wrappers)...")
    alloc_wrappers, final_alloc_callees = find_all_alloc_wrappers(
        file_texts, funcs_by_file, calls_by_func
    )
    print(f"    -> 找到堆分配包装函数 {len(alloc_wrappers)} 个")
    print(f"    -> 分配函数集合大小（库函数 + 包装函数）：{len(final_alloc_callees)}")

    print("[+] 递归识别堆释放包装函数 (free wrappers)...")
    free_wrappers, final_free_callees = find_all_free_wrappers(
        file_texts, funcs_by_file, calls_by_func, alloc_wrappers
    )
    print(f"    -> 找到堆释放包装函数 {len(free_wrappers)} 个")
    print(f"    -> 释放函数集合大小（库函数 + 包装函数）：{len(final_free_callees)}")

    print(f"[+] 写出 CSV: {output_csv}")
    write_csv(output_csv, root, calls_by_func,
              alloc_wrappers, free_wrappers,
              final_alloc_callees, final_free_callees)
    print("[+] 完成。")


if __name__ == "__main__":
    main()
