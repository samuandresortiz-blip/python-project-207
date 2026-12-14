from urllib.parse import urlparse

import validators


def normalize_and_validate(raw_url):
    if not raw_url or len(raw_url) > 255 or not validators.url(raw_url):
        return None
    parsed = urlparse(raw_url)
    return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"