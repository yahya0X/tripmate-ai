from pathlib import Path


def load_documents() -> str:
    """
    Loads the Rome travel knowledge document.
    """

    file_path = Path("data/documents/rome_attractions.txt")

    text = file_path.read_text(encoding="utf-8")

    return text