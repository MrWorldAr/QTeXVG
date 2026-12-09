"""
استایل‌های ظاهری برنامه.

تمام استایل‌های QSS در یک جا جمع شده‌اند تا ویرایش ظاهر
بدون دست زدن به منطق کد آسان باشد.

برای تغییر رنگ‌ها، فونت‌ها یا حاشیه‌ها، فقط همین فایل را ویرایش کنید.
"""

# ============================================================
# پالت رنگی اصلی
# ============================================================
COLOR_PRIMARY = "#4a7fc1"
COLOR_PRIMARY_HOVER = "#3a6aa8"
COLOR_PRIMARY_PRESSED = "#2d5588"
COLOR_PRIMARY_LIGHT = "#d8e8f8"

COLOR_BG = "#f7f9fc"
COLOR_BG_ALT = "#ffffff"
COLOR_BG_INPUT = "#ffffff"

COLOR_TEXT = "#2c3e50"
COLOR_TEXT_MUTED = "#6b7c93"

COLOR_BORDER = "#d0d7de"
COLOR_BORDER_FOCUS = COLOR_PRIMARY
COLOR_DISABLED = "#b0b8c0"

COLOR_SUCCESS = "#27ae60"
COLOR_ERROR = "#e74c3c"
COLOR_WARNING = "#f39c12"


# ============================================================
# استایل پنجره‌ی اصلی
# ============================================================
MAIN_WINDOW_STYLE = f"""
QMainWindow {{
    background-color: {COLOR_BG};
}}
QWidget {{
    color: {COLOR_TEXT};
    font-family: "Segoe UI", "Tahoma", sans-serif;
    font-size: 12px;
}}
"""


# ============================================================
# استایل کادرهای متنی (QPlainTextEdit)
# ============================================================
TEXT_EDIT_STYLE = f"""
QPlainTextEdit {{
    background-color: {COLOR_BG_INPUT};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
    padding: 8px;
    selection-background-color: {COLOR_PRIMARY};
    selection-color: white;
}}
QPlainTextEdit:focus {{
    border: 2px solid {COLOR_BORDER_FOCUS};
    padding: 7px;
}}
QPlainTextEdit:read-only {{
    background-color: #fafbfc;
}}
"""


# ============================================================
# استایل برچسب‌های معمولی (QLabel)
# ============================================================
LABEL_STYLE = f"""
QLabel {{
    color: {COLOR_TEXT};
    font-size: 12px;
    font-weight: 500;
    padding: 2px 0;
}}
"""

LABEL_MUTED_STYLE = f"""
QLabel {{
    color: {COLOR_TEXT_MUTED};
    font-size: 11px;
}}
"""


# ============================================================
# استایل Splitter (دسته‌های قابل کشیدن)
# ============================================================
SPLITTER_STYLE = f"""
QSplitter::handle {{
    background-color: {COLOR_BORDER};
}}
QSplitter::handle:horizontal {{
    width: 4px;
}}
QSplitter::handle:vertical {{
    height: 4px;
}}
QSplitter::handle:hover {{
    background-color: {COLOR_PRIMARY};
}}
QSplitter::handle:pressed {{
    background-color: {COLOR_PRIMARY_PRESSED};
}}
"""


# ============================================================
# استایل دکمه‌های ستون ابزار
# ============================================================
TOOL_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {COLOR_BG_ALT};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
    padding: 10px 12px;
    font-size: 12px;
    font-weight: 500;
    text-align: center;
    min-height: 20px;
}}
QPushButton:hover {{
    background-color: {COLOR_PRIMARY};
    color: white;
    border-color: {COLOR_PRIMARY_HOVER};
}}
QPushButton:pressed {{
    background-color: {COLOR_PRIMARY_PRESSED};
    color: white;
}}
QPushButton:checked {{
    background-color: {COLOR_PRIMARY};
    color: white;
    border-color: {COLOR_PRIMARY_HOVER};
}}
QPushButton:disabled {{
    background-color: #e8e8e8;
    color: {COLOR_DISABLED};
    border-color: #d0d0d0;
}}
"""


# ============================================================
# استایل دکمه‌ی اصلی (برجسته)
# ============================================================
PRIMARY_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {COLOR_PRIMARY};
    color: white;
    border: 1px solid {COLOR_PRIMARY_HOVER};
    border-radius: 6px;
    padding: 10px 12px;
    font-size: 12px;
    font-weight: bold;
    text-align: center;
    min-height: 20px;
}}
QPushButton:hover {{
    background-color: {COLOR_PRIMARY_HOVER};
}}
QPushButton:pressed {{
    background-color: {COLOR_PRIMARY_PRESSED};
}}
"""


# ============================================================
# استایل ستون دکمه‌ها
# ============================================================
BUTTON_COLUMN_STYLE = f"""
QWidget#ButtonColumn {{
    background-color: {COLOR_BG_ALT};
    border-right: 1px solid {COLOR_BORDER};
}}
"""


# ============================================================
# استایل عنوان ستون
# ============================================================
COLUMN_TITLE_STYLE = f"""
QLabel {{
    color: {COLOR_PRIMARY};
    font-size: 13px;
    font-weight: bold;
    padding: 8px 0;
    border-bottom: 2px solid {COLOR_PRIMARY};
    margin-bottom: 6px;
}}
"""


# ============================================================
# استایل برچسب وضعیت
# ============================================================
STATUS_LABEL_STYLE = f"""
QLabel {{
    background-color: {COLOR_BG};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-left: 4px solid {COLOR_PRIMARY};
    border-radius: 4px;
    padding: 8px;
    font-size: 10px;
}}
"""


# ============================================================
# استایل خط جداکننده
# ============================================================
SEPARATOR_STYLE = f"""
QFrame {{
    background-color: {COLOR_BORDER};
    max-height: 1px;
    border: none;
}}
"""


# ============================================================
# استایل SpinBox مقیاس
# ============================================================
SCALE_SPIN_STYLE = f"""
QDoubleSpinBox {{
    background-color: {COLOR_BG};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    padding: 6px;
    font-size: 12px;
}}
QDoubleSpinBox:focus {{
    border: 2px solid {COLOR_PRIMARY};
    padding: 5px;
}}
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
    background-color: {COLOR_BORDER};
    border: none;
    width: 16px;
}}
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {{
    background-color: {COLOR_PRIMARY};
}}
"""


# ============================================================
# استایل دکمه‌ی کوچک (بازنشانی مقیاس)
# ============================================================
SMALL_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {COLOR_PRIMARY_LIGHT};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    padding: 5px 8px;
    font-size: 10px;
}}
QPushButton:hover {{
    background-color: {COLOR_PRIMARY};
    color: white;
}}
QPushButton:pressed {{
    background-color: {COLOR_PRIMARY_PRESSED};
}}
"""


# ============================================================
# استایل پنل نمادها
# ============================================================
SYMBOLS_PANEL_STYLE = f"""
QWidget#SymbolsPanel {{
    background-color: {COLOR_BG_ALT};
    border-right: 1px solid {COLOR_BORDER};
}}
"""

SYMBOLS_PANEL_TITLE_STYLE = f"""
QLabel {{
    color: {COLOR_PRIMARY};
    font-size: 13px;
    font-weight: bold;
    padding: 8px 0;
    border-bottom: 2px solid {COLOR_PRIMARY};
    margin-bottom: 6px;
}}
"""


# ============================================================
# استایل دکمه‌های نماد در پنل
# ============================================================
SYMBOL_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {COLOR_BG};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    font-size: 13px;
}}
QPushButton:hover {{
    background-color: {COLOR_PRIMARY};
    color: white;
    border-color: {COLOR_PRIMARY_HOVER};
}}
QPushButton:pressed {{
    background-color: {COLOR_PRIMARY_PRESSED};
    color: white;
}}
"""


# ============================================================
# استایل هدر دسته‌بندی‌ها در پنل نمادها (accordion)
# ============================================================
CATEGORY_HEADER_STYLE = f"""
QToolButton {{
    text-align: left;
    padding: 8px 10px;
    border: 1px solid {COLOR_BORDER};
    border-radius: 5px;
    background-color: {COLOR_BG};
    color: {COLOR_TEXT};
    font-weight: bold;
    font-size: 11px;
}}
QToolButton:hover {{
    background-color: {COLOR_PRIMARY_LIGHT};
    border-color: {COLOR_PRIMARY};
}}
QToolButton:checked {{
    background-color: {COLOR_PRIMARY_LIGHT};
    border-color: {COLOR_PRIMARY};
    color: {COLOR_PRIMARY_PRESSED};
}}
"""


# ============================================================
# استایل ScrollArea
# ============================================================
SCROLLAREA_STYLE = f"""
QScrollArea {{
    background-color: transparent;
    border: none;
}}
QScrollBar:vertical {{
    background-color: {COLOR_BG};
    width: 10px;
    margin: 0;
    border-radius: 5px;
}}
QScrollBar::handle:vertical {{
    background-color: {COLOR_BORDER};
    border-radius: 5px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background-color: {COLOR_PRIMARY};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    background-color: {COLOR_BG};
    height: 10px;
    margin: 0;
    border-radius: 5px;
}}
QScrollBar::handle:horizontal {{
    background-color: {COLOR_BORDER};
    border-radius: 5px;
    min-width: 20px;
}}
QScrollBar::handle:horizontal:hover {{
    background-color: {COLOR_PRIMARY};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}
"""

# ============================================================
# استایل ویجت پیش‌نمایش SVG (جایگزین QWebEngineView)
# ============================================================
SVG_PREVIEW_STYLE = f"""
QWidget#SvgPreview {{
    background-color: #ffffff;
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
}}
"""


# ============================================================
# استایل نوار بالایی کنترل بخش‌ها (دکمه‌های toggle گرافیکی)
# ============================================================
TOPBAR_STYLE = f"""
QWidget#TopBar {{
    background-color: #2b2b2b;
    border-bottom: 1px solid #444;
    border-radius: 0px;
}}
QLabel#TopBarTitle {{
    color: #aaaaaa;
    font-size: 11px;
    font-weight: bold;
    padding: 0 10px 0 6px;
}}
"""

TOGGLE_BUTTON_STYLE = f"""
QPushButton {{
    background-color: #3a3a3a;
    color: #b0b0b0;
    border: 1px solid #4a4a4a;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 500;
    text-align: center;
    min-height: 18px;
}}
QPushButton:hover {{
    background-color: #454545;
    color: #e0e0e0;
    border-color: #5a5a5a;
}}
QPushButton:checked {{
    background-color: {COLOR_PRIMARY};
    color: white;
    border-color: {COLOR_PRIMARY_HOVER};
    font-weight: bold;
}}
QPushButton:checked:hover {{
    background-color: {COLOR_PRIMARY_HOVER};
}}
QPushButton:pressed {{
    background-color: {COLOR_PRIMARY_PRESSED};
    color: white;
}}
"""