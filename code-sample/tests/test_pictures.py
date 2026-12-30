from pathlib import Path

from printable.__main__ import pictures

DOCS = Path(__file__).parent.parent / "docs"


def test_the_pictures_of_the_readme_are_up_to_date() -> None:
    for name, picture in pictures().items():
        assert (DOCS / name).read_text(encoding="utf-8") == picture, (
            "Run: python -m printable --pictures docs"
        )
