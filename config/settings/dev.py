from .base import *  # noqa: F403

DEBUG = os.getenv("DJANGO_DEBUG", "True").lower() in {"1", "true", "yes"}  # noqa: F405
