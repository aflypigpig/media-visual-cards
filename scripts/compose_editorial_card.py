#!/usr/bin/env python3
"""Compose warm cream dot-grid editorial cards from real screenshots and run text-only visual QA.

Subcommands:
  tweet-card        Frame a real tweet/social screenshot with structured takeaway cards.
  desktop-showcase  Frame a real desktop/UI screenshot with pixel-precise mosaic privacy masks
                    and bottom zoom callout cards.
  qa-inspect        Convert images to lightweight temp JPEGs and run text-only visual QA via
                    gemini-image-mcp via GEMINI_IMAGE_MCP_BIN or PATH (inspect_images, paths parameter).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Unified editorial design tokens (暖米纸点阵手绘编辑部风)
BG_CREAM = (247, 244, 237)      # #F7F4ED
DOT_GRAY = (220, 215, 205)      # #DCD7CD
INK_DARK = (31, 36, 41)         # #1F2429
TEXT_BODY = (40, 46, 52)
TEXT_MUTED = (100, 108, 116)    # #646C74
CARD_WHITE = (255, 255, 255)
BORDER_LIGHT = (218, 222, 226)

ACCENT_PRESETS: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "red": ((217, 79, 61), (253, 242, 240)),
    "amber": ((217, 130, 43), (254, 247, 236)),
    "teal": ((42, 140, 122), (237, 247, 244)),
    "navy": ((44, 90, 160), (239, 244, 252)),
    "ink": ((42, 48, 54), (245, 246, 248)),
}

MCP_BIN = os.environ.get(
    "GEMINI_IMAGE_MCP_BIN",
    shutil.which("gemini-image-mcp")
    or os.path.expanduser("~/.local/bin/gemini-image-mcp")
)


def pick_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc" if bold else "/System/Library/Fonts/STHeiti Light.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                idx = 1 if (bold and path.endswith("PingFang.ttc")) else 0
                return ImageFont.truetype(path, size=size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(path, size=size)
                except Exception:
                    continue
    return ImageFont.load_default()


def make_dot_bg(
    width: int,
    height: int,
    bg: tuple[int, int, int] = BG_CREAM,
    dot: tuple[int, int, int] = DOT_GRAY,
    step: int = 26,
) -> Image.Image:
    im = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(im)
    for y in range(step // 2, height, step):
        for x in range(step // 2, width, step):
            draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=dot)
    return im


def draw_rounded_card(
    im: Image.Image,
    box: tuple[int, int, int, int],
    radius: int = 20,
    fill: tuple[int, int, int] = CARD_WHITE,
    outline: tuple[int, int, int] = (45, 50, 56),
    width: int = 3,
    shadow: bool = True,
) -> None:
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 8), radius=radius, fill=(31, 36, 41, 28))
        sh = sh.filter(ImageFilter.GaussianBlur(6))
        merged = Image.alpha_composite(im.convert("RGBA"), sh)
        im.paste(merged.convert("RGB"))
    ImageDraw.Draw(im).rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: float,
) -> list[str]:
    """Wrap CJK/ASCII text cleanly while avoiding orphan trailing punctuation."""
    no_start = set("，。、！？：；）】》”’.,!?:;)]}")
    lines: list[str] = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        cur = ""
        for ch in para:
            test = cur + ch
            if draw.textlength(test, font=font) <= max_width:
                cur = test
            else:
                if ch in no_start and len(cur) >= 2:
                    # Pull last char down with the punctuation to prevent orphan punctuation
                    lines.append(cur[:-1])
                    cur = cur[-1] + ch
                else:
                    if cur:
                        lines.append(cur)
                    cur = ch
        if cur:
            lines.append(cur)
    return lines


def pixelate_region(img: Image.Image, box: Sequence[int], block: int = 16) -> None:
    x0, y0, x1, y1 = [int(v) for v in box[:4]]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(img.width, x1), min(img.height, y1)
    if x1 <= x0 or y1 <= y0:
        return
    region = img.crop((x0, y0, x1, y1))
    rw, rh = region.size
    blk = max(4, int(block))
    small = region.resize((max(1, rw // blk), max(1, rh // blk)), Image.Resampling.BILINEAR)
    mosaic = small.resize((rw, rh), Image.Resampling.NEAREST)
    img.paste(mosaic, (x0, y0))


def resolve_accent(name: str | Sequence[int]) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    if isinstance(name, str) and name in ACCENT_PRESETS:
        return ACCENT_PRESETS[name]
    if isinstance(name, (list, tuple)) and len(name) == 3:
        rgb = (int(name[0]), int(name[1]), int(name[2]))
        tint = tuple(min(255, int(c + (255 - c) * 0.88)) for c in rgb)
        return rgb, tint  # type: ignore[return-value]
    return ACCENT_PRESETS["teal"]


def compose_tweet_card(spec: dict[str, Any]) -> Path:
    """Compose a landscape (16:9) or portrait (3:4) editorial card embedding a real social post screenshot.

    Expected spec JSON keys:
      source_image: str (absolute path to real screenshot)
      output_path: str (absolute output .png path)
      title: str
      subtitle: str (optional)
      source_badge: str (default "真实原帖截图")
      layout: "landscape" (1600x920, default) | "portrait" (896x1200)
      cards: list of { heading: str, body: str, accent: "red"|"amber"|"teal"|"navy", weight?: float }
      masks: optional list of [x0, y0, x1, y1] or [x0, y0, x1, y1, block_size]
    """
    layout = spec.get("layout", "landscape")
    src = Image.open(spec["source_image"]).convert("RGB")
    for m in spec.get("masks", []):
        block = int(m[4]) if len(m) >= 5 else 16
        pixelate_region(src, m[:4], block=block)

    cards = spec.get("cards", [])
    badge_txt = spec.get("source_badge", "真实原帖截图")

    if layout == "portrait":
        W, H = 896, 1200
        canvas = make_dot_bg(W, H)
        draw = ImageDraw.Draw(canvas)
        f_title = pick_font(34, bold=True)
        f_sub = pick_font(19, bold=False)
        f_h3 = pick_font(22, bold=True)
        f_body = pick_font(18, bold=False)
        f_small = pick_font(17, bold=False)

        title = spec["title"]
        draw.text(((W - draw.textlength(title, font=f_title)) / 2, 32), title, font=f_title, fill=INK_DARK)
        if spec.get("subtitle"):
            sub = spec["subtitle"]
            draw.text(((W - draw.textlength(sub, font=f_sub)) / 2, 80), sub, font=f_sub, fill=TEXT_MUTED)

        top_box = (40, 122, W - 40, 620)
        draw_rounded_card(canvas, top_box, radius=20, outline=(42, 48, 54), width=3)
        draw = ImageDraw.Draw(canvas)
        bw = int(draw.textlength(badge_txt, font=f_small)) + 28
        draw.rounded_rectangle((62, 140, 62 + bw, 174), radius=10, fill=(238, 245, 243), outline=(42, 140, 122), width=2)
        draw.text((76, 146), badge_txt, font=f_small, fill=(32, 112, 97))

        aw, ah = (top_box[2] - top_box[0]) - 44, (top_box[3] - 188) - 18
        sc = min(aw / src.width, ah / src.height)
        nw, nh = int(src.width * sc), int(src.height * sc)
        tx = top_box[0] + (top_box[2] - top_box[0] - nw) // 2
        ty = 188 + (ah - nh) // 2
        canvas.paste(src.resize((nw, nh), Image.Resampling.LANCZOS), (tx, ty))
        draw.rounded_rectangle((tx - 1, ty - 1, tx + nw + 1, ty + nh + 1), radius=8, outline=BORDER_LIGHT, width=2)

        if cards:
            total_w = sum(float(c.get("weight", 1.0)) for c in cards)
            gap = 18
            avail = (H - 40) - 644 - gap * (len(cards) - 1)
            cy = 644
            for card in cards:
                ch = int(avail * float(card.get("weight", 1.0)) / total_w)
                accent, tint = resolve_accent(card.get("accent", "teal"))
                draw_rounded_card(canvas, (40, cy, W - 40, cy + ch), radius=18, outline=accent, width=3)
                draw = ImageDraw.Draw(canvas)
                draw.rounded_rectangle((56, cy + 12, W - 56, cy + 50), radius=10, fill=tint)
                draw.text((70, cy + 18), card["heading"], font=f_h3, fill=accent)
                ly = cy + 62
                for line in wrap_text(draw, card["body"], f_body, (W - 80) - 48):
                    draw.text((64, ly), line, font=f_body, fill=TEXT_BODY)
                    ly += 30
                cy += ch + gap
    else:
        W, H = 1600, 920
        canvas = make_dot_bg(W, H)
        draw = ImageDraw.Draw(canvas)
        f_title = pick_font(44, bold=True)
        f_sub = pick_font(22, bold=False)
        f_h3 = pick_font(26, bold=True)
        f_body = pick_font(21, bold=False)
        f_small = pick_font(19, bold=False)

        title = spec["title"]
        draw.text(((W - draw.textlength(title, font=f_title)) / 2, 36), title, font=f_title, fill=INK_DARK)
        if spec.get("subtitle"):
            sub = spec["subtitle"]
            draw.text(((W - draw.textlength(sub, font=f_sub)) / 2, 96), sub, font=f_sub, fill=TEXT_MUTED)

        left_box = (52, 146, 864, 868)
        draw_rounded_card(canvas, left_box, radius=22, outline=(42, 48, 54), width=3)
        draw = ImageDraw.Draw(canvas)
        bw = int(draw.textlength(badge_txt, font=f_small)) + 32
        draw.rounded_rectangle((78, 168, 78 + bw, 206), radius=12, fill=(238, 245, 243), outline=(42, 140, 122), width=2)
        draw.text((94, 174), badge_txt, font=f_small, fill=(32, 112, 97))

        aw, ah = (left_box[2] - left_box[0]) - 52, (left_box[3] - 224) - 24
        sc = min(aw / src.width, ah / src.height)
        nw, nh = int(src.width * sc), int(src.height * sc)
        tx = left_box[0] + (left_box[2] - left_box[0] - nw) // 2
        ty = 222 + (ah - nh) // 2
        canvas.paste(src.resize((nw, nh), Image.Resampling.LANCZOS), (tx, ty))
        draw.rounded_rectangle((tx - 1, ty - 1, tx + nw + 1, ty + nh + 1), radius=8, outline=BORDER_LIGHT, width=2)

        if cards:
            rx0, rx1 = 900, 1548
            total_w = sum(float(c.get("weight", 1.0)) for c in cards)
            gap = 24
            avail = (868 - 146) - gap * (len(cards) - 1)
            cy = 146
            for card in cards:
                ch = int(avail * float(card.get("weight", 1.0)) / total_w)
                accent, tint = resolve_accent(card.get("accent", "teal"))
                draw_rounded_card(canvas, (rx0, cy, rx1, cy + ch), radius=20, outline=accent, width=3)
                draw = ImageDraw.Draw(canvas)
                draw.rounded_rectangle((rx0 + 18, cy + 16, rx1 - 18, cy + 62), radius=12, fill=tint)
                draw.text((rx0 + 34, cy + 25), card["heading"], font=f_h3, fill=accent)
                ly = cy + 78
                for line in wrap_text(draw, card["body"], f_body, (rx1 - rx0) - 56):
                    draw.text((rx0 + 28, ly), line, font=f_body, fill=TEXT_BODY)
                    ly += 36
                cy += ch + gap

    out = Path(spec["output_path"])
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, "PNG", optimize=True)
    return out


def compose_desktop_showcase(spec: dict[str, Any]) -> Path:
    """Compose a privacy-masked real desktop/app screenshot with optional bottom zoom callout cards.

    Expected spec JSON keys:
      source_image: str
      output_path: str
      title: str
      subtitle: str (optional)
      layout: "landscape" (1600x1060, default) | "portrait" (896x1200)
      masks: list of [x0, y0, x1, y1] or [x0, y0, x1, y1, block_size]
      zooms: list of { label: str, crop: [x0, y0, x1, y1], accent?: "teal"|"navy"|"amber"|"red" } (up to 3)
    """
    layout = spec.get("layout", "landscape")
    src = Image.open(spec["source_image"]).convert("RGB")
    for m in spec.get("masks", []):
        block = int(m[4]) if len(m) >= 5 else 16
        pixelate_region(src, m[:4], block=block)

    zooms = spec.get("zooms", [])[:3]

    if layout == "portrait":
        W, H = 896, 1200
        canvas = make_dot_bg(W, H)
        draw = ImageDraw.Draw(canvas)
        f_title = pick_font(32, bold=True)
        f_sub = pick_font(18, bold=False)
        f_lbl = pick_font(18, bold=True)

        title = spec["title"]
        draw.text(((W - draw.textlength(title, font=f_title)) / 2, 28), title, font=f_title, fill=INK_DARK)
        if spec.get("subtitle"):
            sub = spec["subtitle"]
            draw.text(((W - draw.textlength(sub, font=f_sub)) / 2, 74), sub, font=f_sub, fill=TEXT_MUTED)

        main_y1 = 620 if zooms else 1150
        main_box = (36, 114, W - 36, main_y1)
        draw_rounded_card(canvas, main_box, radius=18, outline=(42, 48, 54), width=3)
        draw = ImageDraw.Draw(canvas)
        mw, mh = (main_box[2] - main_box[0]) - 20, (main_box[3] - main_box[1]) - 20
        sc = min(mw / src.width, mh / src.height)
        ow, oh = int(src.width * sc), int(src.height * sc)
        ox = main_box[0] + (main_box[2] - main_box[0] - ow) // 2
        oy = main_box[1] + (main_box[3] - main_box[1] - oh) // 2
        canvas.paste(src.resize((ow, oh), Image.Resampling.LANCZOS), (ox, oy))
        draw.rounded_rectangle((ox - 1, oy - 1, ox + ow + 1, oy + oh + 1), radius=8, outline=BORDER_LIGHT, width=2)

        if zooms:
            # Top two side-by-side + optional third full-width below
            if len(zooms) == 3:
                rects = [
                    (36, 642, 438, 920),
                    (458, 642, W - 36, 920),
                    (36, 940, W - 36, 1164),
                ]
            else:
                gap = 20
                cw = (W - 72 - gap * (len(zooms) - 1)) // len(zooms)
                rects = [(36 + i * (cw + gap), 642, 36 + i * (cw + gap) + cw, 1160) for i in range(len(zooms))]
            for z, (cx0, cy0, cx1, cy1) in zip(zooms, rects):
                accent, _ = resolve_accent(z.get("accent", "teal"))
                draw_rounded_card(canvas, (cx0, cy0, cx1, cy1), radius=16, outline=accent, width=3)
                draw = ImageDraw.Draw(canvas)
                draw.rounded_rectangle((cx0 + 12, cy0 + 10, cx1 - 12, cy0 + 44), radius=8, fill=(246, 248, 250))
                draw.text((cx0 + 22, cy0 + 15), z["label"], font=f_lbl, fill=accent)
                crop_im = src.crop(tuple(int(v) for v in z["crop"]))
                zw, zh = (cx1 - cx0) - 24, (cy1 - (cy0 + 52)) - 12
                zsc = min(zw / crop_im.width, zh / crop_im.height)
                znw, znh = int(crop_im.width * zsc), int(crop_im.height * zsc)
                zx = cx0 + 12 + (zw - znw) // 2
                zy = cy0 + 52 + (zh - znh) // 2
                canvas.paste(crop_im.resize((znw, znh), Image.Resampling.LANCZOS), (zx, zy))
                draw.rounded_rectangle((zx - 1, zy - 1, zx + znw + 1, zy + znh + 1), radius=6, outline=BORDER_LIGHT, width=1)
    else:
        W, H = 1600, 1060
        canvas = make_dot_bg(W, H)
        draw = ImageDraw.Draw(canvas)
        f_title = pick_font(38, bold=True)
        f_sub = pick_font(22, bold=False)
        f_lbl = pick_font(21, bold=True)

        title = spec["title"]
        draw.text(((W - draw.textlength(title, font=f_title)) / 2, 30), title, font=f_title, fill=INK_DARK)
        if spec.get("subtitle"):
            sub = spec["subtitle"]
            draw.text(((W - draw.textlength(sub, font=f_sub)) / 2, 82), sub, font=f_sub, fill=TEXT_MUTED)

        main_y1 = 742 if zooms else 1012
        main_box = (60, 124, 1540, main_y1)
        draw_rounded_card(canvas, main_box, radius=20, outline=(42, 48, 54), width=3)
        draw = ImageDraw.Draw(canvas)
        mw, mh = (main_box[2] - main_box[0]) - 24, (main_box[3] - main_box[1]) - 24
        sc = min(mw / src.width, mh / src.height)
        ow, oh = int(src.width * sc), int(src.height * sc)
        ox = main_box[0] + (main_box[2] - main_box[0] - ow) // 2
        oy = main_box[1] + (main_box[3] - main_box[1] - oh) // 2
        canvas.paste(src.resize((ow, oh), Image.Resampling.LANCZOS), (ox, oy))
        draw.rounded_rectangle((ox - 1, oy - 1, ox + ow + 1, oy + oh + 1), radius=10, outline=BORDER_LIGHT, width=2)

        if zooms:
            gap = 24
            card_w = (1480 - gap * (len(zooms) - 1)) // len(zooms)
            cy0, cy1 = 766, 1026
            for idx, z in enumerate(zooms):
                cx0 = 60 + idx * (card_w + gap)
                cx1 = cx0 + card_w
                accent, _ = resolve_accent(z.get("accent", "teal"))
                draw_rounded_card(canvas, (cx0, cy0, cx1, cy1), radius=18, outline=accent, width=3)
                draw = ImageDraw.Draw(canvas)
                draw.rounded_rectangle((cx0 + 14, cy0 + 12, cx1 - 14, cy0 + 50), radius=10, fill=(246, 248, 250))
                draw.text((cx0 + 26, cy0 + 18), z["label"], font=f_lbl, fill=accent)
                crop_im = src.crop(tuple(int(v) for v in z["crop"]))
                zw, zh = (cx1 - cx0) - 28, (cy1 - (cy0 + 60)) - 14
                zsc = min(zw / crop_im.width, zh / crop_im.height)
                znw, znh = int(crop_im.width * zsc), int(crop_im.height * zsc)
                zx = cx0 + 14 + (zw - znw) // 2
                zy = cy0 + 60 + (zh - znh) // 2
                canvas.paste(crop_im.resize((znw, znh), Image.Resampling.LANCZOS), (zx, zy))
                draw.rounded_rectangle((zx - 1, zy - 1, zx + znw + 1, zy + znh + 1), radius=6, outline=BORDER_LIGHT, width=1)

    out = Path(spec["output_path"])
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, "PNG", optimize=True)
    return out


def qa_inspect(paths: Sequence[str], prompt: str, model: str = "gemini-3.7-flash", timeout: int = 90) -> int:
    if not os.path.exists(MCP_BIN):
        print(f"ERROR: MCP binary not found at {MCP_BIN}", file=sys.stderr)
        return 2

    tmp_dir = Path(tempfile.mkdtemp(prefix="media_qa_"))
    exit_code = 0
    try:
        for idx, raw_path in enumerate(paths):
            p = Path(raw_path).resolve()
            if not p.is_file():
                print(f"=== {raw_path} ===\nERROR: File not found")
                exit_code = 1
                continue
            jp = tmp_dir / f"qa_{idx}.jpg"
            im = Image.open(p)
            w, h = im.size
            im.convert("RGB").save(jp, "JPEG", quality=90)

            req = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "inspect_images",
                    "arguments": {
                        "paths": [str(jp)],
                        "model": model,
                        "prompt": prompt,
                    },
                },
            }
            proc = subprocess.run(
                [MCP_BIN],
                input=(json.dumps(req, ensure_ascii=False) + "\n").encode("utf-8"),
                capture_output=True,
                timeout=timeout,
            )
            stdout = proc.stdout.decode("utf-8", errors="replace").strip()
            print(f"\n=== {p.name} ({w}x{h}, ratio {w/h:.2f}) ===")
            if not stdout:
                print("ERROR:", proc.stderr.decode("utf-8", errors="replace"))
                exit_code = 1
                continue
            resp = json.loads(stdout.splitlines()[-1])
            if "result" in resp and "content" in resp["result"]:
                txt = resp["result"]["content"][0]["text"]
                try:
                    data = json.loads(txt)
                    print(data.get("result", txt))
                except Exception:
                    print(txt)
            else:
                print(resp)
                exit_code = 1
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return exit_code


def main() -> int:
    parser = argparse.ArgumentParser(description="Editorial visual cards composer & text-only QA helper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_tw = sub.add_parser("tweet-card", help="Compose a real social post screenshot with takeaway cards")
    p_tw.add_argument("--config", required=True, help="Path to JSON spec file")

    p_dk = sub.add_parser("desktop-showcase", help="Compose a privacy-masked desktop showcase card")
    p_dk.add_argument("--config", required=True, help="Path to JSON spec file")

    p_qa = sub.add_parser("qa-inspect", help="Run text-only visual QA via gemini-image-mcp")
    p_qa.add_argument("--prompt", required=True, help="QA checklist prompt")
    p_qa.add_argument("--model", default="gemini-3.7-flash", help="Vision model (default: gemini-3.7-flash)")
    p_qa.add_argument("--timeout", type=int, default=90, help="Per-image timeout in seconds")
    p_qa.add_argument("images", nargs="+", help="Absolute paths to images to inspect")

    args = parser.parse_args()
    if args.cmd == "tweet-card":
        spec = json.loads(Path(args.config).read_text(encoding="utf-8"))
        out = compose_tweet_card(spec)
        im = Image.open(out)
        print(f"Saved: {out} ({im.size[0]}x{im.size[1]}, {out.stat().st_size // 1024} KB)")
        return 0
    if args.cmd == "desktop-showcase":
        spec = json.loads(Path(args.config).read_text(encoding="utf-8"))
        out = compose_desktop_showcase(spec)
        im = Image.open(out)
        print(f"Saved: {out} ({im.size[0]}x{im.size[1]}, {out.stat().st_size // 1024} KB)")
        return 0
    if args.cmd == "qa-inspect":
        return qa_inspect(args.images, prompt=args.prompt, model=args.model, timeout=args.timeout)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
