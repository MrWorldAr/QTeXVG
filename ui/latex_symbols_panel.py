"""
پنل کناری نمادهای LaTeX.

این ماژول به‌صورت مستقل طراحی شده تا کاربر بتواند به راحتی
دسته‌بندی‌ها و نمادها را ویرایش کند.

ساختار: دسته‌بندی‌ها به صورت لیست عمودی با قابلیت باز/بسته شدن
(accordion) نمایش داده می‌شوند.

برای افزودن دسته یا نماد جدید، فقط به دیکشنری LATEX_SYMBOLS
در پایین فایل مراجعه کنید.

نحوه‌ی استفاده در main_window:
    from .latex_symbols_panel import LatexSymbolsPanel
    panel = LatexSymbolsPanel()
    panel.symbol_clicked.connect(self.insert_latex_symbol)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QScrollArea,
    QGridLayout, QFrame, QToolButton, QSizePolicy
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt, Signal


# ============================================================
# داده‌ی نمادها
# ساختار: {نام_دسته: [(نمایش, کد_LaTeX, توضیح), ...]}
#
# - نمایش: متنی که روی دکمه نشان داده می‌شود
# - کد_LaTeX: کدی که در کادر ورودی درج می‌شود
# - توضیح: tooltip دکمه (اختیاری، می‌تواند None باشد)
#
# دسته‌بندی بر اساس KLatexFormula Symbol Palette
# ============================================================
LATEX_SYMBOLS = {
    # ============================================================
    # ۱. یونانی کوچک (Greek lowercase)
    # ============================================================
    "یونانی کوچک": [
        (r"α", r"\alpha", "آلفا"),
        (r"β", r"\beta", "بتا"),
        (r"γ", r"\gamma", "گاما"),
        (r"δ", r"\delta", "دلتا"),
        (r"ε", r"\epsilon", "اپسیلون"),
        (r"ζ", r"\zeta", "زتا"),
        (r"η", r"\eta", "اتا"),
        (r"θ", r"\theta", "تتا"),
        (r"ι", r"\iota", "یوتا"),
        (r"κ", r"\kappa", "کاپا"),
        (r"λ", r"\lambda", "لامبدا"),
        (r"μ", r"\mu", "مو"),
        (r"ν", r"\nu", "نو"),
        (r"ξ", r"\xi", "کسی"),
        (r"π", r"\pi", "پی"),
        (r"ρ", r"\rho", "رو"),
        (r"σ", r"\sigma", "سیگما"),
        (r"τ", r"\tau", "تاو"),
        (r"υ", r"\upsilon", "اوپسیلون"),
        (r"φ", r"\phi", "فی"),
        (r"χ", r"\chi", "خی"),
        (r"ψ", r"\psi", "پسی"),
        (r"ω", r"\omega", "اومگا"),
        (r"ϑ", r"\vartheta", "تتای گونه"),
        (r"ϕ", r"\varphi", "فی گونه"),
        (r"ϵ", r"\varepsilon", "اپسیلون گونه"),
        (r"ϱ", r"\varrho", "روی گونه"),
        (r"ς", r"\varsigma", "سیگمای پایانی"),
        (r"ϰ", r"\varkappa", "کاپای گونه"),
        (r"ϖ", r"\varpi", "پی گونه"),
        (r"ϝ", r"\digamma", "دیگاما"),
    ],

    # ============================================================
    # ۲. یونانی بزرگ (Greek uppercase)
    # ============================================================
    "یونانی بزرگ": [
        (r"Γ", r"\Gamma", None),
        (r"Δ", r"\Delta", None),
        (r"Θ", r"\Theta", None),
        (r"Λ", r"\Lambda", None),
        (r"Ξ", r"\Xi", None),
        (r"Π", r"\Pi", None),
        (r"Σ", r"\Sigma", None),
        (r"Υ", r"\Upsilon", None),
        (r"Φ", r"\Phi", None),
        (r"Ψ", r"\Psi", None),
        (r"Ω", r"\Omega", None),
        (r"Ϝ", r"\Digamma", "دیگامای بزرگ"),
    ],

    # ============================================================
    # ۳. کسر و ساختار (Fractions, Roots, Sub/Sup)
    # ============================================================
    "کسر و ساختار": [
        (r"a/b", r"\frac{a}{b}", "کسر ساده"),
        (r"a+b/c", r"\frac{a+b}{c}", "کسر با صورت مرکب"),
        (r"a/b+c", r"\frac{a}{b+c}", "کسر با مخرج مرکب"),
        (r"dfrac", r"\dfrac{a}{b}", "کسر نمایشی بزرگ"),
        (r"tfrac", r"\tfrac{a}{b}", "کسر متنی کوچک"),
        (r"cfrac", r"\cfrac{a}{b}", "کسر پیوسته"),
        (r"genfrac", r"\genfrac{}{}{}{}{a}{b}", "کسر تعمیم‌یافته"),
        (r"a over b", r"{a \over b}", "کسر TeX"),
        (r"a atop b", r"{a \atop b}", "روی هم بدون خط"),
        (r"n choose k", r"\binom{n}{k}", "ترکیب"),
        (r"n choose k big", r"\dbinom{n}{k}", "ترکیب نمایشی"),
        (r"n choose k small", r"\tbinom{n}{k}", "ترکیب متنی"),
        (r"√x", r"\sqrt{x}", "رادیکال"),
        (r"³√x", r"\sqrt[3]{x}", "رادیکال مکعبی"),
        (r"ⁿ√x", r"\sqrt[n]{x}", "رادیکال n-ام"),
        (r"√(a+b)", r"\sqrt{a+b}", "رادیکال مرکب"),
        (r"xⁿ", r"x^{n}", "توان"),
        (r"xₙ", r"x_{n}", "اندیس"),
        (r"xⁿₘ", r"x_{n}^{m}", "توان و اندیس"),
        (r"x^a^b", r"x^{a^{b}}", "توان تودرتو"),
        (r"x_a_b", r"x_{a_{b}}", "اندیس تودرتو"),
        (r"a_b^c", r"a_{b}^{c}", "اندیس و توان"),
        (r"n!", r"n!", "فاکتوریل"),
        (r"n!!", r"n!!", "فاکتوریل دوگانه"),
    ],

    # ============================================================
    # ۴. جداکننده‌های خودکار (Auto-sized Delimiters)
    # ============================================================
    "جداکننده‌های خودکار": [
        (r"(...)", r"\left( a+b \right)", "پرانتز خودکار"),
        (r"[...]", r"\left[ a+b \right]", "کروشه خودکار"),
        (r"{...}", r"\left\{ a+b \right\}", "آکولاد خودکار"),
        (r"|...|", r"\left| a+b \right|", "قدر مطلق خودکار"),
        (r"‖...‖", r"\left\| a+b \right\|", "نرم خودکار"),
        (r"⟨...⟩", r"\left\langle a+b \right\rangle", "زاویه خودکار"),
        (r"⌊...⌋", r"\left\lfloor a+b \right\rfloor", "کف خودکار"),
        (r"⌈...⌉", r"\left\lceil a+b \right\rceil", "سقف خودکار"),
        (r"big(", r"\big( a+b \big)", "پرانتز بزرگ"),
        (r"Big(", r"\Big( a+b \Big)", "پرانتز بزرگ‌تر"),
        (r"bigg(", r"\bigg( a+b \bigg)", "پرانتز خیلی بزرگ"),
        (r"Bigg(", r"\Bigg( a+b \Bigg)", "پرانتز عظیم"),
    ],

    # ============================================================
    # ۵. عملگرهای دودویی (Binary Operators)
    # ============================================================
    "عملگرهای دودویی": [
        (r"±", r"\pm", "به‌علاوه/منها"),
        (r"∓", r"\mp", "منها/به‌علاوه"),
        (r"×", r"\times", "ضرب"),
        (r"÷", r"\div", "تقسیم"),
        (r"·", r"\cdot", "ضرب نقطه‌ای"),
        (r"∘", r"\circ", "ترکیب"),
        (r"∗", r"\ast", "ستاره"),
        (r"⋆", r"\star", "ستاره‌ی توخالی"),
        (r"⊗", r"\otimes", "ضرب تانسوری"),
        (r"⊕", r"\oplus", "جمع مستقیم"),
        (r"⊙", r"\odot", "ضرب دایره‌ای"),
        (r"⊘", r"\oslash", "تقسیم دایره‌ای"),
        (r"∧", r"\wedge", "و منطقی"),
        (r"∨", r"\vee", "یا منطقی"),
        (r"∩", r"\cap", "اشتراک"),
        (r"∪", r"\cup", "اجتماع"),
        (r"⊓", r"\sqcap", "اشتراک مربعی"),
        (r"⊔", r"\sqcup", "اجتماع مربعی"),
        (r"†", r"\dagger", "خنجر"),
        (r"‡", r"\ddagger", "خنجر دوگانه"),
        (r"⋄", r"\diamond", "الماس"),
        (r"△", r"\bigtriangleup", "مثلث بزرگ بالا"),
        (r"▽", r"\bigtriangledown", "مثلث بزرگ پایین"),
        (r"⊞", r"\boxplus", "جمع جعبه‌ای"),
        (r"⊟", r"\boxminus", "تفریق جعبه‌ای"),
        (r"⊠", r"\boxtimes", "ضرب جعبه‌ای"),
        (r"⊡", r"\boxdot", "نقطه جعبه‌ای"),
        (r"⋇", r"\divideontimes", "تقسیم روی ستاره"),
        (r"∔", r"\dotplus", "جمع نقطه‌ای"),
        (r"∸", r"\dotminus", "تفریق نقطه‌ای"),
        (r"⋉", r"\ltimes", "ضرب چپ"),
        (r"⋊", r"\rtimes", "ضرب راست"),
        (r"⨿", r"\amalg", "ترکیب"),
        (r"∖", r"\setminus", "تفاضل مجموعه"),
        (r"⊎", r"\uplus", "اجتماع چندگانه"),
        (r"◁", r"\triangleleft", "مثلث چپ"),
        (r"▷", r"\triangleright", "مثلث راست"),
        (r"⊴", r"\unlhd", "مثلث چپ نرمال"),
        (r"⊵", r"\unrhd", "مثلث راست نرمال"),
        (r"⋈", r"\bowtie", "پاپیون"),
        (r"⋈", r"\Join", "اتصال"),
        (r"≀", r"\wr", "ضرب گره‌ای"),
    ],

    # ============================================================
    # ۶. روابط (Relations)
    # ============================================================
    "روابط": [
        (r"≤", r"\leq", "کمتر یا مساوی"),
        (r"≥", r"\geq", "بیشتر یا مساوی"),
        (r"≠", r"\neq", "نامساوی"),
        (r"≈", r"\approx", "تقریباً"),
        (r"≡", r"\equiv", "هم‌ارز"),
        (r"∼", r"\sim", "شبیه"),
        (r"≃", r"\simeq", "تقریباً مساوی"),
        (r"≅", r"\cong", "هم‌نهشت"),
        (r"∝", r"\propto", "متناسب"),
        (r"≪", r"\ll", "خیلی کمتر"),
        (r"≫", r"\gg", "خیلی بیشتر"),
        (r"≺", r"\prec", "مقدم"),
        (r"≻", r"\succ", "مؤخر"),
        (r"⪯", r"\preceq", "مقدم یا مساوی"),
        (r"⪰", r"\succeq", "مؤخر یا مساوی"),
        (r"⊂", r"\subset", "زیرمجموعه"),
        (r"⊃", r"\supset", "ابرمجموعه"),
        (r"⊆", r"\subseteq", "زیرمجموعه یا مساوی"),
        (r"⊇", r"\supseteq", "ابرمجموعه یا مساوی"),
        (r"⊊", r"\subsetneq", "زیرمجموعه‌ی اکید"),
        (r"⊋", r"\supsetneq", "ابرمجموعه‌ی اکید"),
        (r"⊥", r"\perp", "عمود"),
        (r"∥", r"\parallel", "موازی"),
        (r"∣", r"\mid", "تقسیم‌کننده"),
        (r"∤", r"\nmid", "تقسیم‌نشدنی"),
        (r"⊢", r"\vdash", "اثبات‌پذیر"),
        (r"⊣", r"\dashv", "نتیجه"),
        (r"⊨", r"\models", "مدل"),
        (r"≐", r"\doteq", "مساوی با نقطه"),
        (r"≍", r"\asymp", "هم‌ارز مجانبی"),
        (r"≰", r"\nleq", "نه کوچکتر یا مساوی"),
        (r"≱", r"\ngeq", "نه بزرگتر یا مساوی"),
        (r"≮", r"\nless", "نه کوچکتر"),
        (r"≯", r"\ngtr", "نه بزرگتر"),
        (r"⩽", r"\leqslant", "کمتر یا مساوی شیب‌دار"),
        (r"⩾", r"\geqslant", "بیشتر یا مساوی شیب‌دار"),
        (r"≲", r"\lesssim", "کمتر و شبیه"),
        (r"≳", r"\gtrsim", "بیشتر و شبیه"),
        (r"≶", r"\lessgtr", "کمتر یا بیشتر"),
        (r"≷", r"\gtrless", "بیشتر یا کمتر"),
        (r"≢", r"\nequiv", "نه هم‌ارز"),
        (r"≜", r"\triangleq", "تعریف"),
        (r"≏", r"\bumpeq", "مساوی با کمان"),
        (r"∈", r"\in", "عضو"),
        (r"∉", r"\notin", "عضو نیست"),
        (r"∋", r"\ni", "شامل"),
        (r"⊤", r"\top", "درست / بالا"),
        (r"⊥", r"\bot", "غلط / پایین"),
    ],

    # ============================================================
    # ۷. عملگرهای بزرگ و انتگرال (Big Operators & Integrals)
    # ============================================================
    "عملگرهای بزرگ و انتگرال": [
        (r"∑", r"\sum", "سیگما"),
        (r"∑ᵢⁿ", r"\sum_{i=1}^{n}", "سیگما بازه‌دار"),
        (r"∑∞", r"\sum_{i=1}^{\infty}", "سیگما تا بی‌نهایت"),
        (r"∏", r"\prod", "ضرب"),
        (r"∏ᵢⁿ", r"\prod_{i=1}^{n}", "ضرب بازه‌دار"),
        (r"∐", r"\coprod", "هم‌ضرب"),
        (r"⋃", r"\bigcup", "اجتماع بزرگ"),
        (r"⋃ᵢ", r"\bigcup_{i=1}^{n}", "اجتماع بزرگ با کران"),
        (r"⋂", r"\bigcap", "اشتراک بزرگ"),
        (r"⋂ᵢ", r"\bigcap_{i=1}^{n}", "اشتراک بزرگ با کران"),
        (r"⨁", r"\bigoplus", "جمع مستقیم بزرگ"),
        (r"⨂", r"\bigotimes", "ضرب تانسوری بزرگ"),
        (r"⨀", r"\bigodot", "ضرب دایره‌ای بزرگ"),
        (r"⨄", r"\biguplus", "اجتماع چندگانه بزرگ"),
        (r"⨆", r"\bigsqcup", "اجتماع مربعی بزرگ"),
        (r"⋁", r"\bigvee", "یا منطقی بزرگ"),
        (r"⋀", r"\bigwedge", "و منطقی بزرگ"),
        (r"∫", r"\int", "انتگرال نامعین"),
        (r"∫ᵃᵇ", r"\int_{a}^{b}", "انتگرال معین"),
        (r"∬", r"\iint", "انتگرال دوگانه"),
        (r"∭", r"\iiint", "انتگرال سه‌گانه"),
        (r"⨌", r"\iiiint", "انتگرال چهارگانه"),
        (r"∮", r"\oint", "انتگرال خطی"),
        (r"∯", r"\oiint", "انتگرال سطحی"),
        (r"∰", r"\oiiint", "انتگرال حجمی"),
        (r"∫⋯", r"\idotsint", "انتگرال چندگانه"),
        (r"lim", r"\lim_{x \to 0}", "حد"),
        (r"lim∞", r"\lim_{x \to \infty}", "حد تا بی‌نهایت"),
        (r"limsup", r"\limsup_{n \to \infty}", "حد سوپرمم"),
        (r"liminf", r"\liminf_{n \to \infty}", "حد اینفیمم"),
        (r"max", r"\max_{x}", "بیشینه"),
        (r"min", r"\min_{x}", "کمینه"),
        (r"sup", r"\sup_{x}", "سوپرمم"),
        (r"inf", r"\inf_{x}", "اینفیمم"),
    ],

    # ============================================================
    # ۸. فلش‌ها (Arrows)
    # ============================================================
    "فلش‌ها": [
        (r"→", r"\rightarrow", "راست"),
        (r"←", r"\leftarrow", "چپ"),
        (r"↔", r"\leftrightarrow", "دوطرفه"),
        (r"⇒", r"\Rightarrow", "استلزام"),
        (r"⇐", r"\Leftarrow", "استلزام چپ"),
        (r"⇔", r"\Leftrightarrow", "هم‌ارز"),
        (r"↑", r"\uparrow", "بالا"),
        (r"↓", r"\downarrow", "پایین"),
        (r"↕", r"\updownarrow", "بالا-پایین"),
        (r"↦", r"\mapsto", "نگاشت"),
        (r"⟶", r"\longrightarrow", "راست بلند"),
        (r"⟵", r"\longleftarrow", "چپ بلند"),
        (r"⟹", r"\Longrightarrow", "استلزام راست بلند"),
        (r"⟸", r"\Longleftarrow", "استلزام چپ بلند"),
        (r"⟺", r"\Longleftrightarrow", "هم‌ارز بلند"),
        (r"↗", r"\nearrow", "راست-بالا"),
        (r"↘", r"\searrow", "راست-پایین"),
        (r"↙", r"\swarrow", "چپ-پایین"),
        (r"↖", r"\nwarrow", "چپ-بالا"),
        (r"↪", r"\hookrightarrow", "راست قلاب‌دار"),
        (r"↩", r"\hookleftarrow", "چپ قلاب‌دار"),
        (r"⇀", r"\rightharpoonup", "راست قلاب‌بالا"),
        (r"↼", r"\leftharpoonup", "چپ قلاب‌بالا"),
        (r"⇌", r"\rightleftharpoons", "تعادل"),
        (r"⇆", r"\leftrightarrows", "چپ-راست"),
        (r"⇄", r"\rightleftarrows", "راست-چپ"),
        (r"⇋", r"\leftrightharpoons", "چپ-راست قلاب"),
        (r"⇈", r"\upuparrows", "بالا-بالا"),
        (r"⇊", r"\downdownarrows", "پایین-پایین"),
        (r"⇉", r"\rightrightarrows", "راست-راست"),
        (r"⇇", r"\leftleftarrows", "چپ-چپ"),
        (r"↺", r"\circlearrowleft", "دایره چپ"),
        (r"↻", r"\circlearrowright", "دایره راست"),
        (r"↶", r"\curvearrowleft", "منحنی چپ"),
        (r"↷", r"\curvearrowright", "منحنی راست"),
        (r"⇝", r"\rightsquigarrow", "راست موج‌دار"),
        (r"⇜", r"\leftsquigarrow", "چپ موج‌دار"),
        (r"↞", r"\twoheadleftarrow", "چپ دو سر"),
        (r"↠", r"\twoheadrightarrow", "راست دو سر"),
        (r"⇢", r"\dashrightarrow", "راست خط‌چین"),
        (r"⇠", r"\dashleftarrow", "چپ خط‌چین"),
        (r"⇚", r"\Lleftarrow", "چپ سه‌گانه"),
        (r"⇛", r"\Rrightarrow", "راست سه‌گانه"),
    ],

    # ============================================================
    # ۹. فلش‌های برچسب‌دار (Labeled Arrows)
    # ============================================================
    "فلش‌های برچسب‌دار": [
        (r"→f", r"\xrightarrow{f}", "فلش راست با برچسب"),
        (r"←f", r"\xleftarrow{f}", "فلش چپ با برچسب"),
        (r"→f(x)", r"\xrightarrow{f(x)}", "فلش راست با برچسب تابع"),
        (r"⇒f", r"\xRightarrow{f}", "استلزام با برچسب"),
        (r"⇔f", r"\xLeftrightarrow{f}", "هم‌ارز با برچسب"),
        (r"↦f", r"\xmapsto{f}", "نگاشت با برچسب"),
        (r"a→b", r"a \xrightarrow{b} c", "فلش با برچسب میانی"),
        (r"⇌ab", r"\xrightleftharpoons{a}{b}", "تعادل با دو برچسب"),
        (r"a=b", r"a \stackrel{def}{=} b", "تعریف با پشته"),
        (r"a=b", r"a \overset{def}{=} b", "روی مساوی"),
        (r"a=b", r"a \underset{def}{=} b", "زیر مساوی"),
    ],

    # ============================================================
    # ۱۰. توابع و عملگرهای نام‌دار (Functions & Named Operators)
    # ============================================================
    "توابع": [
        (r"sin", r"\sin", "سینوس"),
        (r"cos", r"\cos", "کسینوس"),
        (r"tan", r"\tan", "تانژانت"),
        (r"cot", r"\cot", "کتانژانت"),
        (r"sec", r"\sec", "سکانت"),
        (r"csc", r"\csc", "کسکانت"),
        (r"arcsin", r"\arcsin", "آرک‌سینوس"),
        (r"arccos", r"\arccos", "آرک‌کسینوس"),
        (r"arctan", r"\arctan", "آرک‌تانژانت"),
        (r"sinh", r"\sinh", "سینوس هایپربولیک"),
        (r"cosh", r"\cosh", "کسینوس هایپربولیک"),
        (r"tanh", r"\tanh", "تانژانت هایپربولیک"),
        (r"coth", r"\coth", "کتانژانت هایپربولیک"),
        (r"log", r"\log", "لگاریتم"),
        (r"ln", r"\ln", "لگاریتم طبیعی"),
        (r"lg", r"\lg", "لگاریتم مبنای ۱۰"),
        (r"exp", r"\exp", "نمایی"),
        (r"arg", r"\arg", "آرگومان"),
        (r"det", r"\det", "دترمینان"),
        (r"dim", r"\dim", "بعد"),
        (r"ker", r"\ker", "کرنل"),
        (r"deg", r"\deg", "درجه"),
        (r"gcd", r"\gcd", "ب.م.م"),
        (r"lcm", r"\operatorname{lcm}", "ک.م.م"),
        (r"hom", r"\hom", "همومورفیسم"),
        (r"Pr", r"\Pr", "احتمال"),
        (r"tr", r"\operatorname{tr}", "رد"),
        (r"rank", r"\operatorname{rank}", "رتبه"),
        (r"supp", r"\operatorname{supp}", "تکیه‌گاه"),
        (r"argmax", r"\operatorname*{argmax}_{x}", "آرگ‌بیشینه"),
        (r"argmin", r"\operatorname*{argmin}_{x}", "آرگ‌کمینه"),
        (r"mod", r"a \bmod b", "باقیمانده"),
        (r"pmod", r"a \pmod{m}", "هم‌نهشتی با پرانتز"),
        (r"bmod", r"a \bmod m", "هم‌نهشتی بدون پرانتز"),
        (r"opname", r"\operatorname{foo}", "عملگر سفارشی"),
        (r"Declare", r"\DeclareMathOperator{\foo}{foo}", "تعریف عملگر"),
    ],

    # ============================================================
    # ۱۱. نمادهای تحلیلی (Analytic Symbols)
    # ============================================================
    "نمادهای تحلیلی": [
        (r"∂", r"\partial", "مشتق جزئی"),
        (r"∇", r"\nabla", "نابلا / گرادیان"),
        (r"∞", r"\infty", "بی‌نهایت"),
        (r"ℏ", r"\hbar", "اچ‌بار"),
        (r"ℓ", r"\ell", "ال"),
        (r"℘", r"\wp", "پی‌کالیگرافی"),
        (r"ℜ", r"\Re", "بخش حقیقی"),
        (r"ℑ", r"\Im", "بخش موهومی"),
        (r"∠", r"\angle", "زاویه"),
        (r"△", r"\triangle", "مثلث"),
        (r"□", r"\square", "مربع"),
        (r"◊", r"\lozenge", "لوزی"),
        (r"∡", r"\measuredangle", "زاویه اندازه‌گیری‌شده"),
        (r"℧", r"\mho", "رسانایی"),
        (r"√", r"\surd", "رادیکال (فقط علامت)"),
        (r"∁", r"\complement", "مکمل"),
    ],
        # ============================================================
    # ۱۲. آکولاد و خط روی/زیر (Braces, Over/Under)
    # ============================================================
    "آکولاد و خط روی/زیر": [
        (r"⏞", r"\overbrace{a+b}^{n}", "آکولاد روی"),
        (r"⏟", r"\underbrace{a+b}_{n}", "آکولاد زیر"),
        (r"⏞+", r"\overbrace{a+b+c}^{n \text{ terms}}", "آکولاد روی با متن"),
        (r"⏟+", r"\underbrace{a+b+c}_{n \text{ terms}}", "آکولاد زیر با متن"),
        (r"a̅", r"\overline{a+b}", "خط روی"),
        (r"a̲", r"\underline{a+b}", "خط زیر"),
        (r"a⃗", r"\overrightarrow{AB}", "فلش روی راست"),
        (r"a⃖", r"\overleftarrow{AB}", "فلش روی چپ"),
        (r"a↔", r"\overleftrightarrow{AB}", "فلش روی دوطرفه"),
        (r"â", r"\widehat{abc}", "کلاه بزرگ"),
        (r"ã", r"\widetilde{abc}", "تیلدای بزرگ"),
        (r"x̄", r"\bar{x}", "میانگین"),
        (r"x̂", r"\hat{x}", "کلاه"),
        (r"x̃", r"\tilde{x}", "تیلدا"),
        (r"x⃗", r"\vec{x}", "بردار"),
        (r"ẋ", r"\dot{x}", "نقطه"),
        (r"ẍ", r"\ddot{x}", "دو نقطه"),
        (r"x⃛", r"\dddot{x}", "سه نقطه"),
        (r"x́", r"\acute{x}", "اکسنت حاد"),
        (r"x̀", r"\grave{x}", "اکسنت گریو"),
        (r"x̆", r"\breve{x}", "برو"),
        (r"x̌", r"\check{x}", "چک"),
    ],

    # ============================================================
    # ۱۳. فونت‌های ریاضی (Math Fonts)
    # ============================================================
    "فونت‌های ریاضی": [
        (r"ℝ", r"\mathbb{R}", "بلک‌بورد (حقیقی)"),
        (r"ℕ", r"\mathbb{N}", "بلک‌بورد (طبیعی)"),
        (r"ℤ", r"\mathbb{Z}", "بلک‌بورد (صحیح)"),
        (r"ℚ", r"\mathbb{Q}", "بلک‌بورد (گویا)"),
        (r"ℂ", r"\mathbb{C}", "بلک‌بورد (مختلط)"),
        (r"𝔸", r"\mathbb{A}", "بلک‌بورد عمومی"),
        (r"𝒜", r"\mathcal{A}", "کالیگرافی"),
        (r"𝔄", r"\mathfrak{A}", "فراکتور"),
        (r"𝖠", r"\mathsf{A}", "سنز-سریف"),
        (r"𝐀", r"\mathbf{A}", "بولد"),
        (r"𝐴", r"\mathit{A}", "ایتالیک"),
        (r"𝒜", r"\mathscr{A}", "اسکریپت"),
        (r"𝙰", r"\mathtt{A}", "مونواسپیس"),
        (r"text", r"\text{متن}", "متن داخل ریاضی"),
        (r"textbf", r"\textbf{bold}", "متن بولد"),
        (r"textit", r"\textit{italic}", "متن ایتالیک"),
        (r"texttt", r"\texttt{mono}", "متن مونو"),
        (r"textrm", r"\textrm{roman}", "متن رومی"),
        (r"textsf", r"\textsf{sans}", "متن سنز"),
        (r"emph", r"\emph{emph}", "تأکید"),
    ],

    # ============================================================
    # ۱۴. کادرها و رنگ‌ها (Boxes & Colors)
    # ============================================================
    "کادرها و رنگ‌ها": [
        (r"boxed", r"\boxed{a+b}", "کادر دور فرمول"),
        (r"fbox", r"\fbox{a+b}", "کادر متنی"),
        (r"color", r"{\color{red} a+b}", "رنگ متن"),
        (r"textcolor", r"\textcolor{red}{a+b}", "رنگ متن (آرگومان دوم)"),
        (r"colorbox", r"\colorbox{yellow}{a+b}", "پس‌زمینه رنگی"),
        (r"fcolorbox", r"\fcolorbox{red}{yellow}{a+b}", "کادر دو رنگ"),
        (r"cancel", r"\cancel{a+b}", "خط زدن راست-بالا"),
        (r"bcancel", r"\bcancel{a+b}", "خط زدن راست-پایین"),
        (r"xcancel", r"\xcancel{a+b}", "خط زدن ضربدری"),
        (r"phantom", r"\phantom{a+b}", "فضای نامرئی"),
        (r"hphantom", r"\hphantom{a+b}", "فضای افقی نامرئی"),
        (r"vphantom", r"\vphantom{a+b}", "فضای عمودی نامرئی"),
        (r"smash", r"\smash{a+b}", "حذف ارتفاع"),
    ],

    # ============================================================
    # ۱۵. جداکننده‌ها (Manual Delimiters)
    # ============================================================
    "جداکننده‌ها": [
        (r"|", r"\vert", "خط عمودی"),
        (r"‖", r"\Vert", "خط عمودی دوگانه"),
        (r"{", r"\lbrace", "آکولاد باز"),
        (r"}", r"\rbrace", "آکولاد بسته"),
        (r"⌊", r"\lfloor", "کف چپ"),
        (r"⌋", r"\rfloor", "کف راست"),
        (r"⌈", r"\lceil", "سقف چپ"),
        (r"⌉", r"\rceil", "سقف راست"),
        (r"⟨", r"\langle", "زاویه چپ"),
        (r"⟩", r"\rangle", "زاویه راست"),
        (r"⟮", r"\lgroup", "گروه چپ"),
        (r"⟯", r"\rgroup", "گروه راست"),
        (r"⟦", r"\llbracket", "کروشه دوگانه چپ"),
        (r"⟧", r"\rrbracket", "کروشه دوگانه راست"),
        (r"⌜", r"\ulcorner", "گوشه بالا-چپ"),
        (r"⌝", r"\urcorner", "گوشه بالا-راست"),
        (r"⌞", r"\llcorner", "گوشه پایین-چپ"),
        (r"⌟", r"\lrcorner", "گوشه پایین-راست"),
    ],

    # ============================================================
    # ۱۶. ماتریس و آرایه (Matrices & Arrays)
    # ============================================================
    "ماتریس و آرایه": [
        (r"pmatrix", r"\begin{pmatrix} a & b \\ c & d \end{pmatrix}", "پرانتزدار"),
        (r"bmatrix", r"\begin{bmatrix} a & b \\ c & d \end{bmatrix}", "کروشه‌دار"),
        (r"Bmatrix", r"\begin{Bmatrix} a & b \\ c & d \end{Bmatrix}", "آکولادی"),
        (r"vmatrix", r"\begin{vmatrix} a & b \\ c & d \end{vmatrix}", "دترمینان"),
        (r"Vmatrix", r"\begin{Vmatrix} a & b \\ c & d \end{Vmatrix}", "نرم"),
        (r"matrix", r"\begin{matrix} a & b \\ c & d \end{matrix}", "بدون کروشه"),
        (r"smallmatrix", r"\begin{smallmatrix} a & b \\ c & d \end{smallmatrix}", "کوچک"),
        (r"array", r"\begin{array}{cc} a & b \\ c & d \end{array}", "آرایه"),
        (r"cases", r"\begin{cases} a & x>0 \\ b & x\leq 0 \end{cases}", "حالت‌ها"),
        (r"aligned", r"\begin{aligned} a &= b \\ c &= d \end{aligned}", "هم‌ترازی"),
        (r"gather", r"\begin{gather} a = b \\ c = d \end{gather}", "تجمیع"),
        (r"split", r"\begin{split} a &= b+c \\ &= d \end{split}", "شکستن"),
        (r"eqnarray", r"\begin{eqnarray} a &=& b \\ c &=& d \end{eqnarray}", "آرایه معادلات"),
        (r"substack", r"\substack{a \\ b}", "پشته زیرنویس"),
        (r"subarray", r"\begin{subarray}{c} a \\ b \end{subarray}", "زیرآرایه"),
    ],

    # ============================================================
    # ۱۷. محیط‌های ساختاری (Structural Environments)
    # ============================================================
    "محیط‌های ساختاری": [
        (r"itemize", r"\begin{itemize}\n    \item \n\end{itemize}", "لیست نقطه‌ای"),
        (r"enumerate", r"\begin{enumerate}\n    \item \n\end{enumerate}", "لیست شماره‌دار"),
        (r"description", r"\begin{description}\n    \item[] \n\end{description}", "لیست توضیحی"),
        (r"equation", r"\begin{equation}\n    \n\end{equation}", "معادله شماره‌دار"),
        (r"equation*", r"\begin{equation*}\n    \n\end{equation*}", "معادله بدون شماره"),
        (r"align", r"\begin{align}\n    \n\end{align}", "هم‌ترازی شماره‌دار"),
        (r"align*", r"\begin{align*}\n    \n\end{align*}", "هم‌ترازی بدون شماره"),
        (r"center", r"\begin{center}\n    \n\end{center}", "وسط‌چین"),
        (r"flushleft", r"\begin{flushleft}\n    \n\end{flushleft}", "چپ‌چین"),
        (r"flushright", r"\begin{flushright}\n    \n\end{flushright}", "راست‌چین"),
        (r"quote", r"\begin{quote}\n    \n\end{quote}", "نقل قول"),
        (r"verbatim", r"\begin{verbatim}\n    \n\end{verbatim}", "متن خام"),
        (r"tabular", r"\begin{tabular}{ccc}\n    a & b & c \\\\\n\end{tabular}", "جدول"),
        (r"table", r"\begin{table}\n    \n\end{table}", "محیط جدول"),
        (r"figure", r"\begin{figure}\n    \n\end{figure}", "محیط شکل"),
    ],

    # ============================================================
    # ۱۸. ارجاع و برچسب (References & Labels)
    # ============================================================
    "ارجاع و برچسب": [
        (r"label", r"\label{eq:1}", "برچسب معادله"),
        (r"ref", r"\ref{eq:1}", "ارجاع به معادله"),
        (r"eqref", r"\eqref{eq:1}", "ارجاع با پرانتز"),
        (r"cite", r"\cite{key}", "استناد"),
        (r"footnote", r"\footnote{پانویس}", "پانویس"),
        (r"url", r"\url{https://example.com}", "نشانی"),
        (r"href", r"\href{https://example.com}{متن}", "لینک"),
        (r"tag", r"\tag{1}", "برچسب دستی"),
        (r"caption", r"\caption{عنوان}", "عنوان جدول/شکل"),
    ],

    # ============================================================
    # ۱۹. فاصله‌ها (Spacing)
    # ============================================================
    "فاصله‌ها": [
        (r"␣", r"\,", "فاصله‌ی نازک"),
        (r"␣␣", r"\:", "فاصله‌ی متوسط"),
        (r"␣␣␣", r"\;", "فاصله‌ی ضخیم"),
        (r"␣!", r"\!", "فاصله‌ی منفی"),
        (r"␣quad", r"\quad", "فاصله‌ی کوآد"),
        (r"␣qquad", r"\qquad", "فاصله‌ی کوآد دوگانه"),
        (r"␣space", r"\ ", "فاصله‌ی معمولی"),
        (r"␣0.5", r"\hspace{0.5cm}", "فاصله‌ی افقی دلخواه"),
        (r"␣*", r"\hspace*{0.5cm}", "فاصله‌ی غیرقابل شکستن"),
        (r"␣en", r"\enspace", "فاصله‌ی en"),
        (r"␣vfill", r"\vspace{1cm}", "فاصله‌ی عمودی"),
        (r"␣newline", r"\\", "خط جدید"),
        (r"␣noindent", r"\noindent", "بدون تورفتگی"),
    ],

    # ============================================================
    # ۲۰. نمادهای متفرقه (Miscellaneous Symbols)
    # ============================================================
    "نمادهای متفرقه": [
        (r"…", r"\ldots", "نقطه‌چین پایین"),
        (r"⋯", r"\cdots", "نقطه‌چین وسط"),
        (r"⋮", r"\vdots", "نقطه‌چین عمودی"),
        (r"⋱", r"\ddots", "نقطه‌چین مورب"),
        (r"ℵ", r"\aleph", "الف"),
        (r"ℶ", r"\beth", "بت"),
        (r"ℷ", r"\gimel", "گیمل"),
        (r"ℸ", r"\daleth", "دالت"),
        (r"′", r"\prime", "پریم"),
        (r"″", r"\prime\prime", "پریم دوگانه"),
        (r"∅", r"\emptyset", "تهی"),
        (r"∅", r"\varnothing", "تهی (گونه)"),
        (r"∃", r"\exists", "وجود دارد"),
        (r"∄", r"\nexists", "وجود ندارد"),
        (r"∀", r"\forall", "برای همه"),
        (r"¬", r"\neg", "نقیض"),
        (r"♣", r"\clubsuit", "خشت"),
        (r"♯", r"\sharp", "دییز"),
        (r"♢", r"\diamondsuit", "الماس"),
        (r"♡", r"\heartsuit", "دل"),
        (r"♠", r"\spadesuit", "پیک"),
        (r"♭", r"\flat", "بمل"),
        (r"♮", r"\natural", "بکار"),
        (r"★", r"\bigstar", "ستاره بزرگ"),
        (r"✓", r"\checkmark", "تیک"),
        (r"ð", r"\eth", "ات"),
        (r"Ⓢ", r"\circledS", "اس دایره‌ای"),
        (r"°", r"^{\circ}", "درجه"),
        (r"§", r"\S", "بند"),
        (r"¶", r"\P", "پاراگراف"),
        (r"©", r"\copyright", "کپی‌رایت"),
        (r"£", r"\pounds", "پوند"),
        (r"€", r"\euro", "یورو"),
        (r"$", r"\$", "دلار"),
        (r"%", r"\%", "درصد"),
        (r"#", r"\#", "هش"),
        (r"&", r"\&", "امپرسند"),
        (r"_", r"\_", "زیرخط"),
        (r"{", r"\{", "آکولاد باز متنی"),
        (r"}", r"\}", "آکولاد بسته متنی"),
    ],

    # ============================================================
    # ۲۱. نمادهای متنی و اکسنت‌های لاتین (Text Symbols)
    # ============================================================
    "نمادهای متنی": [
        (r"á", r"\'{a}", "آ با اکسنت"),
        (r"à", r"\`{a}", "آ با گریو"),
        (r"â", r"\^{a}", "آ با کلاه"),
        (r"ä", r"\"{a}", "آ با دونقطه"),
        (r"ã", r"\~{a}", "آ با تیلدا"),
        (r"å", r"\r{a}", "آ با حلقه"),
        (r"ç", r"\c{c}", "س سدیل"),
        (r"ñ", r"\~{n}", "ن با تیلدا"),
        (r"ø", r"\o", "او با اسلش"),
        (r"Ø", r"\O", "او بزرگ با اسلش"),
        (r"æ", r"\ae", "ای-ای"),
        (r"Æ", r"\AE", "ای-ای بزرگ"),
        (r"œ", r"\oe", "او-ای"),
        (r"Œ", r"\OE", "او-ای بزرگ"),
        (r"ß", r"\ss", "اس‌ست"),
        (r"¿", r"\textquestiondown", "علامت سؤال وارونه"),
        (r"¡", r"\textexclamdown", "علامت تعجب وارونه"),
        (r"†", r"\dag", "خنجر متنی"),
        (r"‡", r"\ddag", "خنجر دوگانه متنی"),
    ],

    # ============================================================
    # ۲۲. ریاضیات گسسته (Discrete Math)
    # ============================================================
    "ریاضیات گسسته": [
        (r"n mod m", r"n \bmod m", "باقیمانده"),
        (r"a≡b (mod m)", r"a \equiv b \pmod{m}", "هم‌نهشتی با پرانتز"),
        (r"a≡b mod m", r"a \equiv b \mod{m}", "هم‌نهشتی بدون پرانتز"),
        (r"a≡b (m)", r"a \equiv b \pod{m}", "هم‌نهشتی با پرانتز دلخواه"),
        (r"n choose k", r"\binom{n}{k}", "ترکیب"),
        (r"nPk", r"n^{\underline{k}}", "جایگشت"),
        (r"P(n,k)", r"P(n,k)", "جایگشت صریح"),
        (r"C(n,k)", r"C(n,k)", "ترکیب صریح"),
        (r"n!", r"n!", "فاکتوریل"),
        (r"⌊x⌋", r"\lfloor x \rfloor", "کف"),
        (r"⌈x⌉", r"\lceil x \rceil", "سقف"),
    ],
}
# ============================================================
# تنظیمات ظاهری دکمه‌های نماد (قابل تغییر)
# ============================================================
SYMBOL_BUTTON_WIDTH = 50       # عرض هر دکمه (پیکسل)
SYMBOL_BUTTON_HEIGHT = 40      # ارتفاع هر دکمه (پیکسل)
SYMBOL_COLUMNS = 5             # تعداد ستون‌ها در هر ردیف
SYMBOL_FONT_LARGE = 20         # فونت برای نمادهای تک/دو کاراکتری (مثل α، ≤، →)
SYMBOL_FONT_MEDIUM = 18        # فونت برای نمادهای ۳ تا ۵ کاراکتری (مثل sin، lim)
SYMBOL_FONT_SMALL = 12         # فونت برای متن‌های بلند (مثل arcsin، aligned)
SYMBOL_GRID_SPACING = 0        # فاصله‌ی بین دکمه‌ها

# ============================================================
# کلاس بخش قابل باز/بسته شدن (accordion)
# ============================================================
# ============================================================
# کلاس بخش قابل باز/بسته شدن (accordion)
# ============================================================
class _CollapsibleSection(QWidget):
    """
    یک بخش قابل باز/بسته شدن (accordion) با دکمه‌های شبکه‌ای.
    """

    def __init__(self, title: str, symbols: list, parent=None):
        super().__init__(parent)
        self._symbols = symbols
        self._expanded = False
        self._build_ui(title)

    # ------------------------------------------------------------
    def _build_ui(self, title: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(2)

        # --- دکمه‌ی عنوان (کلیک برای باز/بسته) ---
        self.header_btn = QToolButton()
        self.header_btn.setText(f"▶  {title}")
        self.header_btn.setCheckable(True)
        self.header_btn.setChecked(False)
        self.header_btn.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.header_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.header_btn.setStyleSheet(
            "QToolButton {"
            "  text-align: left;"
            "  padding: 7px 10px;"
            "  border: 1px solid #ccc;"
            "  border-radius: 4px;"
            "  background-color: #f0f0f0;"
            "  font-weight: bold;"
            "  font-size: 13px;"
            "}"
            "QToolButton:hover { background-color: #e0e0e0; }"
            "QToolButton:checked { background-color: #d8e8f8; }"
        )
        self.header_btn.clicked.connect(self._on_toggle)
        layout.addWidget(self.header_btn)

        # --- محتوای شبکه‌ای (در ابتدا مخفی) ---
        self.content_widget = QWidget()
        grid = QGridLayout(self.content_widget)
        grid.setContentsMargins(6, 4, 6, 4)
        grid.setSpacing(SYMBOL_GRID_SPACING)

        for index, (display, latex_code, tooltip) in enumerate(self._symbols):
            btn = self._make_symbol_button(display, latex_code, tooltip)

            row = index // SYMBOL_COLUMNS
            col = index % SYMBOL_COLUMNS
            grid.addWidget(btn, row, col)

        grid.setRowStretch(grid.rowCount(), 1)
        self.content_widget.setVisible(False)
        layout.addWidget(self.content_widget)

    # ------------------------------------------------------------
       # ------------------------------------------------------------
    @staticmethod
    def _make_symbol_button(display: str, latex_code: str, tooltip) -> QPushButton:
        """ساخت یک دکمه‌ی نماد با اندازه و فونت مناسب طول محتوا."""
        btn = QPushButton(display)
        btn.setFixedSize(SYMBOL_BUTTON_WIDTH, SYMBOL_BUTTON_HEIGHT)
        btn.setToolTip(tooltip or latex_code)
        btn.setCursor(Qt.PointingHandCursor)

        # --- انتخاب اندازه‌ی فونت بر اساس طول متن ---
        length = len(display)
        if length <= 2:
            size = SYMBOL_FONT_LARGE
        elif length <= 5:
            size = SYMBOL_FONT_MEDIUM
        else:
            size = SYMBOL_FONT_SMALL

        # ⚠ مهم: font-size را از طریق stylesheet تنظیم می‌کنیم،
        # چون استایل سراسری QWidget { font-size: 12px } روی setFont
        # اولویت دارد و آن را نادیده می‌گیرد.
        btn.setStyleSheet(f"""
            QPushButton {{
                font-size: {size}pt;
                font-family: "Segoe UI", "Tahoma", sans-serif;
                padding: 0px;
            }}
        """)

        btn.clicked.connect(
            lambda _checked=False, code=latex_code: btn.parent()
            and _find_panel(btn).symbol_clicked.emit(code)
        )
        return btn
    # ------------------------------------------------------------
    def _on_toggle(self, checked: bool):
        self._expanded = checked
        self.content_widget.setVisible(checked)
        text = self.header_btn.text()
        if text.startswith("▶"):
            self.header_btn.setText("▼" + text[1:])
        elif text.startswith("▼"):
            self.header_btn.setText("▶" + text[1:])

def _find_panel(widget: QWidget) -> "LatexSymbolsPanel | None":
    """بالا رفتن از درخت والدها تا رسیدن به LatexSymbolsPanel."""
    parent = widget.parent()
    while parent is not None and not isinstance(parent, LatexSymbolsPanel):
        parent = parent.parent()
    return parent
# ============================================================
# پنل اصلی نمادها
# ============================================================
class LatexSymbolsPanel(QWidget):
    """
    پنل کناری نمادهای LaTeX با ساختار لیست عمودی accordion.

    سیگنال‌ها:
        symbol_clicked(str): هنگام کلیک روی نماد، کد LaTeX را ارسال می‌کند.
    """

    symbol_clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(300)
        self.setMaximumWidth(500)
        self._build_ui()

    # ------------------------------------------------------------
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        # --- عنوان ---
        title = QLabel("نمادهای LaTeX")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(11)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # --- ناحیه‌ی اسکرول با لیست دسته‌بندی‌ها ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        vbox = QVBoxLayout(container)
        vbox.setContentsMargins(2, 2, 2, 2)
        vbox.setSpacing(3)

        self._sections = []
        for category, symbols in LATEX_SYMBOLS.items():
            section = _CollapsibleSection(category, symbols)
            self._sections.append(section)
            vbox.addWidget(section)

        vbox.addStretch(1)
        scroll.setWidget(container)
        layout.addWidget(scroll, 1)