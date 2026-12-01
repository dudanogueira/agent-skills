# Weaviate

This workspace has the Weaviate plugin installed. Follow these rules whenever the task involves Weaviate.

- **Look it up, don't guess.** Before writing Weaviate client code or configuration you are unsure about, check the `weaviate_docs` MCP server or the `weaviate-best-practices` skill. Client APIs changed significantly between major versions.
- **Use current clients.** Python: `weaviate-client` v4 (`weaviate.connect_to_weaviate_cloud`, `weaviate.connect_to_local`, `client.collections.use(...)`). TypeScript/JavaScript: `weaviate-client` v3. Never write code for the deprecated Python v3 client (`weaviate.Client(...)`) or the legacy `weaviate-ts-client` package.
- **No new GraphQL queries.** The GraphQL API is deprecated. Use the client query methods over gRPC.
- **Configure vectors per collection** with `vector_config=Configure.Vectors.*`, not the legacy `vectorizer_config` / `Configure.Vectorizer`.
- **Never hardcode credentials.** Read `WEAVIATE_URL`, `WEAVIATE_API_KEY` and model-provider keys (for example `OPENAI_API_KEY`) from environment variables. Never ask the user to paste secrets into the chat, and never print them.
- **Always close the client.** Use a context manager (`with weaviate.connect_to_...() as client:`) or call `client.close()`.
- **Ask before writing to a live cluster.** Before creating or deleting collections or upserting objects through MCP tools or the skill scripts, confirm with the user. Free Weaviate Cloud sandboxes allow only one collection.
- **Pick the right tool.** Use the `weaviate_database` MCP server for quick reads (collection configs, tenants, hybrid queries). Use the `weaviate` skill scripts for imports, aggregations and collection creation, and whenever MCP is not available. The scripts use the Python client and work with any Weaviate: Cloud, local or self-hosted, with or without an API key. For local or self-hosted instances, prefer the scripts unless the user has set up MCP for that instance.
- **Know which cluster.** The user may have more clusters connected through `weaviate-connect` (for example `weaviate-staging`, `weaviate-prod`) and Query Agent servers (`weaviate-<alias>-query-agent`). When more than one cluster is available and the user hasn't named one, ask which to use. Never write to a production cluster without explicit confirmation.
