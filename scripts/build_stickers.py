#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_stickers.py —— 表情包 / 贴纸拼版器

把一组单张贴纸图（PNG/JPG）按 N 列网格拼成一张"表情包包(sticker pack)"总览图。
常用于：角色多表情表情包、系列风格展示（敦煌 / 蒸汽朋克 / 国潮 …）、商店上架预览。

特性
- 自适应网格：指定列数，行数自动算。
- 等比缩放 + 居中放置到统一单元格，绝不拉伸变形。
- 可选圆角、单元格内留白、格间距、整体背景色。
- 透明背景(PNG alpha)优先保留。
- 自动导出 manifest 清单，记录每张图落在第几格，方便回填命名。

用法
  python3 scripts/build_stickers.py \
      --src ./stickers --out ./sheet.png \
      --cols 4 --cell 512 --gap 24 --pad 16 --bg white --round 48

依赖：Pillow (pip install pillow)
"""
import argparse
import os
import sys

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("缺少依赖 Pillow，请先执行: pip install pillow")


def load_images(src, order=None, exts=(".png", ".jpg", ".jpeg", ".webp")):
    if order:
        names = [n.strip() for n in order.split(",") if n.strip()]
        files = [os.path.join(src, n) for n in names]
    else:
        files = sorted(
            os.path.join(src, f) for f in os.listdir(src)
            if f.lower().endswith(exts)
        )
    items = []
    for fp in files:
        if not os.path.isfile(fp):
            print(f"[warn] 跳过不存在的文件: {fp}", file=sys.stderr)
            continue
        img = Image.open(fp)
        img.load()
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        items.append((os.path.basename(fp), img))
    return items


def fit_center(img, cell, pad):
    inner = max(1, cell - 2 * pad)
    w, h = img.size
    scale = min(inner / w, inner / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    resized = img.resize((nw, nh), Image.LANCZOS)
    ox = pad + (inner - nw) // 2
    oy = pad + (inner - nh) // 2
    return resized, ox, oy


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return mask


def parse_bg(bg):
    bg = bg.strip()
    if bg.lower() == "transparent":
        return None
    named = {"white": (255, 255, 255, 255), "black": (0, 0, 0, 255), "gray": (238, 238, 238, 255)}
    if bg.lower() in named:
        return named[bg.lower()]
    if bg.startswith("#"):
        h = bg[1:]
        if len(h) == 6:
            return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
        if len(h) == 8:
            return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4, 6))
    raise ValueError(f"无法识别背景色: {bg}（可用 white/black/gray/transparent 或 #RRGGBB/#RRGGBBAA）")


def build_sheet(items, cols, cell, gap, pad, bg, radius):
    n = len(items)
    rows = (n + cols - 1) // cols
    inner_w = cols * cell + (cols - 1) * gap
    inner_h = rows * cell + (rows - 1) * gap
    out_w, out_h = inner_w + 2 * gap, inner_h + 2 * gap
    bgc = bg if bg is not None else (255, 255, 255, 0)
    sheet = Image.new("RGBA", (out_w, out_h), bgc)
    positions = []
    for i, (name, img) in enumerate(items):
        r, c = divmod(i, cols)
        cx, cy = gap + c * (cell + gap), gap + r * (cell + gap)
        resized, ox, oy = fit_center(img, cell, pad)
        cell_layer = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        cell_layer.paste(resized, (ox, oy))
        if radius > 0:
            mask = rounded_mask((cell, cell), radius)
            cell_layer.putalpha(mask)
        sheet.alpha_composite(cell_layer, (cx, cy))
        positions.append((i, r + 1, c + 1, name))
    return sheet, positions


def main():
    ap = argparse.ArgumentParser(description="表情包 / 贴纸拼版器")
    ap.add_argument("--src", required=True, help="单张贴纸图所在目录")
    ap.add_argument("--out", required=True, help="输出拼版图路径(.png)")
    ap.add_argument("--cols", type=int, default=4, help="列数，默认4")
    ap.add_argument("--cell", type=int, default=512, help="单元格边长px，默认512")
    ap.add_argument("--gap", type=int, default=24, help="格间距/外边距px，默认24")
    ap.add_argument("--pad", type=int, default=16, help="单元格内留白px，默认16")
    ap.add_argument("--bg", default="white", help="背景：white/black/gray/transparent/#RRGGBB")
    ap.add_argument("--round", dest="radius", type=int, default=0, help="单元格圆角px，默认0")
    ap.add_argument("--order", default=None, help="逗号分隔文件名顺序，控制排列")
    ap.add_argument("--manifest", default=None, help="输出清单路径，默认 <out>.manifest.txt")
    args = ap.parse_args()

    if not os.path.isdir(args.src):
        sys.exit(f"源目录不存在: {args.src}")
    bg = parse_bg(args.bg)
    items = load_images(args.src, args.order)
    if not items:
        sys.exit("源目录里没有可用图片。")
    sheet, positions = build_sheet(items, args.cols, args.cell, args.gap, args.pad, bg, args.radius)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    if bg is None:
        sheet.save(args.out)
    else:
        bg_layer = Image.new("RGBA", sheet.size, bg)
        bg_layer.alpha_composite(sheet)
        bg_layer.convert("RGB").save(args.out)
    manifest = args.manifest or (args.out + ".manifest.txt")
    with open(manifest, "w", encoding="utf-8") as f:
        f.write(f"total={len(positions)} cols={args.cols} cell={args.cell}\n")
        for i, r, c, name in positions:
            f.write(f"index={i} row={r} col={c} file={name}\n")
    print(f"[ok] 拼版完成: {args.out} 尺寸={sheet.size[0]}x{sheet.size[1]} 张数={len(positions)}")
    print(f"[ok] 清单: {manifest}")


if __name__ == "__main__":
    main()
