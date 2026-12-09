"""
تنظیمات و مسیرهای ثابت برنامه.
"""

import sys
from pathlib import Path


# --- مسیرها: تشخیص حالت اجرای عادی vs exe ---
if hasattr(sys, "_MEIPASS"):
    # در حالت exe (PyInstaller)، فایل‌ها در پوشه‌ی موقت/داخلی هستند
    SCRIPT_DIR = Path(sys._MEIPASS)
else:
    # در حالت اجرای عادی پایتون
    SCRIPT_DIR = Path(__file__).resolve().parent


# --- تنظیمات تایمر پیش‌نمایش ---
PREVIEW_DELAY_MS = 200

# --- تنظیمات رندر تصویر ---
IMAGE_SCALE_FACTOR = 30
DEFAULT_IMAGE_SIZE = (9600, 2400)

# --- تنظیمات مقیاس SVG ---
SVG_SCALE_MIN = 0.1
SVG_SCALE_MAX = 10.0
SVG_SCALE_DEFAULT = 1.0
SVG_SCALE_STEP = 0.1

# --- متن‌های رابط کاربری ---
DEFAULT_LATEX = r"\frac{-b \pm \sqrt{b^2 - 4ac}}{2a}"