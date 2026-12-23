"""Writes ../index.html, one file with everything inside: python source/build.py."""
import base64, pathlib
here = pathlib.Path(__file__).parent
fonts, figures = here / "fonts", here / "figures"
page = (here / "template.html").read_text(encoding="utf-8")
for weight, name in (("400", "selawk"), ("600", "selawksb"), ("700", "selawkb")):
    data = base64.b64encode((fonts / f"{name}.woff2").read_bytes()).decode()
    page = page.replace("{{FONT" + weight + "}}", "data:font/woff2;base64," + data)
for key in ("numerical", "cae", "statistical"):
    page = page.replace("{{" + key.upper() + "}}", (figures / f"{key}.svg").read_text(encoding="utf-8"))
page = page.replace("{{PLATE}}", (figures / "plate.json").read_text(encoding="utf-8"))
page = page.replace("{{DESIGNS}}", (figures / "designs.json").read_text(encoding="utf-8"))
page = page.replace("{{REST}}", "3")
page = page.replace("{{ARROW}}", '<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
assert "{{" not in page
(here.parent / "index.html").write_text(page, encoding="utf-8", newline="\n")
