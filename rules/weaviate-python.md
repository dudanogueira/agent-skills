---
trigger: glob
globs: "**/*.py, **/*.ipynb, **/pyproject.toml, **/requirements*.txt"
---

# Weaviate Python client (v4)

Apply only when the file uses or should use Weaviate (`import weaviate`, `weaviate-client`).

- Pin `weaviate-client>=4` and a matching server version. Check the release matrix in the docs before choosing.
- Connect with a helper and a context manager:

  ```python
  import os
  import weaviate
  from weaviate.classes.init import Auth

  with weaviate.connect_to_weaviate_cloud(
      cluster_url=os.environ["WEAVIATE_URL"],
      auth_credentials=Auth.api_key(os.environ["WEAVIATE_API_KEY"]),
      headers={"X-OpenAI-Api-Key": os.environ["OPENAI_API_KEY"]},  # only if a collection uses OpenAI
  ) as client:
      articles = client.collections.use("Article")
  ```

  For a local instance, use `weaviate.connect_to_local()`. HTTP (8080) and gRPC (50051) must both be reachable.
- Define vectors with `vector_config=Configure.Vectors.<provider>(name=..., source_properties=[...])`. Do not use `vectorizer_config` or `Configure.Vectorizer`.
- Import with `collection.batch.stream()` or `collection.data.ingest(...)`. Check `batch.number_errors` and `collection.batch.failed_objects` afterwards. Use `generate_uuid5(<unique key>)` to make imports idempotent.
- Query with `collection.query.hybrid(...)` / `near_text(...)` / `bm25(...)`, and use `Filter.by_property(...)` for filters. Do not build GraphQL strings.
- Use `weaviate.use_async_with_weaviate_cloud(...)` in async apps (FastAPI and similar).
- For full guidance, load the `weaviate-best-practices` skill.
