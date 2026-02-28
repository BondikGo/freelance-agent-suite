"""Configuration loader for agent."""

import os
from typing import Dict
from dotenv import load_dotenv
import yaml

load_dotenv()  # loads .env into environment


def load_config(path: str) -> Dict:
    with open(path) as f:
        return yaml.safe_load(f)


def get_env(key: str, default=None):
    return os.getenv(key, default)
