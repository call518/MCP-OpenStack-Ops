# Large Listings: Paging Every List Tool at the OpenStack APIs

Date: 2026-12-04. Changes are in commit `9d39270` and the commit that follows
it.

## 1. Purpose

Read tools were written and tested against a single-node lab with a few
resources. In a large cloud, a request such as "show my VMs" could:

- return every item in one response: a simulated 5,000-server project
  produced about 6 MiB (about 1.5 million tokens) of JSON, far beyond a
  model's context;
- make one API call per listed item (an image lookup per server, a full port
  listing per router), so the call count grew with the project;
- list the whole collection on every page request, even after the response
  was paged.

The goal was that every list tool returns one bounded page, reads only that
page from the OpenStack API where the API allows, and reports totals only on
request.

## 2. What changed

- **One contract for all 57 list tools** (`src/mcp_openstack_ops/paging.py`):
  `limit` (default 50, capped by `LIST_MAX_LIMIT`), `marker` (the previous
  page's `next_marker`) and `include_total_count`; every page reports
  `count`, `limit`, `has_next` and `next_marker`, and `total_count` only on
  request. `offset`, `include_all` and the tools' former count fields were
  removed.
- **API-level paging for 42 tools:** 37 pass `limit + 1` and the marker to
  their openstacksdk list call, and 5 use Aodh, Barbican and Gnocchi paging.
  The other 15 (substring search, sorted, merged or aggregated listings, and
  calls without paging) list everything and page in memory.
- **Paging follows the SDK, with a fallback:** when a server ignores the
  marker or the paged request fails (HTTP 400/500, or the SDK stopping an
  endless loop because the server ignores `limit`), that call lists
  everything without paging parameters and pages in memory. Results stay
  correct; only that call is slower. Per-service support was read from the
  upstream code and recorded in `ToDo.md`, not built into the code.
- **Per-item lookups removed or bounded by the page:** instance images,
  router interface ports, network subnets, floating IP pool subnets and IPs,
  load balancer pool members.
- **Related fixes:** Barbican lists and Gnocchi metrics could not read past
  their first page; `total_count` now counts only what a tool shows; Gnocchi
  searches are sorted by ID, because its unsorted marker paging repeated
  resources.
- **Tests:** `tests/test_large_listings.py` classifies every read tool and
  checks paging, call counts and fallbacks against a simulated cloud of
  1,200 resources per listing.
- **Documentation:** README mapping, configuration and usage guides, server
  instructions, `ToDo.md` and `docs/validation.md`, in English and Korean.

## 3. Expected effects

- A list response stays within `LIST_MAX_LIMIT` items (100 by default)
  whatever the project size, so clients with small contexts can list large
  projects page by page.
- For the 42 API-paged tools, a page costs one small API request instead of
  a full listing, where the server pages.
- API calls per page no longer grow with the number of resources.
- Totals are exact when asked for (`include_total_count=true`) and cost a
  full listing only then.

Trade-offs: the response format changed (`marker` instead of `offset`,
`total_count` only on request); a page can hold fewer than `limit` items when
a tool filters the API page; with `all_projects`, `scope` covers the page
read.

## 4. Verification and remaining work

- Unit tests and the 2026-12-04 live paging and tool checks on the Kolla lab
  are recorded in `docs/validation.md`.
- Remaining items (memory-paged tools, servers that do not page, marker edge
  cases, a check on a larger cloud) are tracked in `ToDo.md` under
  "Large listings".
