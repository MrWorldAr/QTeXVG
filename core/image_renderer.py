"""
رندر SVG به QImage برای ذخیره یا کپی.
"""

from PySide6.QtCore import Qt, QByteArray, QSize
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

from config import IMAGE_SCALE_FACTOR, DEFAULT_IMAGE_SIZE


def render_svg_to_image(svg: str, background=Qt.transparent) -> QImage | None:
    """
    رندر SVG به QImage با رنگ پس‌زمینه‌ی مشخص.
    
    Args:
        svg: محتوای SVG.
        background: رنگ پس‌زمینه (Qt.transparent یا Qt.white).
    
    Returns:
        QImage رندر‌شده یا None در صورت خطا.
    """
    try:
        renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))

        default_size = renderer.defaultSize()
        if default_size.isEmpty():
            default_size = QSize(*DEFAULT_IMAGE_SIZE)

        target_size = default_size * IMAGE_SCALE_FACTOR

        image = QImage(target_size, QImage.Format_ARGB32)
        image.fill(background)

        painter = QPainter(image)
        renderer.render(painter)
        painter.end()

        return image
    except Exception as e:
        print(f"[render_svg_to_image] خطا: {e}")
        return None