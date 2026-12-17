import pytest
from jsonschema import ValidationError, validate

from .utils import get_json, get_registry, get_schema


class TestManifestV2Schema:
    def test_success(self):
        schema = get_schema()
        manifest = get_json("tests/manifests/v2/manifest.valid.json")

        try:
            validate(manifest, schema, registry=get_registry())
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    def test_no_metadata(self):
        schema = get_schema()
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        del manifest["_metadata"]

        with pytest.raises(ValidationError):
            validate(manifest, schema, registry=get_registry())

    def test_invalid(self):
        schema = get_schema()
        manifest = get_json("tests/manifests/v2/manifest.invalid.json")

        with pytest.raises(ValidationError):
            validate(manifest, schema, registry=get_registry())

    def test_disabled_user_connections(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"]["user_connections"]["is_enabled"] = False

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize(
        "user_connections",
        [
            {"auth_hosts": ["example.com"]},
            {"is_enabled": True},
            {"is_enabled": True, "auth_hosts": []},
            {"is_enabled": True, "auth_hosts": ["https://example.com"]},
            {"is_enabled": True, "auth_hosts": ["example.com"], "auth_url": "https://example.com"},
            {"is_enabled": True, "auth_hosts": ["example.com"] * 26},
            {"is_enabled": True, "auth_hosts": ["a" * 252 + ".com"]},
        ],
    )
    def test_invalid_user_connections(self, user_connections):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"]["user_connections"] = user_connections

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "user_connections" in e.value.absolute_path

    @pytest.mark.parametrize(
        "code_channels",
        [
            {"enabled": "yes"},
            {"enabled": True, "slash_command_url": "ftp://example.com"},
            {"enabled": True, "slash_command_url": "https://example.com/" + "a" * 3000},
            {"enabled": True, "channel_prefix": "code"},
            {"enabled": True, "suppress_mention_ephemeral": "false"},
        ],
    )
    def test_invalid_code_channels(self, code_channels):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"]["code_channels"] = code_channels

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "code_channels" in e.value.absolute_path

    @pytest.mark.parametrize(
        "agent_view,validator",
        [
            ({"agent_description": "a" * 301}, "maxLength"),
            ({"agent_description": "test", "actions": [{"name": "open_settings"}]}, "required"),
            (
                {
                    "agent_description": "test",
                    "suggested_prompts": [{"title": "Summarize", "message": "Summarize"}] * 5,
                },
                "maxItems",
            ),
            ({"agent_description": "test", "unexpected_field": True}, "additionalProperties"),
        ],
    )
    def test_invalid_agent_view(self, agent_view, validator):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"]["agent_view"] = agent_view

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "agent_view" in e.value.absolute_path
        assert e.value.validator == validator

    @pytest.mark.parametrize(
        "assistant_view,validator",
        [
            ({"assistant_description": "a" * 301}, "maxLength"),
            ({"assistant_description": "test", "actions": [{"name": "Summarize"}]}, "required"),
            (
                {
                    "assistant_description": "test",
                    "suggested_prompts": [{"title": "Summarize", "message": "Summarize"}] * 5,
                },
                "maxItems",
            ),
        ],
    )
    def test_invalid_assistant_view(self, assistant_view, validator):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"]["assistant_view"] = assistant_view

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "assistant_view" in e.value.absolute_path
        assert e.value.validator == validator

    def test_assistant_view_limits(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"]["assistant_view"] = {
            "assistant_description": "a" * 300,
            "suggested_prompts": [{"title": "Summarize", "message": "Summarize"}] * 4,
        }

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    def test_invalid_app_home_agent_tasks_enabled(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"]["app_home"]["agent_tasks_enabled"] = "false"

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "agent_tasks_enabled" in e.value.absolute_path

    @pytest.mark.parametrize(
        "mcp_servers,validator",
        [
            (
                {"a" * 26: {"url": "https://example.com/mcp", "auth_type": "no_auth"}},
                "additionalProperties",
            ),
            (
                {
                    f"server_{i}": {"url": "https://example.com/mcp", "auth_type": "no_auth"}
                    for i in range(31)
                },
                "maxProperties",
            ),
            (
                {
                    "dashboards": {
                        "url": "https://example.com/mcp",
                        "auth_type": "no_auth",
                        "description": "a" * 81,
                    }
                },
                "maxLength",
            ),
            (
                {
                    "dashboards": {
                        "url": "https://example.com/mcp",
                        "auth_type": "no_auth",
                        "icon_emoji": "a" * 101,
                    }
                },
                "maxLength",
            ),
            ({"dashboards": {"url": "", "auth_type": "no_auth"}}, "minLength"),
            (
                {"foo.bar": {"url": "https://example.com/mcp", "auth_type": "no_auth"}},
                "additionalProperties",
            ),
            (
                {
                    "dashboards": {
                        "url": "https://example.com/mcp",
                        "auth_type": "manual_auth",
                        "auth_provider_key": "",
                    }
                },
                "minLength",
            ),
        ],
    )
    def test_invalid_mcp_servers(self, mcp_servers, validator):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["mcp_servers"] = mcp_servers

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "mcp_servers" in e.value.absolute_path
        assert e.value.validator == validator

    def test_mcp_servers_limits(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["mcp_servers"] = {
            f"{i:02d}" + "a" * 23: {"url": "https://example.com/mcp", "auth_type": "no_auth"}
            for i in range(30)
        }

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    def test_mcp_servers_headers_deprecated(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        server_schema = schema["definitions"]["app-manifests.v1.mcp_servers"]["patternProperties"][
            r"^[a-zA-Z0-9\s_-]{1,25}$"
        ]
        manifest["mcp_servers"] = {
            "dashboards": {
                "url": "https://example.com/mcp",
                "auth_type": "no_auth",
                "headers": {"X-Team": "example"},
            }
        }

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

        assert server_schema["properties"]["headers"]["deprecated"] is True

    @pytest.mark.parametrize(
        "feature,value,validator",
        [
            (
                "rich_previews",
                {
                    "entity_types": ["slack#/entities/task"],
                    "domain_allowlist": [f"{i}.example.com" for i in range(21)],
                },
                "maxItems",
            ),
            (
                "rich_previews",
                {"entity_types": ["slack#/entities/task"], "domain_allowlist": ["a" * 256]},
                "maxLength",
            ),
            (
                "rich_previews",
                {"entity_types": ["slack#/entities/task"], "slug": {"hide_display_id": "yes"}},
                "type",
            ),
            ("rich_previews", {"entity_types": ["task"]}, "pattern"),
            ("rich_previews", {"is_active": True}, "required"),
            ("rich_previews", {"entity_types": []}, "minItems"),
            ("search", {"search_filters_function_callback_id": "search_filters"}, "required"),
            (
                "search",
                {"search_function_callback_id": "search", "enable_ai_answers": True},
                "additionalProperties",
            ),
            (
                "search",
                {
                    "search_function_callback_id": "search",
                    "slackbot_metadata": {"examples": ["a"] * 6},
                },
                "maxItems",
            ),
        ],
    )
    def test_invalid_rich_previews_and_search(self, feature, value, validator):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["features"][feature] = value

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert feature in e.value.absolute_path
        assert e.value.validator == validator

    @pytest.mark.parametrize(
        "field,scope",
        [
            ("bot", "bot_scope"),
            ("bot_optional", "bot_scope"),
            ("user", "user_scope"),
            ("user_optional", "user_scope"),
        ],
    )
    def test_oauth_config_suggested_scopes(self, field, scope):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        scopes = schema["definitions"][f"app-manifests.v1.oauth_config.scopes.{scope}"]
        manifest["oauth_config"]["scopes"] = {field: scopes["examples"]}

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize("field", ["bot", "bot_optional", "user", "user_optional"])
    def test_oauth_config_unlisted_scope(self, field):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["oauth_config"]["scopes"] = {field: ["newer:read"]}

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize("field", ["bot", "bot_optional", "user", "user_optional"])
    def test_invalid_oauth_config_scope(self, field):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["oauth_config"]["scopes"] = {field: ["a" * 51]}

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert field in e.value.absolute_path
        assert e.value.validator == "maxLength"

    def test_invalid_oauth_config_enterprise_managed_auth(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["oauth_config"]["is_enterprise_managed_auth_supported"] = "false"

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "is_enterprise_managed_auth_supported" in e.value.absolute_path

    @pytest.mark.parametrize("field", ["bot_events", "user_events"])
    def test_event_subscriptions_suggested_events(self, field):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        event = schema["definitions"]["app-manifests.v1.settings.event_subscriptions.event"]
        manifest["settings"]["event_subscriptions"] = {field: event["examples"]}

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize("field", ["bot_events", "user_events"])
    def test_event_subscriptions_unlisted_event(self, field):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["settings"]["event_subscriptions"] = {field: ["a_newer_event"]}

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize("field", ["bot_events", "user_events"])
    def test_invalid_event_subscriptions_event(self, field):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["settings"]["event_subscriptions"] = {field: ["a" * 51]}

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert field in e.value.absolute_path
        assert e.value.validator == "maxLength"

    @pytest.mark.parametrize("key,count", [("functions", 251), ("workflows", 101)])
    def test_invalid_function_and_workflow_limits(self, key, count):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        definition = next(iter(manifest[key].values()))
        manifest[key] = {f"{key}_{i}": definition for i in range(count)}

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert key in e.value.absolute_path
        assert e.value.validator == "maxProperties"

    def test_function_and_workflow_limits(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        function = manifest["functions"]["review_approval"]
        workflow = manifest["workflows"]["time_off_request"]
        manifest["functions"] = {f"function_{i}": function for i in range(250)}
        manifest["workflows"] = {f"workflow_{i}": workflow for i in range(100)}

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize("type_name", ["#/types/time_off", "slack#/types/canvas_id"])
    def test_types_and_parameter_types(self, type_name):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["types"] = {"time_off": {"type": type_name}}
        parameters = manifest["functions"]["review_approval"]["input_parameters"]["properties"]
        parameters["employee"]["type"] = type_name

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    def test_invalid_types_type(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["types"] = {"time_off": {"type": "strng"}}

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "type" in e.value.absolute_path
        assert e.value.validator == "pattern"

    def test_events_custom_type(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["events"]["incident_opened"] = {"type": "#/types/incident"}

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize(
        "events,validator",
        [
            ({"incident_opened": {"type": "slack#/types/user_id"}}, "pattern"),
            ({"incident_opened": {"type": "object", "examples": [{}] * 11}}, "maxItems"),
            ({"incident_opened": {"type": "object", "choices": [{"value": "high"}]}}, "required"),
            ({f"event_{i}": {"type": "object"} for i in range(51)}, "maxProperties"),
            ({"incident_opened": {"title": "Incident opened"}}, "required"),
            ({"incident_opened": {"type": "object", "render_condition": {}}}, "required"),
        ],
    )
    def test_invalid_events(self, events, validator):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["events"] = events

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "events" in e.value.absolute_path
        assert e.value.validator == validator

    def test_invalid_datastores_time_to_live_attribute(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["datastores"]["drafts"]["time_to_live_attribute"] = ""

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "time_to_live_attribute" in e.value.absolute_path
        assert e.value.validator == "minLength"

    @pytest.mark.parametrize(
        "outgoing_domains,validator",
        [
            ([f"{i}.example.com" for i in range(101)], "maxItems"),
            (["a" * 89 + ".example.com"], "maxLength"),
            (["example.com", "example.com"], "uniqueItems"),
            (["-example.com"], "pattern"),
        ],
    )
    def test_invalid_outgoing_domains(self, outgoing_domains, validator):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["outgoing_domains"] = outgoing_domains

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "outgoing_domains" in e.value.absolute_path
        assert e.value.validator == validator

    def test_outgoing_domains_limits(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["outgoing_domains"] = [f"{i:03d}" + "A" * 85 + ".example.com" for i in range(100)]

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    def test_invalid_external_auth_providers_http_method_type(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        identity_config = manifest["external_auth_providers"]["oauth2"]["github"]["options"][
            "identity_config"
        ]
        identity_config["http_method_type"] = "PUT"

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "http_method_type" in e.value.absolute_path
        assert e.value.validator == "enum"

    def test_external_auth_providers_identity_config_null(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["external_auth_providers"]["oauth2"]["github"]["options"]["identity_config"] = None
        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    def test_invalid_external_auth_providers_scope_groups_scope(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        scope_groups = manifest["external_auth_providers"]["oauth2"]["github"]["options"][
            "scope_groups"
        ]
        scope_groups["repositories"] = {}

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "scope_groups" in e.value.absolute_path
        assert e.value.validator == "required"

    @pytest.mark.parametrize("step_type", ["function", "switch", "case"])
    def test_workflow_step_type(self, step_type):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        workflow = next(iter(manifest["workflows"].values()))
        workflow["steps"][0]["type"] = step_type
        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    def test_invalid_workflow_step_type(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        workflow = next(iter(manifest["workflows"].values()))
        workflow["steps"][0]["type"] = "conditional"

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "type" in e.value.absolute_path
        assert e.value.validator == "enum"

    def test_invalid_compliance(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["compliance"]["hipaa"] = "yes"

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "compliance" in e.value.absolute_path
        assert e.value.validator == "additionalProperties"

    @pytest.mark.parametrize(
        "field,value",
        [
            *[
                ("fedramp_authorization", value)
                for value in ["None", "Customer Responsibility", "Low", "Moderate", "High"]
            ],
            *[
                ("dod_srg_ilx", value)
                for value in ["None", "Customer Responsibility", "IL2", "IL4", "IL5", "IL6"]
            ],
            *[("itar_compliant", value) for value in ["Yes", "No", "Customer Responsibility"]],
        ],
    )
    def test_compliance_values(self, field, value):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["compliance"][field] = value
        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

    @pytest.mark.parametrize(
        "field,value",
        [
            ("fedramp_authorization", "Bogus"),
            ("dod_srg_ilx", "IL3"),
            ("itar_compliant", "Maybe"),
        ],
    )
    def test_invalid_compliance_values(self, field, value):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["compliance"][field] = value

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert field in e.value.absolute_path
        assert e.value.validator == "enum"

    def test_invalid_managed_app_settings_external_app_management_url(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["settings"]["managed_app_settings"]["external_app_management_url"] = (
            "http://example.com/apps/A0123456789"
        )

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "external_app_management_url" in e.value.absolute_path
        assert e.value.validator == "pattern"

    def test_invalid_managed_app_settings_unknown_property(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["settings"]["managed_app_settings"]["is_install_from_slack_disable"] = True

        with pytest.raises(ValidationError) as e:
            validate(manifest, schema)

        assert "managed_app_settings" in e.value.absolute_path
        assert e.value.validator == "additionalProperties"

    @pytest.mark.parametrize("runtime", ["remote", "slack"])
    def test_settings_function_runtime_suggested_runtimes(self, runtime):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        settings_schema = schema["definitions"]["app-manifests.v1.settings.schema"]
        manifest["settings"]["function_runtime"] = runtime

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"

        assert runtime in settings_schema["properties"]["function_runtime"]["examples"]

    def test_settings_function_runtime_unlisted_runtime(self):
        schema = get_json("schemas/manifest.schema.2.0.0.json")
        manifest = get_json("tests/manifests/v2/manifest.valid.json")
        manifest["settings"]["function_runtime"] = "a_newer_runtime"

        try:
            validate(manifest, schema)
        except ValidationError as e:
            assert False, f"validation failed: {e}"
