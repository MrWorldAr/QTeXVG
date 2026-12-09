"""
پردازش SVG تولیدی mathra: استخراج و حذف لایه‌ی متنی، و تغییر مقیاس.
"""

import re
from xml.etree import ElementTree as ET

SVG_NS = "{http://www.w3.org/2000/svg}"


def _register_namespace() -> None:
    """ثبت namespace پیش‌فرض SVG برای خروجی تمیز."""
    ET.register_namespace("", "http://www.w3.org/2000/svg")


# ================================================================
# استخراج لایه‌ی متنی
# ================================================================
def extract_text_layer(svg_string: str) -> str:
    """
    استخراج متن لایه‌ی متنی قابل انتخاب mathra از SVG.
    
    Returns:
        متن استخراج‌شده (با فاصله به هم چسبیده) یا رشته‌ی خالی در صورت خطا.
    """
    try:
        _register_namespace()
        root = ET.fromstring(svg_string)

        texts = []
        for elem in root.iter():
            if elem.tag in (SVG_NS + "text", SVG_NS + "tspan"):
                text_content = "".join(elem.itertext()).strip()
                if text_content and text_content not in texts:
                    texts.append(text_content)

        return " ".join(texts)
    except Exception as e:
        print(f"[extract_text_layer] خطا: {e}")
        return ""


# ================================================================
# حذف لایه‌ی متنی
# ================================================================
def strip_text_layer(svg_string: str) -> str:
    """
    حذف لایه‌ی متنی mathra از SVG برای سازگاری با Inkscape.
    
    Returns:
        SVG پاک‌سازی‌شده، یا SVG اصلی در صورت خطا.
    """
    try:
        _register_namespace()
        root = ET.fromstring(svg_string)

        to_remove = [
            elem for elem in root.iter()
            if elem.tag in (SVG_NS + "text", SVG_NS + "tspan")
        ]

        parent_map = {c: p for p in root.iter() for c in p}
        for elem in to_remove:
            parent = parent_map.get(elem)
            if parent is not None:
                parent.remove(elem)

        return ET.tostring(root, encoding="unicode")
    except Exception as e:
        print(f"[strip_text_layer] خطا: {e}")
        return svg_string


# ================================================================
# ابزارهای کمکی برای مقیاس
# ================================================================
def _parse_length(value: str) -> tuple[float, str] | None:
    """
    تجزیه‌ی یک مقدار طول SVG (مثل '12.5pt'، '100px'، '50') به (عدد، واحد).
    اگر واحد خالی باشد، 'pt' فرض می‌شود.
    """
    if not value:
        return None
    match = re.match(r"^\s*([0-9]*\.?[0-9]+)\s*([a-zA-Z%]*)\s*$", value)
    if not match:
        return None
    try:
        num = float(match.group(1))
        unit = match.group(2) or "pt"
        return num, unit
    except ValueError:
        return None


def _parse_viewbox(value: str) -> tuple[float, float, float, float] | None:
    """تجزیه‌ی viewBox به چهار عدد."""
    if not value:
        return None
    parts = value.replace(",", " ").split()
    if len(parts) != 4:
        return None
    try:
        return tuple(float(p) for p in parts)  # type: ignore
    except ValueError:
        return None


# ================================================================
# تغییر مقیاس SVG
# ================================================================
def scale_svg(svg_string: str, factor: float, font_size_pt: float = 14.0) -> str:
    """
    نسخه‌ی ساده و تست‌شده: هر viewBox را دقیقاً به 100 تقسیم می‌کند
    و محتوا را با scale(0.01) کوچک می‌کند تا بریده نشود.
    پارامتر factor فعلاً نادیده گرفته می‌شود.
    """
    try:
        _register_namespace()
        root = ET.fromstring(svg_string)
    except Exception as e:
        print(f"[scale_svg] parse error: {e}")
        return svg_string

    vb = _parse_viewbox(root.get("viewBox", ""))
    if vb is None:
        print("[scale_svg] no viewBox — returning unchanged")
        return svg_string

    vb_x, vb_y, vb_w, vb_h = vb
    if vb_w <= 0 or vb_h <= 0:
        print(f"[scale_svg] invalid viewBox dims {vb_w}×{vb_h}")
        return svg_string

    # --- تقسیم ثابت بر 100 ---
    DIVISOR = 100.0
    scale = 1.0 / DIVISOR

    new_w = vb_w * scale
    new_h = vb_h * scale

    # --- پیچیدن محتوا در <g transform="scale(0.01) translate(-vbx,-vby)"> ---
    wrapper = ET.Element(SVG_NS + "g")
    wrapper.set(
        "transform",
        f"scale({scale:.9f}) translate({-vb_x:.6f},{-vb_y:.6f})"
    )
    for child in list(root):
        root.remove(child)
        wrapper.append(child)
    root.append(wrapper)

    # --- اعمال viewBox جدید و حذف width/height قدیمی ---
    root.set("viewBox", f"0 0 {new_w:.4f} {new_h:.4f}")
    for attr in ("width", "height"):
        if root.get(attr):
            del root.attrib[attr]

    # حذف width/height از style (اگر بود)
    if root.get("style"):
        parts = [p.strip() for p in root.get("style").split(";") if p.strip()]
        parts = [p for p in parts if not (p.startswith("width:") or p.startswith("height:"))]
        if parts:
            root.set("style", "; ".join(parts))
        else:
            del root.attrib["style"]

    print("=" * 60)
    print(f"[scale_svg] IN:  viewBox={vb_w:.2f} x {vb_h:.2f}")
    print(f"[scale_svg] OUT: viewBox={new_w:.2f} x {new_h:.2f}")
    print(f"[scale_svg] OUT: transform=scale({scale})")
    print("=" * 60)

    return ET.tostring(root, encoding="unicode")

def _natural_size_pt(attr_value: str, vb_dim, font_size_pt: float):
    """
    اندازه‌ی طبیعی یک بُعد SVG را به pt برمی‌گرداند.
    اولویت: width/height با واحد معتبر، سپس viewBox با 1000 واحد/em.
    """
    if attr_value:
        parsed = _parse_length(attr_value)
        if parsed:
            num, unit = parsed
            if unit == "pt":
                return num
            if unit == "px":
                return num * 0.75
            if unit == "mm":
                return num * 2.83465
            if unit == "cm":
                return num * 28.3465
            if unit == "in":
                return num * 72.0
            if unit == "em":
                return num * font_size_pt
            if unit == "ex":
                return num * font_size_pt * 0.5
            if unit == "":
                return num  # بدون واحد → فرض pt

    if vb_dim is not None and vb_dim > 0:
        return (vb_dim / 1000.0) * font_size_pt

    return None