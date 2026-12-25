"""Genera docs/index.html con los combates del código original."""

import base64
from pathlib import Path

import battles

HERE = Path(__file__).resolve().parent
FONTS = (("Dela", 400, "dela-400"), ("Rubik", 500, "rubik-500"),
         ("Rubik", 700, "rubik-700"))


def font(family: str, weight: int, name: str) -> str:
    """Incrusta una fuente en la página."""
    raw = (HERE / "fonts" / f"{name}.woff2").read_bytes()
    code = base64.b64encode(raw).decode()
    return (f"@font-face{{font-family:{family};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{code}) format('woff2')}}")


def main() -> None:
    """Monta la página con los combates, las fuentes y la escena."""
    battles.main()
    page = (HERE / "template.html").read_text(encoding="utf-8")
    parts = {
        "/*FONTS*/": "\n".join(font(*item) for item in FONTS),
        "/*WORLD*/": (HERE / "world.bundle.js").read_text(encoding="utf-8"),
        "/*BATTLES*/{}": (HERE / "battles.json").read_text(encoding="utf-8"),
    }
    for mark, text in parts.items():
        page = page.replace(mark, text)
    out = HERE.parent / "docs" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"docs/index.html: {len(page) // 1024} KB")


if __name__ == "__main__":
    main()
