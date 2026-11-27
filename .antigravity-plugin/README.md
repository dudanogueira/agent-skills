# Weaviate for Antigravity

Build AI applications on [Weaviate](https://weaviate.io), the open-source vector database, from your Antigravity agent. Search and manage your collections, ask natural-language questions with the Weaviate Query Agent, and get current, version-aware guidance for schemas, ingestion, hybrid search, RAG and agents.

## What's included

| Type | Name | What it does |
|---|---|---|
| MCP server | `weaviate_docs` | Answers questions from the Weaviate documentation |
| Skill | `/weaviate-quickstart` | Guided onboarding: create a free cluster, connect, load data, try everything |
| Skill | `/weaviate-connect` | **Optional.** Adds MCP servers for your cluster's built-in MCP endpoint (`/v1/mcp`) and the [Query Agent](https://docs.weaviate.io/agents/query) |
| Skill | `/weaviate` | Scripts to create collections, import CSV/JSON/JSONL/PDF, explore, filter and search |
| Skill | `/weaviate-cookbooks` | Blueprints for Query Agent chatbots, data explorers, basic/advanced/multimodal/agentic RAG and agents |
| Skill | `/weaviate-best-practices` | Schema, vector index and quantization, batch ingestion, hybrid search and reranking |
| Subagent | `weaviate-architect` | Designs collections and retrieval strategy for your app, or reviews existing Weaviate code |
| Rules | `AGENTS.md`, Python and TypeScript rules | Keep generated code on current clients (Python v4, TypeScript v3), with no hardcoded keys and no deprecated GraphQL |

## Setup

1. **Get a Weaviate instance.** Create a free sandbox in the [Weaviate Cloud console](https://console.weaviate.cloud/signin?utm_source=antigravity&utm_campaign=agent_skills). Copy the **REST Endpoint** and create an **API key**. To run locally instead, start Weaviate with Docker ([quickstart](https://docs.weaviate.io/weaviate/quickstart/local)). To use the optional MCP servers locally, also set `MCP_SERVER_ENABLED=true` and enable API-key authentication. `/weaviate-quickstart` has a ready-made config.
2. **Install the plugin:**
   ```bash
   agy plugin install weaviate@antigravity-plugins-partners
   # or from source
   agy plugin install https://github.com/weaviate/agent-skills
   ```
3. **Set environment variables.** The `weaviate` skill's Python scripts read `WEAVIATE_URL` and `WEAVIATE_API_KEY` from your environment, so export them or put them in a git-ignored `.env`. The scripts need Python 3.11+ and [uv](https://docs.astral.sh/uv/). If a collection uses an external model provider, also set that provider's key, for example `OPENAI_API_KEY`.

4. **Optional: connect over MCP.** The plugin installs enabled and needs no credentials. Its only MCP server is the Weaviate docs. If you also want the agent to call your cluster directly through MCP tools, run `/weaviate-connect`. It adds two servers to your own `~/.gemini/config/mcp_config.json`:

   | Server | What it does |
   |---|---|
   | `weaviate-database` | Your cluster's built-in MCP endpoint: collection configs, tenants, hybrid search, object upserts (respects your API key's RBAC role) |
   | `weaviate-query-agent` | Natural-language *ask* and *search* over your collections (Weaviate Cloud) |

   Skip this step if you don't want MCP access to your cluster. Everything else works without it.

Not sure where to start? Run `/weaviate-quickstart`.

## Try it

- "List my Weaviate collections and run a hybrid search on the most relevant one"
- "Design a Weaviate schema and search strategy for my product catalog"
- "Build a RAG chatbot on my Weaviate data using the Query Agent"

## Requirements and notes

- The optional `weaviate-database` server needs Weaviate **v1.37+** with the MCP server enabled. It is always on in Weaviate Cloud. On self-hosted instances, set `MCP_SERVER_ENABLED=true`. Write access (upserts) is off by default; set `MCP_SERVER_WRITE_ACCESS_ENABLED=true` to allow it.
- The optional `weaviate-query-agent` server works with Weaviate Cloud clusters only.
- What the agent can do on your cluster is limited by your API key's role. Use a read-only key if you want read-only access.

## Links

- [Weaviate documentation](https://docs.weaviate.io/weaviate)
- [Built-in MCP server](https://docs.weaviate.io/weaviate/configuration/mcp-server)
- [Query Agent MCP](https://docs.weaviate.io/query-agent/clients/mcp)
- [Source and issues](https://github.com/weaviate/agent-skills)
