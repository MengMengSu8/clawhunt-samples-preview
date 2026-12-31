#!/usr/bin/env python3
"""图标规范检查：XML 解析器逐项断言真实约束，不做字符串搜索。
检查：根节点 svg、viewBox="0 0 24 24"、stroke-width 数值=2、
stroke-linecap=round、stroke-linejoin=round、stroke=currentColor、
fill=none、文件名 kebab-case、重复文件（内容哈希）、空文件。"""
import hashlib, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ICON_DIR = Path(__file__).resolve().parent.parent / "03-reference" / "icons"

def check(path):
    errors = []
    data = path.read_bytes()
    if len(data) == 0:
        return ["空文件"]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*\.svg", path.name):
        errors.append(f"文件名非 kebab-case: {path.name}")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        return errors + [f"XML 解析失败: {e}"]
    tag = root.tag.rsplit("}", 1)[-1]
    if tag != "svg":
        errors.append(f"根节点不是 svg: {tag}")
    if root.get("viewBox") != "0 0 24 24":
        errors.append(f'viewBox != "0 0 24 24": {root.get("viewBox")!r}')
    sw = root.get("stroke-width")
    try:
        if float(sw) != 2.0:
            errors.append(f"stroke-width 数值 != 2: {sw!r}")
    except (TypeError, ValueError):
        errors.append(f"stroke-width 非数值: {sw!r}")
    if root.get("stroke-linecap") != "round":
        errors.append(f'stroke-linecap != "round": {root.get("stroke-linecap")!r}')
    if root.get("stroke-linejoin") != "round":
        errors.append(f'stroke-linejoin != "round": {root.get("stroke-linejoin")!r}')
    if root.get("stroke") != "currentColor":
        errors.append(f'stroke != "currentColor": {root.get("stroke")!r}')
    if root.get("fill") != "none":
        errors.append(f'fill != "none": {root.get("fill")!r}')
    if len(list(root)) == 0:
        errors.append("无子元素（空图标）")
    return errors

def main():
    files = sorted(ICON_DIR.glob("*.svg"))
    print(f"检查目录: {ICON_DIR}，共 {len(files)} 个 SVG")
    hashes = {}
    failed = 0
    for f in files:
        errs = check(f)
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        if h in hashes:
            errs.append(f"与 {hashes[h]} 内容重复")
        hashes[h] = f.name
        if errs:
            failed += 1
            print(f"{f.name}: FAIL " + "; ".join(errs))
        else:
            print(f"{f.name}: PASS viewBox/stroke-width=2/linecap=round/linejoin=round/currentColor/fill=none/根节点/文件名 全部断言通过")
    print(f"结果: {len(files)-failed}/{len(files)} PASS" + ("，ALL PASS" if failed == 0 else f"，{failed} 个失败"))
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
