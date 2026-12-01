# Weaviate for Antigravity

Build AI applications on [Weaviate](https://weaviate.io), the open-source vector database, from your Antigravity agent. Search and manage your collections, ask natural-language questions with the Weaviate Query Agent, and get current, version-aware guidance for schemas, ingestion, hybrid search, RAG and agents.

## What's included

| Type | Name | What it does |
|---|---|---|
| MCP server | `weaviate_docs` | Answers questions from the Weaviate documentation |
| MCP server | `weaviate_database` | Connects to your cluster's built-in MCP endpoint (`/v1/mcp`): collection configs, tenants, hybrid search, object upserts (respects your API key's RBAC role) |
| Skill | `/weaviate-quickstart` | Guided onboarding: create a free cluster, connect, load data, try everything |
| Skill | `/weaviate-connect` | **Optional.** Adds more clusters (staging, prod, ...) and the [Query Agent](https://docs.weaviate.io/agents/query) as MCP servers |
| Skill | `/weaviate` | Scripts to create collections, import CSV/JSON/JSONL/PDF, explore, filter and search |
| Skill | `/weaviate-cookbooks` | Blueprints for Query Agent chatbots, data explorers, basic/advanced/multimodal/agentic RAG and agents |
| Skill | `/weaviate-best-practices` | Schema, vector index and quantization, batch ingestion, hybrid search and reranking |
| Subagent | `weaviate-architect` | Designs collections and retrieval strategy for your app, or reviews existing Weaviate code |
| Rules | `AGENTS.md`, Python and TypeScript rules | Keep generated code on current clients (Python v4, TypeScript v3), with no hardcoded keys and no deprecated GraphQL |

## Setup

1. **Get a Weaviate instance.** Create a free sandbox in the [Weaviate Cloud console](https://console.weaviate.cloud/signin?utm_source=antigravity&utm_campaign=agent_skills). Copy the **REST Endpoint** and create an **API key**. To run locally instead, see [Local Weaviate](#local-weaviate) below.
2. **Install the plugin:**
   ```bash
   agy plugin install weaviate@antigravity-plugins-partners
   # or from source
   agy plugin install https://github.com/weaviate/agent-skills
   ```
3. **Enable and configure the plugin.** It installs disabled until it's configured. Open **Customizations → Installed** in the app, or `/plugin` in the CLI, then turn on **Weaviate** and fill in:

   | Variable | Value |
   |---|---|
   | `WEAVIATE_URL` | Cluster REST endpoint, including `https://`, e.g. `https://abc123.c0.europe-west3.gcp.weaviate.cloud` (local: `http://localhost:8080`) |
   | `WEAVIATE_API_KEY` | Cluster API key |

4. **Set environment variables for the skill scripts.** The `weaviate` skill's Python scripts read `WEAVIATE_URL` and `WEAVIATE_API_KEY` from your environment, so export them or put them in a git-ignored `.env`. The scripts need Python 3.11+ and [uv](https://docs.astral.sh/uv/). If a collection uses an external model provider, also set that provider's key, for example `OPENAI_API_KEY`.

5. **Optional: more clusters or the Query Agent.** Run `/weaviate-connect` to add them as extra MCP servers, one per cluster.

Not sure where to start? Run `/weaviate-quickstart`.

## Try it

- "List my Weaviate collections and run a hybrid search on the most relevant one"
- "Design a Weaviate schema and search strategy for my product catalog"
- "Build a RAG chatbot on my Weaviate data using the Query Agent"

## Local Weaviate

The plugin also works with a local or self-hosted Weaviate.

- **Ready-made stack:** [`antigravity/skills/weaviate-quickstart/assets/docker-compose.yml`](../antigravity/skills/weaviate-quickstart/assets/docker-compose.yml) runs Weaviate 1.41 with the MCP server, API-key auth and a local embedding model (`text2vec-model2vec`). Put `WEAVIATE_API_KEY=<your key>` in a git-ignored `.env` next to it and run `docker compose up -d`. Then use `http://localhost:8080` and that key in the setup dialog and the environment. `/weaviate-quickstart` walks you through it.
- **Why an API key?** The plugin's MCP connection always sends one, because Antigravity requires every setup field. A Weaviate with no authentication rejects requests that carry an API key.
- **Without MCP:** the skill scripts connect through the Python client (`connect_to_custom`). They work with any instance, including one with no API key: set only `WEAVIATE_URL`. If gRPC isn't on port 50051, also set `WEAVIATE_GRPC_PORT`.
- **Weaviate Cloud only:** the Query Agent and the `text2vec_weaviate` vectorizer. Locally, create collections with `--vectorizer text2vec_model2vec`.

## Requirements and notes

- `weaviate_database` needs Weaviate **v1.37+** with the MCP server enabled. It is always on in Weaviate Cloud. On self-hosted instances, set `MCP_SERVER_ENABLED=true`. Write access (upserts) is off by default; set `MCP_SERVER_WRITE_ACCESS_ENABLED=true` to allow it.
- Query Agent servers work with Weaviate Cloud clusters only.
- What the agent can do on your cluster is limited by your API key's role. Use a read-only key if you want read-only access.
- **Don't want MCP access to your cluster?** Antigravity requires every MCP setting before it enables a plugin, so the setup dialog can't be skipped. Fill it in, then turn off `weaviate_database` under **Customizations → Installed → MCP Servers**. The skills and scripts still work through the Weaviate Python client, using the environment variables from step 4. We've asked the Antigravity team to support optional MCP settings.

## Links

- [Weaviate documentation](https://docs.weaviate.io/weaviate)
- [Built-in MCP server](https://docs.weaviate.io/weaviate/configuration/mcp-server)
- [Query Agent MCP](https://docs.weaviate.io/query-agent/clients/mcp)
- [Source and issues](https://github.com/weaviate/agent-skills)
