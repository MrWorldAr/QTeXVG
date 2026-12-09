"""
قالب HTML برای پیش‌نمایش زنده‌ی KaTeX.
"""

KATEX_HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <link rel="stylesheet" href="katex/katex.min.css">
    <script src="katex/katex.min.js"></script>
    <style>
        html, body {
            background-color: #ffffff;
            color: #000000;
            margin: 0;
            padding: 0;
            height: 100%;
            overflow: auto;
        }
        body {
            display: flex;
            justify-content: center;
            align-items: center;
            box-sizing: border-box;
            padding: 10px 16px;
            font-size: 26px;
            min-height: 100%;
        }
        #math-container {
            max-width: 100%;
            text-align: center;
            white-space: nowrap;
        }
        .katex-display { margin: 0; }
        .placeholder { color: #888; font-size: 16px; }
        .error { color: #cc0000; font-size: 16px; }
    </style>
</head>
<body>
    <div id="math-container"></div>
    <script>
        function renderMath(latex) {
            const container = document.getElementById('math-container');
            if (!latex || latex.trim() === '') {
                container.innerHTML =
                    '<span class="placeholder">پیش‌نمایش در اینجا نمایش داده می‌شود...</span>';
                return;
            }
            if (typeof katex === 'undefined') {
                container.innerHTML =
                    '<span class="placeholder">در حال بارگذاری KaTeX...</span>';
                setTimeout(function () { renderMath(latex); }, 200);
                return;
            }
            try {
                container.innerHTML = '';
                katex.render(latex, container, {
                    displayMode: true,
                    throwOnError: false,
                    errorColor: '#cc0000'
                });
            } catch (e) {
                container.innerHTML =
                    '<span class="error">خطا: ' + (e.message || e) + '</span>';
            }
        }
    </script>
</body>
</html>
"""