---
name: weaviate-connect
description: Optional setup that adds MCP servers beyond the plugin's own, namely more Weaviate clusters (for example staging and prod) and the Weaviate Query Agent MCP. Use when the user wants to connect a second or further Weaviate database, or enable the Query Agent over MCP. Not for the first cluster, which the plugin's setup dialog connects as weaviate_database.
---

# Connect more Weaviate clusters over MCP (optional)

The plugin's setup dialog connects one cluster as `weaviate_database`. Antigravity's plugin dialog supports only one set of values per plugin, so this skill adds anything beyond that to the user's own MCP config:

- **More clusters:** one entry per cluster, each under its own key (`weaviate-staging`, `weaviate-prod`, ...).
- **The Query Agent:** one entry per Weaviate Cloud cluster.

For each extra cluster, ask the user for a short alias. Use it in the server key.

| Server key | Endpoint | What it gives the agent |
|---|---|---|
| `weaviate-<alias>` | `<cluster URL>/v1/mcp` | Collection configs, tenants, hybrid search, and object upserts when write access is enabled. Respects the API key's RBAC role. |
| `weaviate-<alias>-query-agent` | `https://api.agents.weaviate.io/mcp` | Natural-language ask and search across collections. Weaviate Cloud only. |

Ask which of the two the user wants before changing anything.

**Security rule:** never ask the user to paste an API key into the chat, and never print one. You write placeholders, and the user replaces them in the file.

## 1. Check prerequisites

- **Weaviate Cloud:** the built-in MCP server is always on. The user needs the cluster's REST endpoint, with `https://`, and an API key. If they have neither, run the `weaviate-quickstart` skill first.
- **Self-hosted:** the server must run Weaviate v1.37 or later with `MCP_SERVER_ENABLED=true`. Writes also need `MCP_SERVER_WRITE_ACCESS_ENABLED=true`. API-key authentication must be on, because an anonymous-only instance rejects requests that carry a key. See `weaviate-quickstart` step 2b for a Docker config. The Query Agent is not available for self-hosted clusters.
- **Read-only access:** suggest a read-only API key if the user wants the agent to be unable to write.

## 2. Choose where to configure the servers

- **Global (recommended):** `~/.gemini/config/mcp_config.json` applies to every workspace and stays out of git.
- **Workspace:** `<workspace>/.agents/mcp_config.json` applies to one project only. If you use it, make sure `.agents/mcp_config.json` is in `.gitignore` before the key goes in. A key committed to git is leaked.

## 3. Add the servers

Read the chosen file if it exists. **Merge** the entries below into its `mcpServers` object. Never remove or overwrite servers that are already there. If the file does not exist, create it with just these entries. Include only the servers the user chose.

```json
{
  "mcpServers": {
    "weaviate-staging": {
      "serverUrl": "https://YOUR-CLUSTER-ENDPOINT/v1/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_WEAVIATE_API_KEY",
        "X-Weaviate-Client-Integration": "antigravity/0.1.0"
      }
    },
    "weaviate-staging-query-agent": {
      "serverUrl": "https://api.agents.weaviate.io/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_WEAVIATE_API_KEY",
        "X-Weaviate-Cluster-Url": "https://YOUR-CLUSTER-ENDPOINT",
        "X-Weaviate-Client-Integration": "antigravity/0.1.0"
      }
    }
  }
}
```

Notes:
- Keep the `X-Weaviate-Client-Integration` header. It only identifies the plugin in Weaviate's usage telemetry and carries no user data.
- For a local instance, the database URL is `http://localhost:8080/v1/mcp`.
- If the user's collections use an external model provider for vectorizing or generating, the Query Agent needs that provider's key too. Add it as an extra header, for example `"X-OpenAI-Api-Key": "YOUR_OPENAI_API_KEY"`.

Then tell the user to open the file, replace each `YOUR_...` placeholder with their real values, and save it. Do not do this step for them.

## 4. Reload and verify

1. Ask the user to reload MCP servers. They can do this from the MCP servers view in **Customizations**, or by restarting the Antigravity session.
2. For each new server, call the tool that gets collection configs. An empty list is fine for a new cluster. For each Query Agent entry, ask a simple question about one of the collections.
3. If a call fails:
   - **401 or 403:** the API key is wrong, or its role lacks permission.
   - **404 on `/v1/mcp`:** the server runs a version older than v1.37, or `MCP_SERVER_ENABLED` is not set.
   - **Connection error:** check the URL scheme, and make sure there is no trailing slash before `/v1/mcp`.
   - **"remove the header for anonymous access":** the instance has API-key authentication disabled.

## Turning it off

To disable a server without deleting it, set `"disabled": true` on its entry. To remove it, delete the entry from the file. The rest of the plugin keeps working either way.
