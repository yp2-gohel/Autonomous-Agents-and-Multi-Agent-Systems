"""Run a configurable warehouse simulation from any working directory."""
import json
from pathlib import Path
import yaml
from warehouse import Warehouse


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    config = yaml.safe_load((root/'config/warehouse.yaml').read_text())
    print(json.dumps(Warehouse(**config).run(), indent=2))
