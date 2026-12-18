# manifest-schema

## 0.9.1

### Patch Changes

- c00d159: Suggest the minor version from the app manifest reference for `_metadata.minor_version`
- 040b75b: Suggest the function runtimes from the app manifest reference for `settings.function_runtime`

## 0.9.0

### Minor Changes

- 4b1096b: Add `settings.managed_app_settings` to the manifest schema, with `external_app_management_url` and `is_install_from_slack_disabled` for apps a manager app manages

### Patch Changes

- 84b9915: Suggest the Events API event types from the events reference for `settings.event_subscriptions.bot_events` and `user_events`
- c0d9159: Suggest the bot and user scopes from the scopes reference for `oauth_config.scopes.bot`, `bot_optional`, `user` and `user_optional`

## 0.8.1

### Patch Changes

- c13fd4c: Accept an array of blocks as an event choice value in the v1 manifest schema, matching what Slack accepts

## 0.8.0

### Minor Changes

- 3743c8e: Add agent_tasks_enabled, assistant_view actions and code_channels suppress_mention_ephemeral to the manifest schema, with the assistant_view limits from the app manifest reference
- 8d4e5eb, 7fec90d: Add compliance to the manifest schema, with the values the app manifest reference lists
- 5c254cd: Add datastores time_to_live_attribute to the manifest schema
- a5bafee: Add events, the message metadata events an app declares, to the manifest schema, with the fields and limits from the app manifest reference
- 4f0fd18: Add scope_groups and use_app_aware_redirect_callback to external auth providers in the manifest schema, and accept a null identity_config, as the app manifest reference describes
- bb917cd: Add external_auth_providers identity_config body and http_method_type to the manifest schema
- 35b776a: Add description and icon_emoji to mcp_servers, allow 30 servers keyed by 1 to 25 characters, and accept any MCP server URL up to 500 characters as the app manifest reference documents
- 95a05a1: Add oauth_config.is_enterprise_managed_auth_supported to the manifest schema, and use the app manifest reference wording for the oauth_config and token rotation descriptions
- 5cae92c, 936372f: Add the rich_previews and search features to the manifest schema, with entity_types required whenever rich_previews is set
- 976b4b4: Accept case as a v2 workflow step type and drop conditional, as the app manifest reference lists. Slack already rejects conditional, so a manifest that sets it should use case instead

### Patch Changes

- 638e32a: Use the app manifest reference wording for the app_home, agent_view, assistant_view and code_channels descriptions editors show
- 5589801: Use the app manifest reference wording for the event_subscriptions descriptions editors show
- 8a3db77: Allow up to 250 functions and 100 workflows, matching the limits in the app manifest reference
- 9ac5d43: Limit mcp_servers keys to letters, digits, spaces, underscores and hyphens, and require a non-empty auth_provider_key, matching the keys and values the API accepts
- 18bd115: Allow up to 100 outgoing_domains of up to 100 characters, in any letter case, matching the app manifest reference
- a0a994f: Update the external_auth_providers, mcp_servers, allowed_ip_address_ranges, bot_events, user_events and incoming_webhooks descriptions to match the app manifest reference
- b5cf675: Suggest the documented Work Object entity types for rich_previews entity_types, and flag values that aren't slack#/entities/ types
- 1b007f2: Use the app manifest reference wording for the settings descriptions editors show
- 68f4c1a: Accept custom types and every Slack type for types and v2 function and workflow parameters, suggesting the documented Slack types instead of a fixed list, and describe the types fields as the app manifest reference does

## 0.7.0

### Minor Changes

- 0578f03: Add the user_connections feature to the manifest schema
