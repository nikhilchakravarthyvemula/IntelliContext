<!-- intellicontext:instructions -->
# IntelliContext token-saving tools

This workspace exposes IntelliContext MCP tools. To conserve the context window,
prefer them over the built-in equivalents:

- **Reading files:** use `intellicontext_read` instead of the built-in file read
  for any file that is large or that you may read more than once. The first read
  returns full content and caches it; re-reads of the unchanged file return a
  ~20-token marker instead of the whole file.
- **Large outputs:** after you produce or receive large tool output (JSON, logs,
  search results, command output) that must stay in context, call
  `intellicontext_compress` on it and keep the compressed text + its hash.
- **Need the original back:** call `intellicontext_retrieve` with the hash to get
  the full uncompressed content on demand.
- **Reporting:** call `intellicontext_stats` to show how many tokens were saved.

Only fall back to the built-in read/inline-paste when you explicitly need
guaranteed-fresh full content (e.g. right after a file changes).
<!-- /intellicontext:instructions -->
