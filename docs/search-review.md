# Search and content review

## Baseline on 26 December 2026

Reviewed [revision a1651ab](https://github.com/dmoliveira/ai-ml-atlas/tree/a1651abd4ed91a15d14c23a0c1d7377694257bc2) using the published HTTP responses, the source templates and the generated production tree. Firecrawl also rendered the home page and the printable transformer chapter. The review covered what crawlers and readers can access.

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

## What changed

These results describe [the published course at 4c1fc1f](https://github.com/dmoliveira/ai-ml-atlas/tree/4c1fc1fda7587d1cde18fbce91cfc349a9f99264). The [review guide](implementation.md#search-study-resources-and-performance) separates the work into four comparisons.

| Check | Result |
| --- | --- |
| Direct entry | The homepage returns 32,014 bytes of HTML and the [attention lesson](https://dmoliveira.github.io/ai-ml-atlas/lessons/attention/) returns 22,203. Both contain the heading, navigation and teaching material. Firecrawl retrieved that lesson and the [BERT tutorial](https://dmoliveira.github.io/ai-ml-atlas/tutorials/transformers-padding-mask/) with distinct canonical URLs, page titles and descriptions. |
| Discovery | The [sitemap](https://dmoliveira.github.io/ai-ml-atlas/sitemap.xml) has 196 public URLs. The set includes nine entry pages, 16 chapters, 96 lessons, 16 labs, 16 projects, 16 case studies, ten tutorials and 17 printable pages. A breadth-first crawl of HTML links reaches all of them within two links of home. |
| Metadata | All 196 have distinct titles and descriptions, one H1, a self-referencing canonical and a social preview. The 179 public application pages include structured data. The homepage describes the course and its chapters. Other application pages include a breadcrumb trail. Lab previews use actual frames, project previews use the reference plots and each library tutorial has its own explanatory figure. |
| Privacy and compatibility | Personal progress and review views carry `noindex,follow` and are outside the sitemap. Personal records stay in the browser. Old fragment links still open the corresponding page with JavaScript enabled. Practice flags, saved lab parameters and section anchors retain a single canonical page per topic. Missing paths return HTTP 404. |
| Content and links | The production HTML check covered 12,699 internal references including images, local downloads and fragments. All 77 distinct references from the reading lists, concepts, case studies and tutorials returned HTTP 200 after redirects on 26 December 2026. These checks establish reachability on the test date. |

### How a learner can use the new material

- **Start from a search term.** The [glossary](https://dmoliveira.github.io/ai-ml-atlas/glossary/) links 96 definitions to examples and common mistakes. Try “RAG” or “PCA”. Each lesson asks the learner to repair a specific misunderstanding and points to a related concept.
- **Investigate a decision.** In [16 Python case studies](https://dmoliveira.github.io/ai-ml-atlas/case-studies/), run two versions on the same problem. The [alarm budget example](https://dmoliveira.github.io/ai-ml-atlas/case-studies/roc-auc-at-a-fixed-budget/) asks why a higher area under the ROC curve can still leave an operator with more missed faults.
- **Check a library call.** The [ten tutorials](https://dmoliveira.github.io/ai-ml-atlas/tutorials/) have 30 worked steps and ten follow-up experiments. Every tutorial has reciprocal links with two lessons. The [FAISS example](https://dmoliveira.github.io/ai-ml-atlas/tutorials/faiss-cosine-search/) lets students verify a search score by hand.
- **Discuss an assumption.** The [study group directory](https://dmoliveira.github.io/ai-ml-atlas/community/) links to 16 problems. Try the [loss of a fault signal after projection](https://dmoliveira.github.io/ai-ml-atlas/chapters/unsupervised-learning/#discussion). Both rounds and their worked answers are also in the printable chapter.

## Mobile measurements

Two Lighthouse 13.4.1 passes used headless Chromium 161 with simulated mobile throttling and fresh profiles on the public Pages site. Each cell shows [the tutorial release](https://github.com/dmoliveira/ai-ml-atlas/commit/e95026a726bde17d999cd00ccee8975b30497323) followed by [the mobile changes](https://github.com/dmoliveira/ai-ml-atlas/commit/4c1fc1fda7587d1cde18fbce91cfc349a9f99264). Each pass sampled each page once. All five scored 100/100 in the SEO, accessibility and best practices categories in both passes.

| Public page | Performance / 100 | Largest contentful paint (s) | Cumulative layout shift | Transfer (KiB) |
| --- | --- | --- | --- | --- |
| Home | 73 → 94 | 5.95 → 2.71 | 0.034 → 0 | 1,010 → 481 |
| Attention lesson | 93 → 94 | 2.41 → 2.64 | 0.094 → 0.005 | 536 → 321 |
| BERT padding tutorial | 91 → 99 | 2.90 → 2.05 | 0.036 → 0.018 | 374 → 383 |
| KV cache case study | 97 → 95 | 2.19 → 2.57 | 0.045 → 0 | 312 → 321 |
| 3D gradient descent lab | 76 → 94 | 3.07 → 2.72 | 0.036 → 0 | 348 → 358 |

The phone banner and four first-year thumbnails total 132,526 bytes compared with 683,244 bytes for the originals. The lesson player can display track length without requesting the MP3. At 320, 390, 412, 768 and 1,200 CSS pixels wide, the opening paragraph of the attention lesson started at the same vertical position before and after the controls loaded in a fresh local Chromium profile.

The second pass showed a slower largest paint on the attention lesson and KV cache case study. Browser load, network timing and machine load vary. These samples cannot establish a lasting speed change, a ranking improvement, real-user Core Web Vitals or whether a search engine has indexed any URL.

## Reproduce and monitor

1. Run `npm test`, `npm run build` and `npm run test:discovery`. Run the browser, reader and accessibility checks in [CONTRIBUTING.md](../CONTRIBUTING.md). The link crawl and navigation checks also run in the [publication workflow](../.github/workflows/pages.yml).
2. After the matching commit is live, run `python3 tests/published.py --assets`. The check uses curl and compares the served bytes with the production build, including the offline archive. Omit `--assets` for HTML and sitemap checks only.
3. To repeat the page sample with Lighthouse installed, run `lighthouse https://dmoliveira.github.io/ai-ml-atlas/ --chrome-flags="--headless" --only-categories=seo,accessibility,best-practices,performance`. Recheck individual URLs and compare several runs under similar conditions before attributing a small change to a release.
4. The account-wide robots file and sitemap belong to the host site. This repository publishes and links its own [course sitemap](https://dmoliveira.github.io/ai-ml-atlas/sitemap.xml). No Search Console property was used or changed. A verified owner can [submit the course sitemap and check processing](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap). To measure the effect on learners, compare search impressions, clicks, queries and landing pages over comparable periods and record the dates.
