"""
تبدیل LaTeX به MathML و SVG.
"""

from latex2mathml.converter import convert
import mathra


def latex_to_mathml(latex: str) -> str:
    """
    تبدیل LaTeX به MathML.
    
    Raises:
        Exception: اگر تبدیل ناموفق باشد.
    """
    return convert(latex)


def latex_to_svg_raw(latex: str) -> str:
    """
    تبدیل LaTeX به SVG خام (شامل لایه‌ی متنی mathra).
    
    Raises:
        Exception: اگر تبدیل ناموفق باشد.
    """
    return mathra.tex_to_svg(latex)