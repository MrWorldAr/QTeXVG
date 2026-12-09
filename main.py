"""
نقطه‌ی ورود برنامه.

اجرا:
    python main.py
"""

import sys

# این import باید قبل از هر چیز دیگر باشد
# چون config متغیرهای محیطی QtWebEngine را تنظیم می‌کند
import config  # noqa: F401

from PySide6.QtWidgets import QApplication

from ui import LatexToMathMLWindow


def main():
    app = QApplication(sys.argv)
    window = LatexToMathMLWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()