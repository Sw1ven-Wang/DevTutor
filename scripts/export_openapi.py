import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import argparse
import json
import tempfile

from careerforge.api import create_app
from careerforge.application import Application
from careerforge.config import Settings

parser = argparse.ArgumentParser(description="Export the local API schema.")
parser.add_argument("--output", type=Path, default=Path("validation/local/openapi.json"))
args = parser.parse_args()

# Export schema without initializing production credentials, making requests or bootstrapping an account.
with tempfile.TemporaryDirectory() as d:
    service = Application(
        Settings(mode="development", database_url="sqlite+pysqlite:///" + d + "/schema.db")
    )
    schema = create_app(service).openapi()
    dest = args.output
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")
    service.db.engine.dispose()
    print(dest)
