# Search and content review

## Baseline on 26 December 2026

Reviewed [revision a1651ab](https://github.com/dmoliveira/ai-ml-atlas/tree/a1651abd4ed91a15d14c23a0c1d7377694257bc2) using the published HTTP responses, the source templates and the generated production tree. Firecrawl also rendered the home page and the printable transformer chapter. The observations describe discoverability, not measured search rankings.

| Priority | Evidence | Effect on a reader | Fix and verification |
| --- | --- | --- | --- |
| High | The [homepage](https://dmoliveira.github.io/ai-ml-atlas/) returned 2,154 bytes with an empty main element and two fallback links. The 144 individual course screens used fragment routes such as [the original attention lesson](https://dmoliveira.github.io/ai-ml-atlas/#/lesson/attention). | A client requesting a lesson receives the same resource and share preview as a client requesting the homepage. | Publish stable directories with real HTML. Walk the link graph without scripts, test old addresses and compare the enhanced version. |
| High | The [project sitemap](https://dmoliveira.github.io/ai-ml-atlas/sitemap.xml) returned HTTP 404. The [host policy](https://dmoliveira.github.io/robots.txt) allowed crawling and advertised a separate host sitemap that did not list Atlas. | New pages depend on link discovery. | Publish a project sitemap, link it from the site and check every entry. Leave the host repository alone. |
| High | Lessons changed the browser title but inherited the homepage description and artwork. The [print chapter](https://dmoliveira.github.io/ai-ml-atlas/reader/12.html) had a title and no description. Neither sampled response specified a canonical URL or structured data. | Shared links lack page-specific context. Readers cannot tell which page addresses a question. | Give every public page a specific title, description, canonical URL and preview. Validate author, course, resource and breadcrumb data against actual visible content. |
| Medium | The course offered a short worked example and numerical practice per lesson. Search used literal word matching. Topics such as decision thresholds, masking and vector retrieval span multiple chapters. | A student landing in a later year can miss the definition, earlier assumptions or consequences of a mistake. | Add a linked glossary, a misconception check and cross-topic follow-up for each lesson. Write reproducible case studies that require decisions from evidence. Include print and offline users. |

## Delivery sequence

1. Keep stable study IDs while making shared and internal URLs readable. Preserve the original bookmarks, classroom links, saved lab settings and backup format.
2. Make public pages useful immediately in the HTML response. Include real navigation, lab evidence and Python examples. Keep personal dashboards out of the discovery list.
3. Extend the explanations, practice and subject links. Use one source for browser, print and notebooks where applicable.
4. Test the content, initial responses, JavaScript enhancements and subdirectory deployment. Repeat live checks after publication.

The design follows Google Search Central on [JavaScript and links](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics), [canonical URLs](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), [sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [breadcrumbs](https://developers.google.com/search/docs/appearance/structured-data/breadcrumb) and [useful original content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content).
