"""
پنجره‌ی اصلی برنامه: چیدمان، رویدادها، و اتصال به ماژول‌های هسته.

چیدمان:
    [نوار کنترل نمایش بخش‌ها]
    [پنل نمادها] | [ستون دکمه‌ها] | [محتوای اصلی]

پیش‌نمایش با QSvgWidget (بدون QtWebEngine) رندر می‌شود
و از روی آن می‌توان SVG را به Inkscape یا برنامه‌های دیگر درگ کرد.
"""

import json
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPlainTextEdit, QPushButton, QLabel, QSplitter, QFileDialog,
    QDoubleSpinBox, QFrame, QSizePolicy, QCheckBox,
    QDialog, QDialogButtonBox, QTextBrowser,QGridLayout, QLayout
)

from PySide6.QtGui import (
    QFont, QGuiApplication, QShortcut, QKeySequence,
    QPainter, QImage, QDrag, QPixmap, QCursor
)
from PySide6.QtCore import (
    Qt, QTimer, QMimeData, QByteArray, QSize, QRect, QPoint
)
from PySide6.QtSvg import QSvgRenderer

from config import (
    PREVIEW_DELAY_MS, DEFAULT_LATEX,
    SVG_SCALE_MIN, SVG_SCALE_MAX, SVG_SCALE_DEFAULT, SVG_SCALE_STEP
)
from core import (
    latex_to_mathml,
    latex_to_svg_raw,
    extract_text_layer,
    strip_text_layer,
    scale_svg,
    render_svg_to_image,
)
from .latex_symbols_panel import LatexSymbolsPanel
from .styles import (
    MAIN_WINDOW_STYLE,
    TEXT_EDIT_STYLE,
    LABEL_STYLE,
    LABEL_MUTED_STYLE,
    SPLITTER_STYLE,
    TOOL_BUTTON_STYLE,
    PRIMARY_BUTTON_STYLE,
    BUTTON_COLUMN_STYLE,
    COLUMN_TITLE_STYLE,
    STATUS_LABEL_STYLE,
    SEPARATOR_STYLE,
    SCALE_SPIN_STYLE,
    SMALL_BUTTON_STYLE,
    SVG_PREVIEW_STYLE,
    TOPBAR_STYLE,
    TOGGLE_BUTTON_STYLE,
)


class ScaledSvgWidget(QWidget):
    """
    ویجت سفارشی که SVG را با حفظ نسبت ابعاد و مقیاس‌بندی
    در مرکز خود رندر می‌کند. از روی آن می‌توان SVG را
    به Inkscape یا برنامه‌های دیگر درگ کرد.
    """

    DRAG_THRESHOLD = 10  # پیکسل - حداقل حرکت برای شروع درگ

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SvgPreview")
        self.setStyleSheet(SVG_PREVIEW_STYLE)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(80)
        self.setCursor(Qt.OpenHandCursor)   # نشان دادن قابلیت درگ

        self._renderer = QSvgRenderer()
        self._svg_string = ""               # برای درگ کردن ذخیره می‌شود
        self._drag_start_pos = QPoint()

    def set_svg(self, svg_string: str):
        """بارگذاری یک SVG جدید یا خالی کردن پیش‌نمایش."""
        self._svg_string = svg_string or ""
        if svg_string:
            self._renderer = QSvgRenderer(QByteArray(svg_string.encode("utf-8")))
        else:
            self._renderer = QSvgRenderer()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        if not self._renderer.isValid():
            painter.setPen(Qt.gray)
            painter.drawText(
                self.rect(), Qt.AlignCenter,
                "پیش‌نمایش در اینجا نمایش داده می‌شود..."
            )
            return

        default_size = self._renderer.defaultSize()
        if default_size.isEmpty():
            return

        margin = 10
        area = self.rect().adjusted(margin, margin, -margin, -margin)
        if area.width() <= 0 or area.height() <= 0:
            return

        scale = min(
            area.width() / default_size.width(),
            area.height() / default_size.height(),
            1.0
        )
        render_w = int(default_size.width() * scale)
        render_h = int(default_size.height() * scale)

        x = area.x() + (area.width() - render_w) // 2
        y = area.y() + (area.height() - render_h) // 2
        target = QRect(x, y, render_w, render_h)

        self._renderer.render(painter, target)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._svg_string:
            self._drag_start_pos = event.position().toPoint()
            self.setCursor(Qt.ClosedHandCursor)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self.setCursor(Qt.OpenHandCursor)
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.LeftButton):
            return
        if not self._svg_string:
            return

        current_pos = event.position().toPoint()
        distance = (current_pos - self._drag_start_pos).manhattanLength()
        if distance < self.DRAG_THRESHOLD:
            return

        self.setCursor(Qt.OpenHandCursor)
        self._start_drag()

    def _start_drag(self):
        """شروع عملیات درگ با MIMEهای مناسب برای Inkscape و سایر برنامه‌ها."""
        # --- استفاده از نسخه‌ی مقیاس‌بندی‌شده برای درگ ---
        # (همان نسخه‌ای که دکمه‌ی «کپی SVG برای Inkscape» استفاده می‌کند)
        svg_to_drag = self._svg_string
        window = self.window()
        if window is not None and hasattr(window, "_get_scaled_clean_svg"):
            scaled = window._get_scaled_clean_svg()
            if scaled:
                svg_to_drag = scaled

        drag = QDrag(self)

        mime = QMimeData()
        svg_bytes = svg_to_drag.encode("utf-8")
        mime.setData("image/svg+xml", svg_bytes)
        mime.setData("image/x-inkscape-svg", svg_bytes)
        mime.setText(svg_to_drag)
        drag.setMimeData(mime)

        pixmap = self._make_drag_pixmap()
        if not pixmap.isNull():
            drag.setPixmap(pixmap)
            drag.setHotSpot(QPoint(pixmap.width() // 2, pixmap.height() // 2))

        drag.exec(Qt.CopyAction)
        
        
    def _make_drag_pixmap(self) -> QPixmap:
        """ساخت یک تصویر کوچک از SVG برای نمایش هنگام درگ."""
        try:
            default_size = self._renderer.defaultSize()
            if default_size.isEmpty():
                return QPixmap()

            scale = min(
                200 / default_size.width(),
                200 / default_size.height(),
                1.0
            )
            w = max(1, int(default_size.width() * scale))
            h = max(1, int(default_size.height() * scale))

            pixmap = QPixmap(w, h)
            pixmap.fill(Qt.transparent)

            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.Antialiasing)
            self._renderer.render(painter, QRect(0, 0, w, h))
            painter.end()
            return pixmap
        except Exception:
            return QPixmap()




class LatexToMathMLWindow(QMainWindow):
    """پنجره‌ی اصلی برنامه‌ی تبدیل LaTeX به MathML و تصویر."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("LaTeX → MathML + پیش‌نمایش + متن خطی + PNG")
        self.resize(1150, 800)

        self.setStyleSheet(MAIN_WINDOW_STYLE)

        # --- تایمر برای جلوگیری از رندر مکرر هنگام تایپ سریع ---
        self.preview_timer = QTimer()
        self.preview_timer.setSingleShot(True)
        self.preview_timer.setInterval(PREVIEW_DELAY_MS)
        self.preview_timer.timeout.connect(self._update_all)

        # --- فونت مونواسپیس برای کادرهای متنی ---
        self.mono_font = QFont("Consolas", 12)
        self.mono_font.setStyleHint(QFont.Monospace)

        # --- اندازه‌ی فونت کادر ورودی ---
        self.input_font_size = 12
        self.input_font_min = 8
        self.input_font_max = 32

        # --- دیکشنری دکمه‌های نوار بالا ---
        self.section_buttons = {}
        self._topbar_buttons = []   # لیست دکمه‌های نوار بالا برای چیدمان مجدد
        self._has_linear_text = False   # آیا متن خطی معتبر وجود دارد؟
        self._build_ui()
        self._connect_signals()
        self._update_all()
    # ------------------------------------------------------------------
    def resizeEvent(self, event):
        """با تغییر اندازه‌ی پنجره، نوار بالا را دوباره بچین."""
        super().resizeEvent(event)
        # کمی تاخیر تا عرض واقعی به‌روز شود
        QTimer.singleShot(0, self._relayout_topbar)
    # ================================================================
    # ساخت رابط کاربری
    # ================================================================
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(6, 6, 6, 6)

        # ✅ نوار بالایی گرافیکی کنترل بخش‌ها
        self._build_visibility_toolbar()
        main_layout.addWidget(self._topbar_widget)

        self.horizontal_splitter = QSplitter(Qt.Horizontal)
        self.horizontal_splitter.setStyleSheet(SPLITTER_STYLE)

        # ۱) پنل نمادها
        self.symbols_panel = LatexSymbolsPanel()
        self.symbols_panel.setVisible(True)
        self.horizontal_splitter.addWidget(self.symbols_panel)

        # ۲) ستون دکمه‌ها
        self.left_button_column = self._build_left_button_column()
        self.horizontal_splitter.addWidget(self.left_button_column)

        # ۳) محتوای اصلی
        self.horizontal_splitter.addWidget(self._build_main_content())

        self.horizontal_splitter.setSizes([250, 200, 700])
        self.horizontal_splitter.setChildrenCollapsible(True)

        main_layout.addWidget(self.horizontal_splitter, 1)

    # --------------------------------------------------------    # ------------------------------------------------------------------
    def _build_visibility_toolbar(self):
        """ساخت نوار بالایی گرافیکی برای روشن/خاموش کردن بخش‌ها."""
        topbar = QWidget()
        topbar.setObjectName("TopBar")
        topbar.setStyleSheet(TOPBAR_STYLE)

        # --- لایه‌ی اصلی عمودی: عنوان + شبکه‌ی دکمه‌ها ---
        outer_layout = QVBoxLayout(topbar)
        outer_layout.setContentsMargins(8, 6, 8, 6)
        outer_layout.setSpacing(4)

       # title = QLabel("نمایش بخش‌ها:")
       # title.setObjectName("TopBarTitle")
       # outer_layout.addWidget(title)

        # --- شبکه‌ی دکمه‌ها ---
        self._topbar_grid = QGridLayout()
        self._topbar_grid.setContentsMargins(0, 0, 0, 0)
        self._topbar_grid.setHorizontalSpacing(6)
        self._topbar_grid.setVerticalSpacing(6)
        outer_layout.addLayout(self._topbar_grid)

        # --- تعریف بخش‌ها ---
        sections = [
            ("symbols", "Symbols",  "∑"),
            ("tools",   "Tools",         "⚙"),
            ("input",   "LaTeX",    "⌨"),
            ("mathml",  "MathML",   "✎"),
            ("linear",  "Linear",        "≡"),
            ("preview", "SVG",   "◉"),
        ]

        self.section_buttons = {}
        self._topbar_buttons = []

        for key, label, icon in sections:
            btn = QPushButton(f"{icon}  {label}")
            btn.setCheckable(True)
            btn.setChecked(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(TOGGLE_BUTTON_STYLE)
            btn.setToolTip(f"نمایش/مخفی کردن «{label}»")
            btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            btn.toggled.connect(
                lambda checked, k=key: self._toggle_section(k, checked)
            )
            self.section_buttons[key] = btn
            self._topbar_buttons.append(btn)

        # --- دکمه‌ی «همه» ---
        self.show_all_btn = QPushButton("✓  همه")
        self.show_all_btn.setCursor(Qt.PointingHandCursor)
        self.show_all_btn.setStyleSheet(TOGGLE_BUTTON_STYLE)
        self.show_all_btn.setToolTip("روشن کردن همه‌ی بخش‌ها")
        self.show_all_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.show_all_btn.clicked.connect(self._show_all_sections)
        self._topbar_buttons.append(self.show_all_btn)
        
        # --- دکمه‌ی «درباره» ---
        self.about_btn = QPushButton("ℹ  درباره")
        self.about_btn.setCursor(Qt.PointingHandCursor)
        self.about_btn.setStyleSheet(TOGGLE_BUTTON_STYLE)
        self.about_btn.setToolTip("درباره‌ی نرم‌افزار، کتابخانه‌ها و سازنده")
        self.about_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.about_btn.clicked.connect(self._show_about_dialog)
        self._topbar_buttons.append(self.about_btn)
        
        # --- بسته‌بندی ---
        container = QWidget()
        outer = QVBoxLayout(container)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(topbar)
        container.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self._topbar_widget = container

        # چیدمان اولیه (بعد از اینکه اندازه‌ها مشخص شد)
        QTimer.singleShot(0, self._relayout_topbar) 
    
        # ------------------------------------------------------------------
    def _relayout_topbar(self):
        """چیدمان مجدد دکمه‌های نوار بالا بر اساس عرض موجود."""
        if not hasattr(self, "_topbar_grid") or not self._topbar_buttons:
            return

        # پاک کردن شبکه‌ی قبلی
        while self._topbar_grid.count():
            item = self._topbar_grid.takeAt(0)
            if item.widget():
                item.widget().setParent(None)

        # عرض قابل استفاده = عرض نوار منهای حاشیه‌ها
        available = self._topbar_widget.width() - 16  # 8+8 حاشیه
        if available <= 0:
            available = 600  # مقدار پیش‌فرض قبل از نمایش

        # محاسبه‌ی عرض هر دکمه (sizeHint)
        spacing = 6
        widths = [btn.sizeHint().width() for btn in self._topbar_buttons]
        max_btn_w = max(widths) if widths else 100

        # تعداد ستون‌ها: حداقل ۱
        columns = max(1, (available + spacing) // (max_btn_w + spacing))

        # چیدن دکمه‌ها در شبکه
        for i, btn in enumerate(self._topbar_buttons):
            row = i // columns
            col = i % columns
            self._topbar_grid.addWidget(btn, row, col)
    
    #------------------------------------------------------------------
    def _toggle_section(self, key: str, visible: bool):
        """نمایش/مخفی کردن یک بخش بر اساس کلید."""
        if key == "symbols":
            if hasattr(self, "symbols_panel"):
                self.symbols_panel.setVisible(visible)
        elif key == "tools":
            if hasattr(self, "left_button_column"):
                self.left_button_column.setVisible(visible)
        elif key == "input":
            if hasattr(self, "input_widget"):
                self.input_widget.setVisible(visible)
        elif key == "mathml":
            if hasattr(self, "output_widget"):
                self.output_widget.setVisible(visible)
        elif key == "linear":
            if hasattr(self, "linear_widget"):
                self.linear_widget.setVisible(visible)
        elif key == "preview":
            if hasattr(self, "preview_container"):
                self.preview_container.setVisible(visible)

    # ------------------------------------------------------------------
    def _show_all_sections(self):
        """روشن کردن همه‌ی بخش‌ها با یک کلیک."""
        for btn in self.section_buttons.values():
            btn.setChecked(True)
    # ================================================================
    # پنجره‌ی «درباره»
    # ================================================================
    def _show_about_dialog(self):
        """باز کردن پنجره‌ی درباره‌ی نرم‌افزار."""
        dialog = QDialog(self)
        dialog.setWindowTitle("درباره‌ی نرم‌افزار")
        dialog.setMinimumSize(540, 520)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # --- عنوان ---
        title = QLabel("LaTeX → MathML + SVG / PNG")
        title_font = QFont()
        title_font.setPointSize(15)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #4a7fc1;")
        layout.addWidget(title)

        # --- نسخه ---
        version = QLabel("نسخه ۱.۰.۰")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("color: #6b7c93; font-size: 11px;")
        layout.addWidget(version)

        # --- محتوای اصلی (قابل ویرایش) ---
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setStyleSheet("""
            QTextBrowser {
                background-color: #ffffff;
                color: #2c3e50;
                border: 1px solid #d0d7de;
                border-radius: 6px;
                padding: 12px;
                font-size: 12px;
            }
        """)
        browser.setHtml(self._about_html_content())
        layout.addWidget(browser, 1)

        # --- دکمه‌ی بستن ---
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.button(QDialogButtonBox.Close).setText("بستن")
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        dialog.exec()

    # ------------------------------------------------------------------
    @staticmethod
    def _about_html_content() -> str:
        """
        محتوای HTML پنجره‌ی درباره.

        این متد را ویرایش کن تا توضیحات نرم‌افزار، کتابخانه‌ها و
        اطلاعات سازنده را تغییر دهی.
        """
        return """
        <div dir="rtl" style="font-family: 'Segoe UI', Tahoma; line-height: 1.7;">

            <h3 style="color: #4a7fc1; margin-bottom: 6px;">درباره‌ی نرم‌افزار</h3>
            <p style="margin-top: 0;">
                این نرم‌افزار برای تبدیل فرمول‌های LaTeX به فرمت‌های
                <b>MathML</b>، <b>SVG</b>، <b>PNG</b> و <b>متن خطی</b> طراحی شده است.
                رابط کاربری با <b>PySide6</b> (Qt for Python) ساخته شده و امکان
                پیش‌نمایش زنده‌ی فرمول‌ها را فراهم می‌کند.
            </p>

            <h3 style="color: #4a7fc1; margin-bottom: 6px;">امکانات</h3>
            <ul style="margin-top: 0;">
                <li>تبدیل خودکار LaTeX به MathML</li>
                <li>تولید تصویر SVG با قابلیت مقیاس‌بندی</li>
                <li>ذخیره و کپی به‌صورت PNG (شفاف یا سفید)</li>
                <li>درگ مستقیم SVG به Inkscape</li>
                <li>استخراج متن خطی قابل انتخاب از فرمول</li>
                <li>پنل جامع نمادهای LaTeX با قابلیت درج سریع</li>
            </ul>

            <h3 style="color: #4a7fc1; margin-bottom: 6px;">کتابخانه‌های استفاده‌شده</h3>
            <ul style="margin-top: 0;">
                <li><b>PySide6</b> — رابط کاربری Qt</li>
                <li><b>latex2mathml</b> — تبدیل LaTeX به MathML</li>
                <li><b>mathra</b> — تبدیل LaTeX به SVG با لایه‌ی متنی</li>
                <li><b>PyInstaller</b> — بسته‌بندی به فایل اجرایی</li>
            </ul>

            <h3 style="color: #4a7fc1; margin-bottom: 6px;">سازنده</h3>
            <p style="margin-top: 0;">
                <b>علیرضا جهان</b><br>
                ایمیل: <a href="mailto:you@example.com">alireza98jahan@gmail.com</a><br>
                وب‌سایت: <a>---</a>
            </p>

            <h3 style="color: #4a7fc1; margin-bottom: 6px;">مجوز</h3>
            <p style="margin-top: 0;">
                این نرم‌افزار تحت مجوز <b>MIT</b> منتشر می‌شود.
            </p>

            <p style="text-align: center; color: #888; font-size: 10px; margin-top: 20px;">
                ساخته‌شده با ❤ در پایتون و Qt
            </p>

        </div>
        """
    # ------------------------------------------------------------------
    def _build_left_button_column(self) -> QWidget:
        widget = QWidget()
        widget.setObjectName("ButtonColumn")
        widget.setStyleSheet(BUTTON_COLUMN_STYLE)
        widget.setMinimumWidth(200)
        widget.setMaximumWidth(240)

        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        title = QLabel("ابزارها")
        title.setStyleSheet(COLUMN_TITLE_STYLE)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        scale_title = QLabel("مقیاس (۱.۰ = ۱۴pt):")
        scale_title.setStyleSheet(LABEL_MUTED_STYLE)
        layout.addWidget(scale_title)

        self.scale_spin = QDoubleSpinBox()
        self.scale_spin.setRange(SVG_SCALE_MIN, SVG_SCALE_MAX)
        self.scale_spin.setSingleStep(SVG_SCALE_STEP)
        self.scale_spin.setDecimals(2)
        self.scale_spin.setValue(SVG_SCALE_DEFAULT)
        self.scale_spin.setSuffix(" ×")
        self.scale_spin.setStyleSheet(SCALE_SPIN_STYLE)
        self.scale_spin.setToolTip(
            "ضریب مقیاس: ۱.۰ = فونت ۱۴pt، ۲.۰ = ۲۸pt، ۰.۵ = ۷pt"
        )
        layout.addWidget(self.scale_spin)

        self.reset_scale_btn = QPushButton("بازنشانی به 1×")
        self.reset_scale_btn.setStyleSheet(SMALL_BUTTON_STYLE)
        self.reset_scale_btn.setCursor(Qt.PointingHandCursor)
        layout.addWidget(self.reset_scale_btn)

        layout.addWidget(self._make_separator())

        # --- دکمه‌ها (بدون toggle_symbols_btn) ---
        self.copy_mathml_btn = QPushButton("کپی MathML")
        self.save_svg_btn = QPushButton("ذخیره SVG")
        self.save_png_btn = QPushButton("ذخیره PNG")
        self.copy_png_btn = QPushButton("کپی PNG")
        self.copy_svg_btn = QPushButton("کپی کد SVG")
        self.copy_svg_inkscape_btn = QPushButton("کپی SVG برای Inkscape")

        ordered_buttons = [
            self.copy_mathml_btn,
            self.save_svg_btn,
            self.save_png_btn,
            self.copy_png_btn,
            self.copy_svg_btn,
            self.copy_svg_inkscape_btn,
        ]

        for btn in ordered_buttons:
            btn.setStyleSheet(TOOL_BUTTON_STYLE)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn.setCursor(Qt.PointingHandCursor)

        for i, btn in enumerate(ordered_buttons):
            if i > 0:
                layout.addStretch(1)
            layout.addWidget(btn)

        layout.addStretch(2)
        layout.addWidget(self._make_separator())

        self.status_label = QLabel("آماده")
        self.status_label.setWordWrap(True)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(STATUS_LABEL_STYLE)
        layout.addWidget(self.status_label)

        return widget

    # ------------------------------------------------------------------
    @staticmethod
    def _make_separator() -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(SEPARATOR_STYLE)
        return line

    # ------------------------------------------------------------------
    def _build_main_content(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)

        self.main_splitter = QSplitter(Qt.Vertical)
        self.main_splitter.setStyleSheet(SPLITTER_STYLE)

        self.top_section = self._build_top_section()
        self.main_splitter.addWidget(self.top_section)

        self.linear_widget = self._build_linear_section()
        self.main_splitter.addWidget(self.linear_widget)

        self.preview_container = self._build_preview_section()
        self.main_splitter.addWidget(self.preview_container)

        self.main_splitter.setSizes([300, 100, 400])
        self.main_splitter.setChildrenCollapsible(True)

        layout.addWidget(self.main_splitter, 1)
        return widget

    # ------------------------------------------------------------------
    def _build_top_section(self) -> QSplitter:
        self.top_splitter = QSplitter(Qt.Horizontal)
        self.top_splitter.setStyleSheet(SPLITTER_STYLE)

        # --- ورودی ---
        self.input_widget = QWidget()
        input_layout = QVBoxLayout(self.input_widget)
        input_layout.setContentsMargins(0, 0, 0, 0)

        input_header = QHBoxLayout()

        input_label = QLabel("ورودی LaTeX:")
        input_label.setStyleSheet(LABEL_STYLE)
        input_header.addWidget(input_label)
        input_header.addStretch()

        self.font_minus_btn = QPushButton("−")
        self.font_minus_btn.setFixedSize(28, 26)
        self.font_minus_btn.setToolTip("کوچک کردن فونت ورودی LaTeX")
        self.font_minus_btn.setStyleSheet(SMALL_BUTTON_STYLE)
        self.font_minus_btn.setCursor(Qt.PointingHandCursor)

        self.font_plus_btn = QPushButton("+")
        self.font_plus_btn.setFixedSize(28, 26)
        self.font_plus_btn.setToolTip("بزرگ کردن فونت ورودی LaTeX")
        self.font_plus_btn.setStyleSheet(SMALL_BUTTON_STYLE)
        self.font_plus_btn.setCursor(Qt.PointingHandCursor)

        input_header.addWidget(self.font_minus_btn)
        input_header.addWidget(self.font_plus_btn)

        input_layout.addLayout(input_header)

        self.input_edit = QPlainTextEdit()
        self.input_edit.setPlaceholderText(r"مثال: \frac{a}{b} + \sqrt{x^2 + y^2}")
        self.input_edit.setPlainText(DEFAULT_LATEX)
        self._apply_input_font()
        input_layout.addWidget(self.input_edit)

        # --- خروجی MathML ---
        self.output_widget = QWidget()
        output_layout = QVBoxLayout(self.output_widget)
        output_layout.setContentsMargins(0, 0, 0, 0)

        output_label = QLabel("خروجی MathML (خودکار):")
        output_label.setStyleSheet(LABEL_STYLE)
        output_layout.addWidget(output_label)

        self.output_edit = QPlainTextEdit()
        self.output_edit.setReadOnly(True)
        self.output_edit.setFont(self.mono_font)
        self.output_edit.setStyleSheet(TEXT_EDIT_STYLE)
        output_layout.addWidget(self.output_edit)

        self.top_splitter.addWidget(self.input_widget)
        self.top_splitter.addWidget(self.output_widget)
        self.top_splitter.setSizes([550, 550])
        return self.top_splitter

    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    def _build_linear_section(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 6, 0, 0)

        # --- ردیف عنوان + دکمه‌ی کپی ---
        header = QHBoxLayout()

        linear_label = QLabel("متن خطی فرمول (قابل انتخاب و کپی با موس):")
        linear_label.setStyleSheet(LABEL_STYLE)
        header.addWidget(linear_label)
        header.addStretch()

        self.copy_linear_btn = QPushButton("کپی متن خطی")
        self.copy_linear_btn.setFixedHeight(26)
        self.copy_linear_btn.setCursor(Qt.PointingHandCursor)
        self.copy_linear_btn.setStyleSheet(SMALL_BUTTON_STYLE)
        self.copy_linear_btn.setToolTip("کپی متن خطی فرمول در کلیپ‌بورد")
        header.addWidget(self.copy_linear_btn)

        layout.addLayout(header)

        self.linear_edit = QPlainTextEdit()
        self.linear_edit.setReadOnly(True)
        self.linear_edit.setFont(self.mono_font)
        self.linear_edit.setStyleSheet(TEXT_EDIT_STYLE)
        self.linear_edit.setPlaceholderText(
            "متن خطی استخراج‌شده از لایه‌ی mathra اینجا نمایش داده می‌شود..."
        )
        layout.addWidget(self.linear_edit)
        return widget
    # ------------------------------------------------------------------
    def _build_preview_section(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 6, 0, 0)

        preview_label = QLabel(
            "پیش‌نمایش زنده (SVG) — برای انتقال به Inkscape، از این تصویر درگ کنید:"
        )
        preview_label.setStyleSheet(LABEL_STYLE)
        layout.addWidget(preview_label)

        self.preview_widget = ScaledSvgWidget()
        layout.addWidget(self.preview_widget, 1)
        return widget

    # ================================================================
    # اتصال سیگنال‌ها
    # ================================================================
    def _connect_signals(self):
        self.input_edit.textChanged.connect(self._schedule_update)
        self.copy_mathml_btn.clicked.connect(self.copy_mathml)
        self.save_svg_btn.clicked.connect(self.save_svg)
        self.save_png_btn.clicked.connect(self.save_png)
        self.copy_png_btn.clicked.connect(self.copy_png_to_clipboard)
        self.copy_svg_btn.clicked.connect(self.copy_svg_text)
        self.copy_svg_inkscape_btn.clicked.connect(self.copy_svg_for_inkscape)
        self.copy_linear_btn.clicked.connect(self.copy_linear_text)
        self.reset_scale_btn.clicked.connect(
            lambda: self.scale_spin.setValue(SVG_SCALE_DEFAULT)
        )

        self.symbols_panel.symbol_clicked.connect(self.insert_latex_symbol)

        self.font_minus_btn.clicked.connect(self._decrease_input_font)
        self.font_plus_btn.clicked.connect(self._increase_input_font)

        QShortcut(QKeySequence("Ctrl+Return"), self).activated.connect(self._update_all)

    # ================================================================
    # درج نماد از پنل
    # ================================================================
    def insert_latex_symbol(self, latex_code: str):
        cursor = self.input_edit.textCursor()
        cursor.insertText(latex_code)
        self.input_edit.setTextCursor(cursor)
        self.input_edit.setFocus()

    # ================================================================
    # تغییر اندازه‌ی فونت ورودی LaTeX
    # ================================================================
    def _apply_input_font(self):
        """اعمال اندازه‌ی فونت روی کادر ورودی (از طریق stylesheet)."""
        if not hasattr(self, "input_edit") or self.input_edit is None:
            return

        styled = TEXT_EDIT_STYLE.replace(
            "QPlainTextEdit {",
            (
                "QPlainTextEdit {\n"
                "    font-family: Consolas, 'Courier New', monospace;\n"
                f"    font-size: {self.input_font_size}px;"
            ),
            1,
        )
        self.input_edit.setStyleSheet(styled)

        f = QFont("Consolas", self.input_font_size)
        f.setStyleHint(QFont.Monospace)
        self.input_edit.setFont(f)
        self.input_edit.viewport().update()

    def _increase_input_font(self):
        if self.input_font_size < self.input_font_max:
            self.input_font_size += 1
            self._apply_input_font()
            self.status_label.setText(f"✓ اندازه‌ی فونت: {self.input_font_size}")

    def _decrease_input_font(self):
        if self.input_font_size > self.input_font_min:
            self.input_font_size -= 1
            self._apply_input_font()
            self.status_label.setText(f"✓ اندازه‌ی فونت: {self.input_font_size}")

    # ================================================================
    # به‌روزرسانی همه‌ی بخش‌ها
    # ================================================================
    def _schedule_update(self):
        """شروع تایمر برای به‌روزرسانی تاخیردار."""
        self.preview_timer.start()

    def _update_all(self):
        """به‌روزرسانی هم‌زمان MathML، متن خطی و پیش‌نمایش SVG."""
        latex = self.input_edit.toPlainText().strip()

        if not latex:
            self.output_edit.setPlainText("")
            self.linear_edit.setPlainText("")
            self.preview_widget.set_svg("")
            self._has_linear_text = False          # ← اضافه شد
            self.status_label.setText("⚠ ورودی خالی است.")
            return

        # --- MathML ---
        try:
            mathml = latex_to_mathml(latex)
            self.output_edit.setPlainText(mathml)
        except Exception as e:
            self.output_edit.setPlainText("")
            self.status_label.setText(f"✗ خطا در MathML: {e}")
            return

        try:
            raw_svg = latex_to_svg_raw(latex)

            linear = extract_text_layer(raw_svg)
            if linear:
                self.linear_edit.setPlainText(linear)
                self._has_linear_text = True       # ← اضافه شد
            else:
                self.linear_edit.setPlainText("(متن خطی یافت نشد)")
                self._has_linear_text = False      # ← اضافه شد

            clean_svg = strip_text_layer(raw_svg)
            self.preview_widget.set_svg(clean_svg)

            self.status_label.setText("✓ همه‌چیز به‌روز شد.")
        except Exception as e:
            self.linear_edit.setPlainText(f"(خطا: {e})")
            self._has_linear_text = False          # ← اضافه شد
            self.preview_widget.set_svg("")
            self.status_label.setText(f"✗ خطا در SVG: {e}")
    # ================================================================
    # کپی MathML
    # ================================================================
    def copy_mathml(self):
        text = self.output_edit.toPlainText()
        if not text:
            self.status_label.setText("⚠ خروجی‌ای برای کپی نیست.")
            return
        QGuiApplication.clipboard().setText(text)
        self.status_label.setText("✓ MathML کپی شد.")
    # ================================================================
    # کپی متن خطی فرمول
    # ================================================================
     # ================================================================
    # کپی متن خطی فرمول
    # ================================================================
    def copy_linear_text(self):
        if not self._has_linear_text:
            self.status_label.setText("⚠ متن خطی‌ای برای کپی نیست.")
            return
        text = self.linear_edit.toPlainText().strip()
        if not text:
            self.status_label.setText("⚠ متن خطی‌ای برای کپی نیست.")
            return
        QGuiApplication.clipboard().setText(text)
        self.status_label.setText("✓ متن خطی کپی شد.")
    # ================================================================
    # تولید SVG پاک‌سازی‌شده و مقیاس‌بندی‌شده
    # ================================================================
    def _get_scaled_clean_svg(self) -> str | None:
        latex = self.input_edit.toPlainText().strip()
        if not latex:
            self.status_label.setText("⚠ ورودی خالی است.")
            return None
        try:
            raw_svg = latex_to_svg_raw(latex)
            clean_svg = strip_text_layer(raw_svg)
            factor = float(self.scale_spin.value())
            return scale_svg(clean_svg, factor, font_size_pt=14.0)
        except Exception as e:
            self.status_label.setText(f"✗ خطا در SVG: {e}")
            return None
    # ================================================================
    # ذخیره و کپی SVG
    # ================================================================
    def save_svg(self):
        svg = self._get_scaled_clean_svg()
        if not svg:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیره به‌صورت SVG", "", "SVG Files (*.svg)"
        )
        if not path:
            return
        if not path.lower().endswith(".svg"):
            path += ".svg"
        try:
            Path(path).write_text(svg, encoding="utf-8")
            self.status_label.setText(f"✓ SVG ذخیره شد: {Path(path).name}")
        except Exception as e:
            self.status_label.setText(f"✗ خطا: {e}")

    def copy_svg_text(self):
        svg = self._get_scaled_clean_svg()
        if not svg:
            return
        QGuiApplication.clipboard().setText(svg)
        self.status_label.setText("✓ کد SVG کپی شد.")

    def copy_svg_for_inkscape(self):
        svg = self._get_scaled_clean_svg()
        if not svg:
            return

        mime = QMimeData()
        mime.setData("image/svg+xml", svg.encode("utf-8"))
        mime.setData("image/x-inkscape-svg", svg.encode("utf-8"))
        mime.setText(svg)

        QGuiApplication.clipboard().setMimeData(mime)
        self.status_label.setText("✓ SVG کپی شد — در Inkscape Ctrl+V.")

    # ================================================================
    # ذخیره و کپی PNG
    # ================================================================
    def save_png(self):
        svg = self._get_scaled_clean_svg()
        if not svg:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیره به‌صورت PNG", "", "PNG Files (*.png)"
        )
        if not path:
            return
        if not path.lower().endswith(".png"):
            path += ".png"
        try:
            image = render_svg_to_image(svg, background=Qt.transparent)
            if image is None:
                self.status_label.setText("✗ رندر ناموفق بود.")
                return
            if image.save(path, "PNG"):
                self.status_label.setText(f"✓ PNG ذخیره شد: {Path(path).name}")
            else:
                self.status_label.setText("✗ ذخیره‌ی PNG ناموفق بود.")
        except Exception as e:
            self.status_label.setText(f"✗ خطا: {e}")

    def copy_png_to_clipboard(self):
        svg = self._get_scaled_clean_svg()
        if not svg:
            return
        try:
            image = render_svg_to_image(svg, background=Qt.white)
            if image is None:
                self.status_label.setText("✗ رندر ناموفق بود.")
                return
            QGuiApplication.clipboard().setImage(image)
            self.status_label.setText("✓ PNG در کلیپ‌بورد کپی شد.")
        except Exception as e:
            self.status_label.setText(f"✗ خطا: {e}")