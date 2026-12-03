import json

import pytest

from scripts import sync_versions

from .utils import SCHEMA_REF_URL


class TestSyncVersions:
    def test_main(self, tmp_path, monkeypatch):
        package_path = tmp_path / "package.json"
        package_path.write_text(json.dumps({"name": "manifest-schema", "version": "0.7.0"}))
        schema_path = tmp_path / "manifest.schema.json"
        schema = {"$ref": SCHEMA_REF_URL.format(version="0.6.0", name="manifest.schema.1.0.0.json")}
        schema_path.write_text(json.dumps(schema))
        monkeypatch.setattr(sync_versions, "PACKAGE_JSON_PATH", package_path)
        monkeypatch.setattr(sync_versions, "MANIFEST_SCHEMA_PATH", schema_path)
        sync_versions.main()
        assert json.loads(schema_path.read_text()) == {
            "$ref": SCHEMA_REF_URL.format(version="0.7.0", name="manifest.schema.1.0.0.json")
        }

    def test_write_schema_refs(self, tmp_path):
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
        sync_versions.write_schema_refs(schema_path, "0.7.0")
        refs = [option["$ref"] for option in json.loads(schema_path.read_text())["oneOf"]]
        assert refs == [
            SCHEMA_REF_URL.format(version="0.7.0", name="manifest.schema.1.0.0.json"),
            SCHEMA_REF_URL.format(version="0.7.0", name="manifest.schema.2.0.0.json"),
        ]

    def test_write_schema_refs_without_refs(self, tmp_path):
        schema_path = tmp_path / "manifest.schema.json"
        schema_path.write_text(json.dumps({"type": "object"}))
        with pytest.raises(ValueError):
            sync_versions.write_schema_refs(schema_path, "0.7.0")
