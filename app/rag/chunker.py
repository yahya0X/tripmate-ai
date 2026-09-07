def split_into_chunks(text: str) -> list[str]:
    """
    Splits the travel document into meaningful sections.

    Each attraction name is combined with its description.
    """

    sections = text.split("\n\n")

    chunks = []

    current_chunk = ""

    for section in sections:
        section = section.strip()

        if not section:
            continue

        # A short section is treated as an attraction title.
        if len(section.split()) <= 3:
            current_chunk = section
        else:
            if current_chunk:
                chunk = f"{current_chunk}\n\n{section}"
                chunks.append(chunk)
                current_chunk = ""
            else:
                chunks.append(section)

    return chunks