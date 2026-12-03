import json
import logging
import re
from pathlib import Path

logger = logging.getLogger(Path(__file__).stem)

REPO_ROOT = Path(__file__).resolve().parent.parent

# package.json (committed at the repo root) is the version source of truth; changesets
# bumps it, then this script points the schema $ref URLs at the matching release tag.
PACKAGE_JSON_PATH = REPO_ROOT / "package.json"
MANIFEST_SCHEMA_PATH = REPO_ROOT / "manifest.schema.json"

SCHEMA_REF_TAG = re.compile(r"manifest-schema/v\d+\.\d+\.\d+/")


def read_version(package_path: Path) -> str:
    """Return the ``version`` field from ``package.json``."""
    version: str = json.loads(package_path.read_text())["version"]
    return version


def write_schema_refs(schema_path: Path, version: str) -> None:
    """Point every versioned ``$ref`` URL of a schema at the release tag for ``version``."""
    tag = f"v{version}"
    schema, count = SCHEMA_REF_TAG.subn(f"manifest-schema/{tag}/", schema_path.read_text())
    if count == 0:
        raise ValueError(f"No versioned $ref URLs found in {schema_path}")
    schema_path.write_text(schema)
    logger.info(f"Set {count} $ref URLs in {schema_path} to {tag}")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    version = read_version(PACKAGE_JSON_PATH)
    write_schema_refs(MANIFEST_SCHEMA_PATH, version)


if __name__ == "__main__":
    main()
