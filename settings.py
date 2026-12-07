"""Shared environment-variable loading for TripIQ applications."""

import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent

# Keep variables supplied by Render or the operating system unchanged.
load_dotenv(PROJECT_ROOT / ".env", override=False)


def get_env(name, default=None):
    """Read a setting after loading the project-root .env file."""
    return os.getenv(name, default)
