from pathlib import Path

import polib


for catalog in Path("locale").glob("*/LC_MESSAGES/django.po"):
    po = polib.pofile(str(catalog))
    po.save_as_mofile(str(catalog.with_suffix(".mo")))
    print(f"Compiled {catalog}")
