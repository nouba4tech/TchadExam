"""Paquet chiffré des corrigés.

Le dépôt GitHub est public : les corrigés (payants) n'y sont jamais en clair.
On les regroupe dans data/corrections.enc, chiffré avec une clé Fernet
(AES + HMAC) qui ne vit que sur la machine de l'auteur (.corrections.key)
et dans la variable d'environnement CORRECTIONS_KEY de Vercel.
"""

import json
import os
import zlib
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

BUNDLE_PATH = Path(settings.BASE_DIR) / "data" / "corrections.enc"
LOCAL_KEY_PATH = Path(settings.BASE_DIR) / ".corrections.key"


class BundleError(Exception):
    pass


def get_key(create=False):
    """Clé depuis CORRECTIONS_KEY, sinon depuis le fichier local (créé si demandé)."""
    key = os.getenv("CORRECTIONS_KEY", "").strip()
    if key:
        return key.encode()
    if LOCAL_KEY_PATH.exists():
        return LOCAL_KEY_PATH.read_text(encoding="ascii").strip().encode()
    if create:
        key = Fernet.generate_key()
        LOCAL_KEY_PATH.write_text(key.decode() + "\n", encoding="ascii")
        return key
    return None


def read_directory(root):
    """{chemin relatif posix: texte} pour chaque corrigé (dossiers « _ » ignorés)."""
    root = Path(root)
    items = {}
    for path in sorted(root.rglob("*.md")):
        relative = path.relative_to(root)
        if relative.parts[0].startswith("_"):
            continue
        items[relative.as_posix()] = path.read_text(encoding="utf-8").strip()
    return items


def pack(items, key):
    payload = zlib.compress(json.dumps(items, ensure_ascii=False, sort_keys=True).encode("utf-8"), 9)
    return Fernet(key).encrypt(payload)


def unpack(data, key):
    try:
        payload = Fernet(key).decrypt(data)
    except (InvalidToken, ValueError) as exc:
        raise BundleError("Clé CORRECTIONS_KEY invalide pour data/corrections.enc.") from exc
    return json.loads(zlib.decompress(payload).decode("utf-8"))
