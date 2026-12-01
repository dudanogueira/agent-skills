---
name: weaviate-quickstart
description: Interactive onboarding for the Weaviate plugin in Antigravity. Use when the user is new to Weaviate or the plugin, has just installed it, asks how to get started or connect a cluster, or the Weaviate MCP servers or scripts fail because credentials are missing.
---

# Weaviate quickstart (Antigravity)

Walk the user through setup one step at a time. Assume they have never used Weaviate. Keep each message short and wait for the user before moving on.

**Security rule:** never ask the user to paste an API key into the chat, and never echo one. Keys go into environment variables or config files that the user edits themselves.

## 1. Orientation

Explain briefly what the plugin provides:
- **MCP servers:**
  - `weaviate_docs` answers questions from the Weaviate documentation.
  - `weaviate_database` connects to the user's cluster: collection configs, tenants, hybrid search, upserts.
- **More clusters and the Query Agent (optional):** the `weaviate-connect` skill adds them over MCP.
- **Skills:**
  - `weaviate` provides database scripts for importing, exploring and searching.
  - `weaviate-cookbooks` has blueprints for chatbots, RAG and agents.
  - `weaviate-best-practices` covers schema, ingestion and search guidance.
- **Subagent:** `weaviate-architect` designs schemas and retrieval strategies.

Ask where they are:
- **Brand new.** No account or cluster yet → step 2.
- **Has a cluster.** → step 3.
- **Wants to run locally** with Docker and no account → step 2b.

## 2. Create a free Weaviate Cloud sandbox

1. Open the [Weaviate Cloud console](https://console.weaviate.cloud/signin?utm_source=antigravity&utm_campaign=agent_skills) and sign in with Google or GitHub.
2. Click **Create cluster** → **Sandbox**, then pick a name and region. The cluster takes a minute or two.
3. On the cluster page, copy the **REST Endpoint**. Make sure it starts with `https://`. Under **API Keys**, create a key with the `admin` role and copy it.

If the user has the `wcloud` CLI installed (`wcloud --version`), you can run `wcloud guide` instead and follow its instructions.

## 2b. Run Weaviate locally (optional)

This skill ships a ready-made Docker Compose file at `assets/docker-compose.yml`, relative to this `SKILL.md`. It includes:
- Weaviate with the MCP server enabled.
- API-key auth. The plugin's MCP connection always sends a key, and a Weaviate with no auth rejects requests that carry one.
- `text2vec-model2vec`, a small local embedding model that needs no external API key.

1. Copy the file into the user's project, or into a folder of their choice.
2. Ask the user to create a `.env` file next to it with `WEAVIATE_API_KEY=<a key they choose>`, and to make sure `.env` is git-ignored. They pick the key themselves and never share it in chat.
3. Run `docker compose up -d`, then wait until `curl -sf http://localhost:8080/v1/.well-known/ready` succeeds.
4. Use `http://localhost:8080` as the URL, and the same key as the API key, in step 3 and step 4.

Local differences:
- **Vectorizer:** create collections with `--vectorizer text2vec_model2vec`. The default `text2vec_weaviate` is Weaviate Cloud only.
- **Query Agent:** Weaviate Cloud only. Use hybrid or semantic search instead.
- **No MCP:** the skill scripts work against any Weaviate through the Python client, including an anonymous instance with no API key. In that case, set only `WEAVIATE_URL`. Use `WEAVIATE_GRPC_PORT` if gRPC isn't on 50051.

## 3. Connect the cluster in the plugin settings

Tell the user to open the plugin manager:
- **Antigravity app:** go to **Customizations → Installed → Weaviate**.
- **CLI:** run `/plugin`, open the **Installed** tab, select **weaviate** and press Space.

Then they turn the plugin on and fill in the setup dialog:
- `WEAVIATE_URL`: the REST endpoint, including `https://` and without a trailing slash.
- `WEAVIATE_API_KEY`: the API key.

Verify the connection by calling the `weaviate_database` tool that gets collection configs. An empty result is fine for a new cluster. If the call fails:
- Check the URL scheme and the key.
- For a self-hosted server, check that it runs v1.37+ with `MCP_SERVER_ENABLED=true`.

## 4. Set environment variables for the skill scripts

The `weaviate` skill's Python scripts read `WEAVIATE_URL` and `WEAVIATE_API_KEY` from the shell environment. Check without leaking the values:

```bash
[ -z "$WEAVIATE_URL" ] && echo "WEAVIATE_URL is NOT set" || echo "WEAVIATE_URL is set"
[ -z "$WEAVIATE_API_KEY" ] && echo "WEAVIATE_API_KEY is NOT set" || echo "WEAVIATE_API_KEY is set"
```

If either variable is missing, tell the user to add both to a `.env` file in the project, and make sure `.env` is in `.gitignore`. Alternatively, they can export both in their shell profile and restart Antigravity. Also check that `python3 --version` is 3.11 or later and that `uv --version` works. If `uv` is missing, offer `brew install uv` or `pip install uv`.

Optional: if the user has more clusters, or wants the Query Agent over MCP, run the `weaviate-connect` skill.

## 5. Load data

Ask whether they want sample data, their own file (CSV/JSON/JSONL/PDF), or an empty collection. Then follow the matching reference in the `weaviate` skill:
- **Sample data:** `references/example_data.md`. On a free sandbox, warn the user first that this uses the cluster's only collection slot.
- **Own file:** `references/import_data.md`.
- **Empty collection:** `references/create_collection.md`.

## 6. Test drive

Using one of their collections:
1. List the collections and show one collection's config (`weaviate_database`).
2. Run a hybrid search with a query that fits their data.
3. Ask a natural-language question with the Query Agent (`weaviate` skill `references/ask.md`, or a Query Agent server added with `weaviate-connect`).
4. Ask a documentation question through `weaviate_docs`.

## 7. What next

Offer these options:
- **Build an app.** Describe the app, then use the `weaviate-cookbooks` skill.
- **Design a schema for real data.** Run the `weaviate-architect` subagent.
- **Review existing Weaviate code.** Use the `weaviate-best-practices` skill.
