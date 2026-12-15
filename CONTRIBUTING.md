# Contributing

## Search

Documentation search is Zensical's built-in client-side search (open it with the
Search box or `/` / `Cmd+K`).

### Exclude noisy sections from the index

Long example, sample-request, and code-dump sections inflate term frequency and pull
example pages above canonical task pages. They also produce long result previews.
Exclude such a section by adding the `data-search-exclude` pragma after its heading.
This needs the `attr_list` markdown extension, which is already enabled.

```markdown
## Sample requests {data-search-exclude}
```

Exclude a section when it is mostly code or repeated payloads and adds little
searchable prose. Do not exclude conceptual or task sections.

### Ranking (`search.boost`)

Some pages still carry a `search.boost` value in their front matter (2.0 for setup and
connection pages, 0.6 for troubleshooting and release notes, 0.3 for deprecated pages).
Zensical 0.0.43's search does not support boosting, so these values currently have no
effect. They are kept so the intent is not lost; keep setting them on new pages.
