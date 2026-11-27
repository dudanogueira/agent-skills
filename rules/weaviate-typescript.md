---
trigger: glob
globs: "**/*.ts, **/*.tsx, **/*.js, **/*.mjs, **/package.json"
---

# Weaviate TypeScript/JavaScript client (v3)

Apply only when the file uses or should use Weaviate (`weaviate-client` package).

- Use the `weaviate-client` package v3 or later. The old `weaviate-ts-client` package is deprecated, so don't add it.
- The v3 client uses gRPC and runs on Node.js. It does not run in the browser, so call Weaviate from server code (API routes, server actions), never from client components.
- Connect with the helpers and read credentials from the environment:

  ```ts
  import weaviate from 'weaviate-client';

  const client = await weaviate.connectToWeaviateCloud(process.env.WEAVIATE_URL!, {
    authCredentials: new weaviate.ApiKey(process.env.WEAVIATE_API_KEY!),
  });
  const articles = client.collections.use('Article');
  // ... queries
  await client.close();
  ```

  For a local instance, use `weaviate.connectToLocal()`.
- Query with `collection.query.hybrid(...)`, `nearText(...)`, `bm25(...)`, and use `collection.filter.byProperty(...)` for filters. Do not build GraphQL strings.
- If unsure about a method's signature, check the `weaviate_docs` MCP server before writing code.
