import json

import pytest

from scripts.sync_versions import write_schema_refs

from .utils import SCHEMA_REF_URL


class TestSyncVersions:
    def test_write_schema_refs(self, tmp_path):
        # GIVEN
        schema_path = tmp_path / "manifest.schema.json"
        schema = {
            "oneOf": [
                {"$ref": SCHEMA_REF_URL.format(version="0.6.0", name="manifest.schema.1.0.0.json")},
                {
                    "$ref": SCHEMA_REF_URL.format(
                        version="0.7.0-next.0", name="manifest.schema.2.0.0.json"
                    )
                },
            ]
        }
        schema_path.write_text(json.dumps(schema))
        # WHEN
        write_schema_refs(schema_path, "0.7.0")
        # THEN
        refs = [option["$ref"] for option in json.loads(schema_path.read_text())["oneOf"]]
        assert refs == [
            SCHEMA_REF_URL.format(version="0.7.0", name="manifest.schema.1.0.0.json"),
            SCHEMA_REF_URL.format(version="0.7.0", name="manifest.schema.2.0.0.json"),
        ]

    def test_write_schema_refs_without_refs(self, tmp_path):
        # GIVEN
        schema_path = tmp_path / "manifest.schema.json"
        schema_path.write_text(json.dumps({"type": "object"}))
        # WHEN
        with pytest.raises(ValueError):
            write_schema_refs(schema_path, "0.7.0")
        # THEN a value error is raised
