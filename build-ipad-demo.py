"""Build a single self-contained HTML file for offline iPad demo (file:// safe)."""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).parent / "ipad-demo"
IMAGES = ROOT / "images"

SYSTEM_FONTS_CSS = """
/* System fonts for reliable offline display on iOS */
body, .about-features strong, .contact-item strong {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
}
h1, h2, h3, h4, .logo, .badge-text, .footer-brand, .special-price {
  font-family: Georgia, 'Times New Roman', serif;
}
"""

def image_data_url(path: Path, for_css: bool = True) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    mime = "image/jpeg" if path.suffix.lower() in {".jpg", ".jpeg"} else "image/png"
    raw = f"data:{mime};base64,{data}"
    return f"url('{raw}')" if for_css else raw


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    js = (ROOT / "script.js").read_text(encoding="utf-8")

    for img in sorted(IMAGES.glob("*")):
        if not img.is_file():
            continue
        token = f"images/{img.name}"
        css = css.replace(f"url('{token}')", image_data_url(img, for_css=True))
        html = html.replace(f'src="{token}"', f'src="{image_data_url(img, for_css=False)}"')

    css = SYSTEM_FONTS_CSS + css

    html = re.sub(r'\s*<link rel="stylesheet" href="fonts/fonts\.css">\s*', "\n", html)
    html = re.sub(r'\s*<link rel="stylesheet" href="styles\.css">\s*', "\n", html)
    html = html.replace(
        '  <script src="script.js"></script>',
        f"  <style>\n{css}\n  </style>\n  <script>\n{js}\n  </script>",
    )

    out = ROOT / "sun-house-offline.html"
    out.write_text(html, encoding="utf-8")
    print(f"Created {out} ({out.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
