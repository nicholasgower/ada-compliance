#!/usr/bin/env python3
"""WCAG contrast calculator.

Examples:
    python contrast.py "#8a8a8a" "#ffffff" --size 16
    python contrast.py "#8a8a8a" "#ffffff" --size 16 --bold
    python contrast.py --pair "#777,#fff" --pair "#333,#eee" --json
    python contrast.py --file pairs.txt
    python contrast.py "#8a8a8a" "#ffffff" --suggest

Input lines for --file/stdin: "<foreground> <background> [label]".

Thresholds (WCAG 2.2):
    1.4.3  normal text 4.5:1, large text 3:1
    1.4.6  normal text 7:1, large text 4.5:1 (AAA)
    1.4.11 non-text 3:1

Large text = at least 24 px (18 pt), or at least 18.66 px (14 pt) bold.

Exit codes: 0 ok, 1 threshold failed (with --fail-under), 2 bad input.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys

# CSS Color Module Level 4 named colors.
NAMED_COLORS = {
    "aliceblue": (240, 248, 255), "antiquewhite": (250, 235, 215),
    "aqua": (0, 255, 255), "aquamarine": (127, 255, 212),
    "azure": (240, 255, 255), "beige": (245, 245, 220),
    "bisque": (255, 228, 196), "black": (0, 0, 0),
    "blanchedalmond": (255, 235, 205), "blue": (0, 0, 255),
    "blueviolet": (138, 43, 226), "brown": (165, 42, 42),
    "burlywood": (222, 184, 135), "cadetblue": (95, 158, 160),
    "chartreuse": (127, 255, 0), "chocolate": (210, 105, 30),
    "coral": (255, 127, 80), "cornflowerblue": (100, 149, 237),
    "cornsilk": (255, 248, 220), "crimson": (220, 20, 60),
    "cyan": (0, 255, 255), "darkblue": (0, 0, 139),
    "darkcyan": (0, 139, 139), "darkgoldenrod": (184, 134, 11),
    "darkgray": (169, 169, 169), "darkgreen": (0, 100, 0),
    "darkgrey": (169, 169, 169), "darkkhaki": (189, 183, 107),
    "darkmagenta": (139, 0, 139), "darkolivegreen": (85, 107, 47),
    "darkorange": (255, 140, 0), "darkorchid": (153, 50, 204),
    "darkred": (139, 0, 0), "darksalmon": (233, 150, 122),
    "darkseagreen": (143, 188, 143), "darkslateblue": (72, 61, 139),
    "darkslategray": (47, 79, 79), "darkslategrey": (47, 79, 79),
    "darkturquoise": (0, 206, 209), "darkviolet": (148, 0, 211),
    "deeppink": (255, 20, 147), "deepskyblue": (0, 191, 255),
    "dimgray": (105, 105, 105), "dimgrey": (105, 105, 105),
    "dodgerblue": (30, 144, 255), "firebrick": (178, 34, 34),
    "floralwhite": (255, 250, 240), "forestgreen": (34, 139, 34),
    "fuchsia": (255, 0, 255), "gainsboro": (220, 220, 220),
    "ghostwhite": (248, 248, 255), "gold": (255, 215, 0),
    "goldenrod": (218, 165, 32), "gray": (128, 128, 128),
    "green": (0, 128, 0), "greenyellow": (173, 255, 47),
    "grey": (128, 128, 128), "honeydew": (240, 255, 240),
    "hotpink": (255, 105, 180), "indianred": (205, 92, 92),
    "indigo": (75, 0, 130), "ivory": (255, 255, 240),
    "khaki": (240, 230, 140), "lavender": (230, 230, 250),
    "lavenderblush": (255, 240, 245), "lawngreen": (124, 252, 0),
    "lemonchiffon": (255, 250, 205), "lightblue": (173, 216, 230),
    "lightcoral": (240, 128, 128), "lightcyan": (224, 255, 255),
    "lightgoldenrodyellow": (250, 250, 210), "lightgray": (211, 211, 211),
    "lightgreen": (144, 238, 144), "lightgrey": (211, 211, 211),
    "lightpink": (255, 182, 193), "lightsalmon": (255, 160, 122),
    "lightseagreen": (32, 178, 170), "lightskyblue": (135, 206, 250),
    "lightslategray": (119, 136, 153), "lightslategrey": (119, 136, 153),
    "lightsteelblue": (176, 196, 222), "lightyellow": (255, 255, 224),
    "lime": (0, 255, 0), "limegreen": (50, 205, 50),
    "linen": (250, 240, 230), "magenta": (255, 0, 255),
    "maroon": (128, 0, 0), "mediumaquamarine": (102, 205, 170),
    "mediumblue": (0, 0, 205), "mediumorchid": (186, 85, 211),
    "mediumpurple": (147, 112, 219), "mediumseagreen": (60, 179, 113),
    "mediumslateblue": (123, 104, 238), "mediumspringgreen": (0, 250, 154),
    "mediumturquoise": (72, 209, 204), "mediumvioletred": (199, 21, 133),
    "midnightblue": (25, 25, 112), "mintcream": (245, 255, 250),
    "mistyrose": (255, 228, 225), "moccasin": (255, 228, 181),
    "navajowhite": (255, 222, 173), "navy": (0, 0, 128),
    "oldlace": (253, 245, 230), "olive": (128, 128, 0),
    "olivedrab": (107, 142, 35), "orange": (255, 165, 0),
    "orangered": (255, 69, 0), "orchid": (218, 112, 214),
    "palegoldenrod": (238, 232, 170), "palegreen": (152, 251, 152),
    "paleturquoise": (175, 238, 238), "palevioletred": (219, 112, 147),
    "papayawhip": (255, 239, 213), "peachpuff": (255, 218, 185),
    "peru": (205, 133, 63), "pink": (255, 192, 203),
    "plum": (221, 160, 221), "powderblue": (176, 224, 230),
    "purple": (128, 0, 128), "rebeccapurple": (102, 51, 153),
    "red": (255, 0, 0), "rosybrown": (188, 143, 143),
    "royalblue": (65, 105, 225), "saddlebrown": (139, 69, 19),
    "salmon": (250, 128, 114), "sandybrown": (244, 164, 96),
    "seagreen": (46, 139, 87), "seashell": (255, 245, 238),
    "sienna": (160, 82, 45), "silver": (192, 192, 192),
    "skyblue": (135, 206, 235), "slateblue": (106, 90, 205),
    "slategray": (112, 128, 144), "slategrey": (112, 128, 144),
    "snow": (255, 250, 250), "springgreen": (0, 255, 127),
    "steelblue": (70, 130, 180), "tan": (210, 180, 140),
    "teal": (0, 128, 128), "thistle": (216, 191, 216),
    "tomato": (255, 99, 71), "turquoise": (64, 224, 208),
    "violet": (238, 130, 238), "wheat": (245, 222, 179),
    "white": (255, 255, 255), "whitesmoke": (245, 245, 245),
    "yellow": (255, 255, 0), "yellowgreen": (154, 205, 50),
}

FUNC_RE = re.compile(r"^(rgba?|hsla?)\((.*)\)$", re.IGNORECASE)


def _split_args(body: str) -> list[str]:
    body = body.replace("/", " / ")
    parts = [p for p in re.split(r"[,\s]+", body.strip()) if p and p != "/"]
    return parts


def _num(token: str, scale: float = 255.0) -> float:
    token = token.strip()
    if token.endswith("%"):
        return float(token[:-1]) / 100.0 * scale
    return float(token)


def parse_color(value: str) -> tuple[float, float, float, float]:
    """Return (r, g, b, alpha) with channels 0-255."""
    s = value.strip().lower()
    if s in NAMED_COLORS:
        r, g, b = NAMED_COLORS[s]
        return (float(r), float(g), float(b), 1.0)
    if s == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    if s.startswith("#"):
        h = s[1:]
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        if len(h) == 6:
            return (float(int(h[0:2], 16)), float(int(h[2:4], 16)),
                    float(int(h[4:6], 16)), 1.0)
        if len(h) == 8:
            return (float(int(h[0:2], 16)), float(int(h[2:4], 16)),
                    float(int(h[4:6], 16)), int(h[6:8], 16) / 255.0)
        raise ValueError(f"bad hex color: {value!r}")

    m = FUNC_RE.match(s)
    if not m:
        raise ValueError(f"unrecognized color: {value!r}")
    fn, body = m.group(1).lower(), m.group(2)
    args = _split_args(body)
    if fn.startswith("rgb"):
        if len(args) < 3:
            raise ValueError(f"bad rgb color: {value!r}")
        r, g, b = (_num(args[0]), _num(args[1]), _num(args[2]))
        a = _num(args[3], 1.0) if len(args) > 3 else 1.0
        return (
            max(0.0, min(255.0, r)),
            max(0.0, min(255.0, g)),
            max(0.0, min(255.0, b)),
            max(0.0, min(1.0, a)),
        )
    if len(args) < 3:
        raise ValueError(f"bad hsl color: {value!r}")
    h = float(args[0].rstrip("deg")) % 360.0
    sat = _num(args[1], 1.0)
    light = _num(args[2], 1.0)
    r, g, b = colorsys.hls_to_rgb(h / 360.0, light, sat)
    a = _num(args[3], 1.0) if len(args) > 3 else 1.0
    return (r * 255.0, g * 255.0, b * 255.0, max(0.0, min(1.0, a)))


def composite(fg: tuple[float, float, float, float],
              bg: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    """Composite fg over bg. Assumes bg is (or is first composited onto) opaque white."""
    fr, fg_, fb, fa = fg
    br, bg_, bb, ba = bg
    if ba < 1.0:
        # Flatten the background onto white so the result is deterministic.
        br = br * ba + 255.0 * (1.0 - ba)
        bg_ = bg_ * ba + 255.0 * (1.0 - ba)
        bb = bb * ba + 255.0 * (1.0 - ba)
        ba = 1.0
    r = fr * fa + br * (1.0 - fa)
    g = fg_ * fa + bg_ * (1.0 - fa)
    b = fb * fa + bb * (1.0 - fa)
    return (r, g, b, 1.0)


def relative_luminance(rgb: tuple[float, float, float, float]) -> float:
    def channel(c: float) -> float:
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = rgb[0], rgb[1], rgb[2]
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg: tuple[float, float, float, float],
                   bg: tuple[float, float, float, float]) -> float:
    f = composite(fg, bg)
    b = composite(bg, (255.0, 255.0, 255.0, 1.0)) if bg[3] < 1.0 else bg
    l1 = relative_luminance(f)
    l2 = relative_luminance(b)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def is_large_text(px: float, bold: bool) -> bool:
    return px >= 24.0 or (bold and px >= 18.66)


def to_hex(rgb: tuple[float, float, float, float]) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        int(round(rgb[0])), int(round(rgb[1])), int(round(rgb[2]))
    )


def blend(rgb: tuple[float, float, float, float], other: tuple[int, int, int],
          amount: float) -> tuple[float, float, float, float]:
    return (
        rgb[0] + (other[0] - rgb[0]) * amount,
        rgb[1] + (other[1] - rgb[1]) * amount,
        rgb[2] + (other[2] - rgb[2]) * amount,
        1.0,
    )


def suggest(fg: tuple[float, float, float, float],
            bg: tuple[float, float, float, float],
            target: float) -> list[dict]:
    """Find the nearest darker and lighter shade of fg that reaches target on bg."""
    out = []
    for name, other in (("darker", (0, 0, 0)), ("lighter", (255, 255, 255))):
        best = None
        for step in range(0, 101):
            candidate = blend(fg, other, step / 100.0)
            ratio = contrast_ratio(candidate, bg)
            if ratio >= target:
                best = (candidate, ratio, step)
                break
        if best:
            out.append({
                "direction": name,
                "hex": to_hex(best[0]),
                "ratio": round(best[1], 2),
                "blend_percent": best[2],
            })
    return out


def evaluate(fg_s: str, bg_s: str, size: float, bold: bool, label: str | None) -> dict:
    fg = parse_color(fg_s)
    bg = parse_color(bg_s)
    ratio = contrast_ratio(fg, bg)
    large = is_large_text(size, bold)
    return {
        "label": label,
        "foreground": fg_s,
        "background": bg_s,
        "ratio": round(ratio, 2),
        "font_px": size,
        "bold": bold,
        "large_text": large,
        "aa_text": ratio >= (3.0 if large else 4.5),
        "aa_large": ratio >= 3.0,
        "aaa_text": ratio >= (4.5 if large else 7.0),
        "aaa_large": ratio >= 4.5,
        "non_text": ratio >= 3.0,
        "required": 3.0 if large else 4.5,
    }


def print_result(r: dict) -> None:
    title = r["label"] or f'{r["foreground"]} on {r["background"]}'
    print(f"{title}")
    print(f'  {r["foreground"]} on {r["background"]}: {r["ratio"]:.2f}:1')
    print(f'  text: {r["font_px"]:g}px{" bold" if r["bold"] else ""} '
          f'({"large" if r["large_text"] else "normal"})')
    print(f'  1.4.3 AA text ({r["required"]:.1f}:1 required): '
          f'{"PASS" if r["aa_text"] else "FAIL"}')
    print(f'  1.4.3 AA large (3.0:1 required): '
          f'{"PASS" if r["aa_large"] else "FAIL"}')
    print(f'  1.4.6 AAA text: {"PASS" if r["aaa_text"] else "FAIL"}')
    print(f'  1.4.11 non-text (3.0:1 required): '
          f'{"PASS" if r["non_text"] else "FAIL"}')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="WCAG contrast calculator (WCAG 2.2 thresholds).",
    )
    parser.add_argument("fg", nargs="?", help="foreground color (hex, rgb(), hsl(), name)")
    parser.add_argument("bg", nargs="?", help="background color")
    parser.add_argument("--pair", action="append", default=[],
                        metavar="FG,BG", help="add a pair; repeatable")
    parser.add_argument("--file", help="read 'fg bg [label]' lines from a file")
    parser.add_argument("--size", type=float, default=16.0,
                        help="font size in px (default 16)")
    parser.add_argument("--bold", action="store_true", help="treat the text as bold")
    parser.add_argument("--target", type=float, default=4.5,
                        help="target ratio for --suggest (default 4.5)")
    parser.add_argument("--suggest", action="store_true",
                        help="print nearest darker/lighter shades that reach --target")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--fail-under", type=float, default=None,
                        help="exit 1 if any ratio is below this value")
    args = parser.parse_args(argv)

    pairs: list[tuple[str, str, str | None]] = []
    if args.fg and args.bg:
        pairs.append((args.fg, args.bg, None))
    for item in args.pair:
        if "," not in item:
            parser.error(f"--pair needs FG,BG: {item!r}")
        fg, bg = item.split(",", 1)
        pairs.append((fg.strip(), bg.strip(), None))
    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith("# ") or line.startswith("//"):
                    continue
                parts = line.split(None, 2)
                if len(parts) < 2:
                    parser.error(f"bad line in {args.file}: {line!r}")
                pairs.append((parts[0], parts[1], parts[2] if len(parts) > 2 else None))
    if not pairs and not sys.stdin.isatty():
        for line in sys.stdin:
            line = line.strip()
            if not line or line.startswith("# ") or line.startswith("//"):
                continue
            parts = line.split(None, 2)
            if len(parts) >= 2:
                pairs.append((parts[0], parts[1], parts[2] if len(parts) > 2 else None))
    if not pairs:
        parser.print_help()
        return 2

    results = []
    for fg, bg, label in pairs:
        try:
            result = evaluate(fg, bg, args.size, args.bold, label)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if args.suggest:
            result["suggestions"] = suggest(
                parse_color(fg), parse_color(bg), args.target
            )
        results.append(result)

    if args.json:
        print(json.dumps({"tool": "contrast.py", "wcag": "2.2", "results": results},
                         indent=2, ensure_ascii=False))
    else:
        for i, result in enumerate(results):
            if i:
                print()
            print_result(result)
            if args.suggest:
                for option in result.get("suggestions", []):
                    print(f'  {option["direction"]}: {option["hex"]} '
                          f'({option["ratio"]:.2f}:1, blend {option["blend_percent"]}%)')

    if args.fail_under is not None:
        return 1 if any(r["ratio"] < args.fail_under for r in results) else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
