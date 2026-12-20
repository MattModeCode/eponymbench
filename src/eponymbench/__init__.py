"""EponymBench: does a de-identifier know Mr. Graves from Graves disease?"""

from pathlib import Path

import yaml

ROOT = Path(__file__).parents[2]


def load_config():
    return yaml.safe_load((ROOT / "config.yaml").read_text())
