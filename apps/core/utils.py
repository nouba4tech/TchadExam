import re
import unicodedata


def slugify_text(value):
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[-\s]+", "-", re.sub(r"[^a-zA-Z0-9\s-]", "", normalized)).strip("-").lower()
