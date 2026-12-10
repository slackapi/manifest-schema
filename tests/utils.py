import json
from pathlib import Path
from typing import Dict

from referencing import Registry
from referencing.jsonschema import DRAFT7

MANIFEST_SCHEMA_PATH = "manifest.schema.json"
PACKAGE_JSON_PATH = "package.json"
SCHEMAS_DIR = "schemas"
SCHEMA_REF_URL = (
    "https://raw.githubusercontent.com/slackapi/manifest-schema/v{version}/schemas/{name}"
)


def get_json(path: str) -> Dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_schema() -> Dict:
    return get_json(MANIFEST_SCHEMA_PATH)


def get_registry() -> Registry:
    version = get_json(PACKAGE_JSON_PATH)["version"]
    return Registry().with_resources(
        (
            SCHEMA_REF_URL.format(version=version, name=path.name),
            DRAFT7.create_resource(get_json(path)),
        )
        for path in Path(SCHEMAS_DIR).glob("*.json")
    )
