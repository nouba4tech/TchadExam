import markdown

EXTENSIONS = ["extra", "sane_lists", "pymdownx.arithmatex"]
EXTENSION_CONFIGS = {"pymdownx.arithmatex": {"generic": True}}


def render_correction(text):
    """Markdown -> HTML ; les formules $…$ restent intactes pour KaTeX."""
    return markdown.markdown(text, extensions=EXTENSIONS, extension_configs=EXTENSION_CONFIGS)
