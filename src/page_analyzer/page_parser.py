from bs4 import BeautifulSoup

MAX_FIELD_LENGTH = 200


def truncate(value):
    if not value:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if len(cleaned) > MAX_FIELD_LENGTH:
        return f"{cleaned[:MAX_FIELD_LENGTH]}..."
    return cleaned


def parse_html(html):
    soup = BeautifulSoup(html, "html.parser")

    h1_tag = soup.find("h1")
    h1 = truncate(h1_tag.get_text()) if h1_tag else None

    title_tag = soup.find("title")
    title = truncate(title_tag.get_text()) if title_tag else None

    meta_desc = soup.find("meta", attrs={"name": "description"})
    description = (
        truncate(meta_desc.get("content"))
        if meta_desc and meta_desc.get("content")
        else None
    )

    return {
        "h1": h1,
        "title": title,
        "description": description,
    }
