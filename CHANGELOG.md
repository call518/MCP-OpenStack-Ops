# Changelog

Generated from Git history by `python scripts/generate_changelog.py`.
Each release lists its non-merge commits, newest first, except commits
that change only CHANGELOG.md; dates are tag dates in UTC.

## [5.2.0](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.9...5.2.0) - 2026-12-22

- deps(deps): bump docutils from 0.22.4 to 0.23.1 ([c2b0af5](https://github.com/call518/MCP-OpenStack-Ops/commit/c2b0af5d5f5a00f3b5c69ba556295165d5529402))
- deps(deps): bump openstacksdk from 4.26.0 to 4.27.0 ([c4c847e](https://github.com/call518/MCP-OpenStack-Ops/commit/c4c847e2e72b4fab56d7599983572e94e8d9d9d9))
- deps(deps): bump fastmcp from 4.2.8 to 4.2.10 ([87d096a](https://github.com/call518/MCP-OpenStack-Ops/commit/87d096a1d4ef45378caa277893bd23ceb7015dd0))
- deps(deps): bump ruff from 0.17.7 to 0.17.8 ([b915fd5](https://github.com/call518/MCP-OpenStack-Ops/commit/b915fd5b858117757d1432d94de10de4a1109780))
- docs: restore Quick Start flow diagram and use unreferenced screenshots ([a426968](https://github.com/call518/MCP-OpenStack-Ops/commit/a42696817e4be7b589c756f0bcbb7a9155adaa35))

## [5.1.9](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.8...5.1.9) - 2026-12-14

- deps(deps): bump fastmcp from 4.2.6 to 4.2.8 ([dc1620d](https://github.com/call518/MCP-OpenStack-Ops/commit/dc1620de08aeec48ad05ffc5906b109a051191ac))
- deps(deps): bump ruff from 0.17.6 to 0.17.7 ([12c295c](https://github.com/call518/MCP-OpenStack-Ops/commit/12c295cfa5c14dc618c047c460b866a3fd6f5ccc))
- deps(deps): bump cryptography from 51.0.0 to 51.0.1 ([ce950c1](https://github.com/call518/MCP-OpenStack-Ops/commit/ce950c177d4e9423c3e6eb12e8e5581bccb4b985))
- docs: add CONTRIBUTING guide and drop Copilot instructions ([3c1666e](https://github.com/call518/MCP-OpenStack-Ops/commit/3c1666ed48ab5a2d8d05a4f5d77e28f9dcc6c48a))
- Fix LICENSE ([372fcc3](https://github.com/call518/MCP-OpenStack-Ops/commit/372fcc37a6c859b7986eba2ecd8ea3d70b7b94c0))

## [5.1.8](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.7...5.1.8) - 2026-12-11

- chore(release): add CHANGELOG.md generated from release tags ([a9776c2](https://github.com/call518/MCP-OpenStack-Ops/commit/a9776c270582e4cb675c5b3297b13021d04a06c7))
- chore(release): show each commit's author date in UTC in release notes ([b073963](https://github.com/call518/MCP-OpenStack-Ops/commit/b073963f7efd6294959bd61bc1132b1cf3620fdb))

## [5.1.7](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.6...5.1.7) - 2026-12-07

- deps(deps): bump cryptography from 50.0.2 to 51.0.0 ([4ed57b8](https://github.com/call518/MCP-OpenStack-Ops/commit/4ed57b8346779179ce70767cda618ff32bd8a01a))

## [5.1.6](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.5...5.1.6) - 2026-12-06

- deps(deps): bump filelock from 4.2.1 to 4.3.0 ([5323193](https://github.com/call518/MCP-OpenStack-Ops/commit/5323193e072755a2766bda764acee09288cff8a3))
- docs: add a sample Rally report analysis written in Claude Desktop ([0db3a52](https://github.com/call518/MCP-OpenStack-Ops/commit/0db3a5286751ffacd56b79a6973257c33fa80f0f))
- docs: record the Claude Desktop check of the Rally report settings ([be14b9e](https://github.com/call518/MCP-OpenStack-Ops/commit/be14b9e07901d5a86ecb584219523b3febc87363))

## [5.1.5](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.4...5.1.5) - 2026-12-06

- fix: give optional bundle paths an empty default ([aa3e1f9](https://github.com/call518/MCP-OpenStack-Ops/commit/aa3e1f9113ffefcba4ae2963b4620ea8a89ee4d4))

## [5.1.4](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.3...5.1.4) - 2026-12-06

- feat: add opt-in tools that analyze Rally task reports ([59d3a75](https://github.com/call518/MCP-OpenStack-Ops/commit/59d3a7527fc9c433cc0a2ca80d57061be34bb9a6))
- docs: replace the Rally guide with a link to Rally-OpenStack-BMT ([133f560](https://github.com/call518/MCP-OpenStack-Ops/commit/133f560aab4cff6aa17bbe9c9783c51fe8dd6448))
- docs: add a Rally guide for testing the OpenStack cloud itself ([664528f](https://github.com/call518/MCP-OpenStack-Ops/commit/664528f19eb5042eb63262195f0576605725298b))
- docs: add a load balancer floating IP check to the E2E prompt ([2940515](https://github.com/call518/MCP-OpenStack-Ops/commit/29405158a35deb80e48a40002d02b5698de100fa))

## [5.1.3](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.2...5.1.3) - 2026-12-06

- docs: add the Glama TDQS review and its follow-up status ([82637d6](https://github.com/call518/MCP-OpenStack-Ops/commit/82637d60ca4a488c250154d6d31e3c6ca9b8e1e5))
- feat: mark read tools read-only and sharpen read-tool descriptions ([2f10f7b](https://github.com/call518/MCP-OpenStack-Ops/commit/2f10f7b16f8fa42ff9bafc350a5764745d6e712e))
- fix: state get\_instance's current-project scope in its description ([9b549e6](https://github.com/call518/MCP-OpenStack-Ops/commit/9b549e68591a9068b9b460ae2a35c238f75abb23))

## [5.1.2](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.1...5.1.2) - 2026-12-05

- feat: serve single-account HTTP without MCP sessions ([89db4c4](https://github.com/call518/MCP-OpenStack-Ops/commit/89db4c4a4fbcba4afc5c73210d75362acd82be1f))
- docs: add Glama badge and "Try it on Glama" section ([982f24d](https://github.com/call518/MCP-OpenStack-Ops/commit/982f24dddaf567ed399625b5f84de983221a730e))
- docs: show the end-to-end prompt check's network topology ([fc913d7](https://github.com/call518/MCP-OpenStack-Ops/commit/fc913d7adf59d50bf75944d93a2831fd58c1c428))
- docs: add an end-to-end prompt check to the development guide ([569a9ad](https://github.com/call518/MCP-OpenStack-Ops/commit/569a9ad7b95c98940c5adead983136ce4dd86073))
- Add Canopii Badge ([000d941](https://github.com/call518/MCP-OpenStack-Ops/commit/000d9411706f10afe8ced9f13bdafa085a82562c))
- docs: record the 2026-12-04 Claude Code prompt check of router and keypair paths ([edec253](https://github.com/call518/MCP-OpenStack-Ops/commit/edec253eb89443c09054795f9e1d65a63691c33a))

## [5.1.1](https://github.com/call518/MCP-OpenStack-Ops/compare/5.1.0...5.1.1) - 2026-12-04

- feat: add and remove router interfaces ([bcf88bb](https://github.com/call518/MCP-OpenStack-Ops/commit/bcf88bb9aa16c775bc4178d6316e32b340bdc033))
- feat: set and clear router external gateways; never return keypair private keys ([4727637](https://github.com/call518/MCP-OpenStack-Ops/commit/4727637a7db42561b7ccf902adc19b7ae2532803))

## [5.1.0](https://github.com/call518/MCP-OpenStack-Ops/compare/5.0.2...5.1.0) - 2026-12-04

- feat: page list tools at the OpenStack APIs with marker paging ([78fbe0a](https://github.com/call518/MCP-OpenStack-Ops/commit/78fbe0a8e7e09ddb0bea0134a7fe217a35f1c1e6))
- feat: return one page from every list tool and remove per-item lookups ([9d39270](https://github.com/call518/MCP-OpenStack-Ops/commit/9d39270ee2b9f82825ec85a9c8f3cb2df06f4891))
- docs: record instance user-data as an on-hold ToDo item ([fb45885](https://github.com/call518/MCP-OpenStack-Ops/commit/fb458858f96d0cb6b29817d51020ec6cada668d5))

## [5.0.2](https://github.com/call518/MCP-OpenStack-Ops/compare/5.0.1...5.0.2) - 2026-11-30

- deps(deps): bump pytest-asyncio from 1.3.0 to 1.5.0 ([0c075c9](https://github.com/call518/MCP-OpenStack-Ops/commit/0c075c94d66895420bfca4d5c42a04d5bedf64dd))
- deps(deps): bump httpx from 0.28.1 to 0.29.0 ([3155eb9](https://github.com/call518/MCP-OpenStack-Ops/commit/3155eb9a4a932e49d3cd3aabd2ddd43cbc3dbe61))
- deps(deps): bump fastmcp from 4.2.2 to 4.2.6 ([d6917e7](https://github.com/call518/MCP-OpenStack-Ops/commit/d6917e7cb527b0f7c731b7e3ebeec62067e53ade))
- deps(deps): bump openstacksdk from 4.24.0 to 4.26.0 ([e3031c2](https://github.com/call518/MCP-OpenStack-Ops/commit/e3031c2b4edd36ab140bbc236598b9123cf30d2b))

## [5.0.1](https://github.com/call518/MCP-OpenStack-Ops/compare/5.0.0...5.0.1) - 2026-11-30

- fix: reject Aodh alarm actions that cannot signal Heat ([9a06bd7](https://github.com/call518/MCP-OpenStack-Ops/commit/9a06bd774cff65035b8c985522681c7c81850fd2))
- fix: report whether OpenStack finished or only accepted a change ([e3d0001](https://github.com/call518/MCP-OpenStack-Ops/commit/e3d0001caaf61ad021c7ac5f114d3f921c482297))
- fix: accept null for optional tool parameters ([a2ff845](https://github.com/call518/MCP-OpenStack-Ops/commit/a2ff84561b36d4f9b2e32043f82a37b46767132f))
- refactor: resolve ruff findings that keep behavior ([fbb5355](https://github.com/call518/MCP-OpenStack-Ops/commit/fbb53554119669ca47edf324d869a47e613d19a4))
- fix: wait for OpenStack without blocking the event loop ([4d8ed0d](https://github.com/call518/MCP-OpenStack-Ops/commit/4d8ed0d98a4dd54cb8469a4010e5a1130fb1c2c9))
- style: apply ruff's safe automatic fixes ([ba80ee6](https://github.com/call518/MCP-OpenStack-Ops/commit/ba80ee6e9d6f799848711b0d920774c7c0c693c8))
- refactor: remove dead code found by ruff ([44c18e9](https://github.com/call518/MCP-OpenStack-Ops/commit/44c18e957f2dfa80721d25b69b704ee87016de84))
- build: add ruff to the dev extra ([8790245](https://github.com/call518/MCP-OpenStack-Ops/commit/8790245696b355543ca82bb9cd9b6a3b51bdd9d9))

## [5.0.0](https://github.com/call518/MCP-OpenStack-Ops/compare/4.1.3...5.0.0) - 2026-11-29

- fix: correct defects found by the OpenStack 2026.2 live check ([ce0a7e0](https://github.com/call518/MCP-OpenStack-Ops/commit/ce0a7e009ecf1c7b9e79956f8bb99c6fc06da537))

## [4.1.3](https://github.com/call518/MCP-OpenStack-Ops/compare/4.1.2...4.1.3) - 2026-11-24

- refactor!: move read actions from set\_\* tools to get\_\* tools ([318e7af](https://github.com/call518/MCP-OpenStack-Ops/commit/318e7aff6b6d788afd9087232a1c8c91061674be))

## [4.1.2](https://github.com/call518/MCP-OpenStack-Ops/compare/4.1.1...4.1.2) - 2026-11-23

- fix(storage): offer force for in-use snapshots; explain refused force upload ([bc23582](https://github.com/call518/MCP-OpenStack-Ops/commit/bc235826e568e02980711422873787f05b719be0))

## [4.1.1](https://github.com/call518/MCP-OpenStack-Ops/compare/4.1.0...4.1.1) - 2026-11-23

- fix: report real service state; live-check remaining unverified paths ([23938e1](https://github.com/call518/MCP-OpenStack-Ops/commit/23938e17c98b6b9feaa5462a4ce8d4e6a7804583))
- fix: correct defects found by live-checking Live unverified paths ([91f2df1](https://github.com/call518/MCP-OpenStack-Ops/commit/91f2df143138282b1b733680293ab029ec998645))
- deps(deps): bump pre-commit from 4.6.0 to 4.7.0 ([586d5bc](https://github.com/call518/MCP-OpenStack-Ops/commit/586d5bcef934737246adbf43dd77ce044a517a3b))
- deps(deps): bump python-dotenv from 1.2.2 to 1.2.4 ([d344522](https://github.com/call518/MCP-OpenStack-Ops/commit/d344522dd4011e1fe86a15a70d0fad45c534f722))
- deps(deps): bump cryptography from 50.0.0 to 50.0.2 ([c4d8914](https://github.com/call518/MCP-OpenStack-Ops/commit/c4d8914f67557f49a702c3fe4add149c3b4c5c6c))
- deps(deps): bump pytest from 9.0.3 to 9.2.0 ([47d4ef1](https://github.com/call518/MCP-OpenStack-Ops/commit/47d4ef111648d3ee42fa1bb5770958c3cdd8762c))
- deps(deps): bump fastmcp from 4.1.6 to 4.2.2 ([0126580](https://github.com/call518/MCP-OpenStack-Ops/commit/0126580de370d897d7159026e31aa037f0aed25a))

## [4.1.0](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.9...4.1.0) - 2026-11-23

- deps: lock openstacksdk 4.24.0; move Docker images to Rocky Linux 10.3 ([1f9da87](https://github.com/call518/MCP-OpenStack-Ops/commit/1f9da87eb57cca3897715becaff96fd7d2d9761d))
- docker(deps): bump rockylinux from 9.3 to 10.3 ([bb7b468](https://github.com/call518/MCP-OpenStack-Ops/commit/bb7b468cb1dece03ad6e8a375cb3f27f56e0692c))
- deps(deps): update openstacksdk requirement ([5927993](https://github.com/call518/MCP-OpenStack-Ops/commit/5927993f18f73900eb33e13084372f64f6e836fa))

## [4.0.9](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.8...4.0.9) - 2026-11-23

- fix(network,load-balancer): report fields that reads omitted; scope port reads ([edcd057](https://github.com/call518/MCP-OpenStack-Ops/commit/edcd05798e98764b1357b60aea7ec8ef5b36222d))
- docs: add full-stack Heat request examples to the usage guide ([afde6f7](https://github.com/call518/MCP-OpenStack-Ops/commit/afde6f75c0946368ffa8a0eac86d4542a17ec5d7))

## [4.0.8](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.7...4.0.8) - 2026-11-22

- feat(volume): create volumes from snapshots and upload volumes to images ([77fe691](https://github.com/call518/MCP-OpenStack-Ops/commit/77fe691aa9b0695306915d75259a2e505953d31d))
- feat(load-balancer): set VIP QoS policy and stop overwriting unset fields ([9931271](https://github.com/call518/MCP-OpenStack-Ops/commit/99312711985ebecc197b4f4cb3adf15418419f28))

## [4.0.7](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.6...4.0.7) - 2026-11-22

- fix(image): keep other custom properties on set\_image update ([0009b39](https://github.com/call518/MCP-OpenStack-Ops/commit/0009b39fe727aa0b504b227dbe5a19a8a65e489f))
- docs: align Korean docs with English and localize example prompts ([4916f16](https://github.com/call518/MCP-OpenStack-Ops/commit/4916f16d5be8d3c6f44dac13d0100b6244e239b8))

## [4.0.6](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.5...4.0.6) - 2026-11-22

- feat(network): manage Neutron QoS rules and policy attachments ([7253718](https://github.com/call518/MCP-OpenStack-Ops/commit/7253718ef9f6179ff475c9350531086cb2e90e1f))
- docs: mark unread CFN port optional and note unused Placement endpoint ([96ad042](https://github.com/call518/MCP-OpenStack-Ops/commit/96ad042f6211f77d3504e52325c9f6a8dde44180))
- docs: add Codex client guide and list every stdio env variable ([f1ab24f](https://github.com/call518/MCP-OpenStack-Ops/commit/f1ab24f757d2d7de39be725009c2003b66bd1474))

## [4.0.5](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.4...4.0.5) - 2026-11-21

- feat(connection): select service endpoints from the Keystone catalog ([643743e](https://github.com/call518/MCP-OpenStack-Ops/commit/643743e55ee8809820458323bfc5458e341fc1f2))
- fix(compute): negotiate microversions in multi-user mode and show flavor details ([b70c778](https://github.com/call518/MCP-OpenStack-Ops/commit/b70c7781b92d4ca4a70f4c35af601800e4a8697c))

## [4.0.4](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.3...4.0.4) - 2026-11-17

- feat(storage): add Cinder QoS volume type associations ([74de4a4](https://github.com/call518/MCP-OpenStack-Ops/commit/74de4a45d1ce021100ef2ad709e3d1183597a645))

## [4.0.3](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.2...4.0.3) - 2026-11-17

- fix: scope Glance writes, correct instance filters and make list limits configurable ([b4a1a41](https://github.com/call518/MCP-OpenStack-Ops/commit/b4a1a411f23979a5275ad6c24f08d55c07d9ac88))

## [4.0.2](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.1...4.0.2) - 2026-11-17

- fix(network,storage,identity): stop ignoring documented tool parameters ([b0bcada](https://github.com/call518/MCP-OpenStack-Ops/commit/b0bcada33e85d11c94273ef68c629a0df2272a69))

## [4.0.1](https://github.com/call518/MCP-OpenStack-Ops/compare/4.0.0...4.0.1) - 2026-11-17

- docs: show a natural-language CPU query of the autoscaled group ([568b098](https://github.com/call518/MCP-OpenStack-Ops/commit/568b098abd0b1261c4c829917262e7a73ca031f9))
- docs(heat): rebase the tutorial on a two-line request and its generated stack ([41b9fc0](https://github.com/call518/MCP-OpenStack-Ops/commit/41b9fc0c76fa7f9ea21cb0189c4ea9357d2894b8))
- docs: split floating ip unset mapping and drop unset from tool docstrings ([8f74492](https://github.com/call518/MCP-OpenStack-Ops/commit/8f744922abbbf728269d748aad0b0ea49a0fd455))
- update heat stack example images ([15cc59b](https://github.com/call518/MCP-OpenStack-Ops/commit/15cc59bfc1c56b00e57101e083ae20bdc8dc1634))
- docs(heat): lead the showcase with the natural-language request ([c800ada](https://github.com/call518/MCP-OpenStack-Ops/commit/c800ada1d26bccfbc1066f1af37862a18119a577))

## [4.0.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.9.2...4.0.0) - 2026-11-16

- docs(heat): add Heat autoscaling tutorial and README showcase ([a1ee0cf](https://github.com/call518/MCP-OpenStack-Ops/commit/a1ee0cf59264f68c93fce99b61ed861a3749e02e))
- docs(todo): track non-blocking tool calls for multi-user mode (on hold) ([a6e7a4f](https://github.com/call518/MCP-OpenStack-Ops/commit/a6e7a4fac3703f16e1e8fb175ae038dd86c2a674))
- Reapply "fix: report accepted async writes as accepted, not completed" ([e6239f4](https://github.com/call518/MCP-OpenStack-Ops/commit/e6239f42d046a4ca3f97e75e83198302807a939b))
- Revert "fix: report accepted async writes as accepted, not completed" ([fddb638](https://github.com/call518/MCP-OpenStack-Ops/commit/fddb638eb0c9d67d6c92d4c78826fcdfc353d11d))
- fix: report accepted async writes as accepted, not completed ([bed6cdc](https://github.com/call518/MCP-OpenStack-Ops/commit/bed6cdc5fbb52f973242e04738f45bfce1f6582d))

## [3.9.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.9.1...3.9.2) - 2026-11-15

- feat(barbican): add payload-free Barbican tools and Octavia TLS support ([9ffc449](https://github.com/call518/MCP-OpenStack-Ops/commit/9ffc449bae45b320b37ce1bf327696a4675c96d2))
- docs(heat): record 3.9.1 autoscaling check with nested templates in files ([e161831](https://github.com/call518/MCP-OpenStack-Ops/commit/e1618313df8bb0e3dc9fa3688b5ae025f07149e6))

## [3.9.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.9.0...3.9.1) - 2026-11-14

- feat(heat): pass files, environment and timeout; add update --existing and validate ([4125321](https://github.com/call518/MCP-OpenStack-Ops/commit/41253214ec722a2bd6f79cdcf57c1b9e0d7bc343))
- docs(todo): track #73 validation follow-ups and service status reporting ([3dcc6b2](https://github.com/call518/MCP-OpenStack-Ops/commit/3dcc6b2a8293a262e1951b2a031fb2abd6d84a34))

## [3.9.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.9...3.9.0) - 2026-11-14

- docs: record wrong-secret check and Keystone's 72-character limit ([01567e1](https://github.com/call518/MCP-OpenStack-Ops/commit/01567e1c4035011d320128c726ed0b00efc88654))
- docs: document Claude Desktop multi-user mode through mcp-remote ([fce5fec](https://github.com/call518/MCP-OpenStack-Ops/commit/fce5fec2f1e3d7babe0fe57d7b1fcb8f755fbdbe))

## [3.8.9](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.8...3.8.9) - 2026-11-14

- docs(cross-project): lead with the two ways to use cross-project reads ([6f9157f](https://github.com/call518/MCP-OpenStack-Ops/commit/6f9157fa7e2db34e531b80aaf35c3a7b85261589))
- chore(deps): bump dnspython from 2.9.0 to 2.9.2 ([98174d2](https://github.com/call518/MCP-OpenStack-Ops/commit/98174d26a102e0c7bd5780ca29464c8086ea0cd1))
- chore(deps): bump opentelemetry-api from 1.45.1 to 1.45.2 ([580fcfb](https://github.com/call518/MCP-OpenStack-Ops/commit/580fcfbec2d3fc763ac9025f23816c6c6a2b72f7))

## [3.8.8](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.7...3.8.8) - 2026-11-14

- docs: move cross-project reads into an advanced guide ([d18114a](https://github.com/call518/MCP-OpenStack-Ops/commit/d18114af351d4456605471ec7477b4ca8889de9c))
- docs(security): record setup B and C results with policy overrides ([2e8fa67](https://github.com/call518/MCP-OpenStack-Ops/commit/2e8fa67ea2f4bc181f04de2298b50e025be667a1))
- feat: add cross-project reads for images, Heat stacks and load balancers ([4dfd71f](https://github.com/call518/MCP-OpenStack-Ops/commit/4dfd71fb58d8fcf06607229abb4484145b4719e7))
- feat(storage,compute): add cross-project reads for backups and groups ([cc45211](https://github.com/call518/MCP-OpenStack-Ops/commit/cc45211befa2a1bbb2ecd50fddd14b800c5286dc))
- feat(network): add opt-in cross-project reads for Neutron list tools ([e9cd4ac](https://github.com/call518/MCP-OpenStack-Ops/commit/e9cd4ac16f42a6ceb022cbc5a2878a880ad43a17))
- feat(identity): return another project's details with all\_projects ([83b5d9a](https://github.com/call518/MCP-OpenStack-Ops/commit/83b5d9ac39b6c7fb4ac3cc0cc1b253545d348146))
- docs(security): record setup C findings for cross-project reads ([babe32b](https://github.com/call518/MCP-OpenStack-Ops/commit/babe32b97f98bd81b9cf0a7ea95a551b2fe6ac6e))
- docs(security): document cross-project read policy rules ([cb2ae87](https://github.com/call518/MCP-OpenStack-Ops/commit/cb2ae87e11836cfc93ebd4dd76e527c61f9bd90e))

## [3.8.7](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.6...3.8.7) - 2026-11-13

- Update filename of MCPB icon ([697af6c](https://github.com/call518/MCP-OpenStack-Ops/commit/697af6c11d99911a8b1534ca664f9a69aa308a58))

## [3.8.6](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.5...3.8.6) - 2026-11-13

- Update MCPB Display Name ([9229712](https://github.com/call518/MCP-OpenStack-Ops/commit/9229712fad7aaaeb5502ad7bc9a67d34a35c7c0a))
- feat(mcpb): add a bundle icon ([43fc484](https://github.com/call518/MCP-OpenStack-Ops/commit/43fc48463b94cdf7d3890f33ae31b157bdeb9f59))
- docs: add authentication support by client ([71fd708](https://github.com/call518/MCP-OpenStack-Ops/commit/71fd708cbfaeceacada0050001594c06330cf9ce))
- Update AGENTS.md ([54cb03a](https://github.com/call518/MCP-OpenStack-Ops/commit/54cb03a7ff6850abfffcf09b66e15e2c4773aa48))

## [3.8.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.4...3.8.5) - 2026-11-12

- feat!: replace prompt template with MCP server instructions ([5eb8c3b](https://github.com/call518/MCP-OpenStack-Ops/commit/5eb8c3bb2eb81a35a11513434457bc7d2fa1dc55))
- docs(todo): record open decision on Octavia amphorae in cross-project reads ([86ac7f6](https://github.com/call518/MCP-OpenStack-Ops/commit/86ac7f6c69e9cd75d4a21016793a866529a76755))

## [3.8.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.3...3.8.4) - 2026-11-12

- feat: add opt-in cross-project reads for list tools ([926c903](https://github.com/call518/MCP-OpenStack-Ops/commit/926c903f695a02b16869c3467f2ad68ffb7d5ade))
- docs(todo): track cross-project reads plan under issue #86 ([3882adc](https://github.com/call518/MCP-OpenStack-Ops/commit/3882adcc6b0ddfc1f64accb19f1b3540e16f9cd5))

## [3.8.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.2...3.8.3) - 2026-11-11

- fix(loadbalancer): read Octavia pool and monitor relations correctly ([a09cb98](https://github.com/call518/MCP-OpenStack-Ops/commit/a09cb981129b103ad4db7877097926e781b6f1ae))

## [3.8.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.1...3.8.2) - 2026-11-11

- docs(readme): split OpenWebUI Quick Start provider and MCP steps ([05dfd12](https://github.com/call518/MCP-OpenStack-Ops/commit/05dfd12347292038b42631e0e560141994d2338f))

## [3.8.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.8.0...3.8.1) - 2026-11-11

- docs(openwebui): require Chat Completions API type for Quick Start ([1073a1d](https://github.com/call518/MCP-OpenStack-Ops/commit/1073a1de94fa21932f0b74539a6a467a81d9cd9b))

## [3.8.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.9...3.8.0) - 2026-11-11

- build: pin Python support to 3.12 ([bcad6fa](https://github.com/call518/MCP-OpenStack-Ops/commit/bcad6fa72cdb80aef14e98c6c66447ea415d0688))

## [3.7.9](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.8...3.7.9) - 2026-11-11

- Update docker-compose.yml ([9a133f1](https://github.com/call518/MCP-OpenStack-Ops/commit/9a133f14c165e9f1bf1dde206dfd19206dc2228c))
- Update docker-compose.yml ([b7bb308](https://github.com/call518/MCP-OpenStack-Ops/commit/b7bb3081ca3889c5df85a87660b3a88677dad5c8))
- fix(openwebui): default reasoning effort to none for tool calling ([2e91eed](https://github.com/call518/MCP-OpenStack-Ops/commit/2e91eed600c0c96b0e026532e87e6bafec052a24))
- docs: track remaining issue #73 follow-up work ([80f96ce](https://github.com/call518/MCP-OpenStack-Ops/commit/80f96cea5134fe33522402cc9d0343cf2dec5e3f))

## [3.7.8](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.7...3.7.8) - 2026-11-10

- docs: record the multi-user and Docker checks on OpenStack 2026.1 ([5bb80bf](https://github.com/call518/MCP-OpenStack-Ops/commit/5bb80bfa85108237c3d17383ebb13c332ca37cbe))
- docs: record live checks on OpenStack 2026.1 ([a33e06a](https://github.com/call518/MCP-OpenStack-Ops/commit/a33e06a48cd69f1d9b99b34be2a31ddad10e1656))
- test(live check): fix the volume backup call and detect a missing Gnocchi ([8f7aaf0](https://github.com/call518/MCP-OpenStack-Ops/commit/8f7aaf011244a3638750845a0d203c78279c97f8))
- fix(gnocchi): name the missing metric service ([a6c3ec6](https://github.com/call518/MCP-OpenStack-Ops/commit/a6c3ec62d99dc96ca577d443ea44cf6db97373aa))

## [3.7.7](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.6...3.7.7) - 2026-11-10

- feat(network): add safe security group rule management ([c8d4f51](https://github.com/call518/MCP-OpenStack-Ops/commit/c8d4f5134ded3e9dfe8d5375755f5499b94bd712))
- docs(prompt): repair two corrupted headings in the prompt template ([e522451](https://github.com/call518/MCP-OpenStack-Ops/commit/e522451f39aa8410f51d178b523ac9ca2519d482))

## [3.7.6](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.5...3.7.6) - 2026-11-10

- fix: remove split leftovers and report instance boot source ([f528b03](https://github.com/call518/MCP-OpenStack-Ops/commit/f528b03532c8c5553a38d2e352359fd5018c70af))
- refactor(compute): remove an unreachable copy of the server-group code ([c95d561](https://github.com/call518/MCP-OpenStack-Ops/commit/c95d561e4bcfd28a9cf1a612b37bb88e2a233f05))
- docs: record the live boot-from-volume check for set\_instance ([8b4d39a](https://github.com/call518/MCP-OpenStack-Ops/commit/8b4d39a6b581227c095f140bd7e3197807e95346))
- feat(set\_instance): create instances that boot from a Cinder volume ([97b72e6](https://github.com/call518/MCP-OpenStack-Ops/commit/97b72e6ae164e9b7c355f5a2827733e8fef9bdc1))

## [3.7.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.4...3.7.5) - 2026-11-09

- docs: require English and Korean documents to stay in sync ([84c346d](https://github.com/call518/MCP-OpenStack-Ops/commit/84c346d541f315518e453b3b87c037afb57fe911))
- docs: add Korean translations with a language switcher ([111d1b3](https://github.com/call518/MCP-OpenStack-Ops/commit/111d1b3cc42d03f90c4923c9a59fc6feaa074ab6))
- docs: update repository instructions for the new documentation layout ([7f0bd18](https://github.com/call518/MCP-OpenStack-Ops/commit/7f0bd184f5cdc10c27211a6b6986726fcd35c9e9))
- docs: restructure README for first-time visitors and move details to docs/ ([3375ec0](https://github.com/call518/MCP-OpenStack-Ops/commit/3375ec0718097467a0a31658d6dddc3dfcbc95ee))

## [3.7.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.3...3.7.4) - 2026-11-09

- docs: document the lock-based images and the fastmcp 4 checks ([344fc38](https://github.com/call518/MCP-OpenStack-Ops/commit/344fc3847778a5163be72c76d3250a75b5c62e75))
- build(docker): install the server image from uv.lock and pin the mcpo proxy ([ac6130c](https://github.com/call518/MCP-OpenStack-Ops/commit/ac6130c9adac3f88b291770a01b43acc0e218311))
- build(deps): move to fastmcp 4.1.6 ([800d274](https://github.com/call518/MCP-OpenStack-Ops/commit/800d274dcbc4413a8d12721b8f40e2ab0037c2bf))
- fix: classify the mcp 2.x protocol rejection in multi-user diagnostics ([3be04b4](https://github.com/call518/MCP-OpenStack-Ops/commit/3be04b4d160091e6890a64e3ef8b603914b08105))

## [3.7.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.2...3.7.3) - 2026-11-09

- docs: update the CLI-to-tool mapping after merging PR #83 ([db991bc](https://github.com/call518/MCP-OpenStack-Ops/commit/db991bcb7367194df232dcf939d6af95a1bc03b6))
- build: lock openstacksdk 4.22.0 ([c2de34c](https://github.com/call518/MCP-OpenStack-Ops/commit/c2de34c287f9ad2c6dcb5ce769ba6acb280ef3cf))
- test: assert the specific error for an invalid floating IP pool range ([19f49fe](https://github.com/call518/MCP-OpenStack-Ops/commit/19f49fe327f1612111df376ef331a3bb33e0821f))
- docs: document OpenStack 2026.1 support and validation ([89ebb7d](https://github.com/call518/MCP-OpenStack-Ops/commit/89ebb7d67c0ebd567faad4538dc3c7a3bcfe2824))
- test: add a live validation script for the MCP tools ([e2d7060](https://github.com/call518/MCP-OpenStack-Ops/commit/e2d7060bd9feb17650329d794dae010b7ac17209))
- fix: support OpenStack 2026.1 and correct openstacksdk usage ([c08b6c0](https://github.com/call518/MCP-OpenStack-Ops/commit/c08b6c081958a8f0bbf441230ed149dff7dc9f05))

## [3.7.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.1...3.7.2) - 2026-11-09

- feat: show environment variable names in the desktop extension settings ([b763b98](https://github.com/call518/MCP-OpenStack-Ops/commit/b763b98272ae563f99cbd532f9ba26d86c47ee8c))

## [3.7.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.7.0...3.7.1) - 2026-11-09

- fix: let the desktop bundle install on newer Python releases ([d9d3d60](https://github.com/call518/MCP-OpenStack-Ops/commit/d9d3d603ec262a484b3493f18d95dfac7633229f))

## [3.7.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.9...3.7.0) - 2026-11-09

- feat: add Claude Desktop extension bundle and attach it to releases ([387c43f](https://github.com/call518/MCP-OpenStack-Ops/commit/387c43fd561af24f6a5f6dc1ea9cfc04cac72e9a))
- docs: rewrite Claude Desktop integration guide ([5b156f9](https://github.com/call518/MCP-OpenStack-Ops/commit/5b156f9abac88374d2a35453da4d6130b51926eb))

## [3.6.9](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.8...3.6.9) - 2026-11-09

- feat: add Gnocchi cross-resource aggregation tool ([f9e09f2](https://github.com/call518/MCP-OpenStack-Ops/commit/f9e09f23ab8e5d1e73821bc663e722c9d72d2217))
- feat: add read-only Gnocchi telemetry tools ([a5115d3](https://github.com/call518/MCP-OpenStack-Ops/commit/a5115d33cf46f5b36194a2911c4a5a9f44c9e92b))

## [3.6.8](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.7...3.6.8) - 2026-11-08

- chore: remove tracked test environment file ([d954eba](https://github.com/call518/MCP-OpenStack-Ops/commit/d954ebae74f582ec711d847afbdd385a51ed90df))
- docs: add OpenWebUI multi-user MCP configuration ([eb5b5b3](https://github.com/call518/MCP-OpenStack-Ops/commit/eb5b5b34535c840246e9d7d0bac32bea2b8c2be9))
- docs: add direct MCP setup for OpenWebUI ([d3e0c98](https://github.com/call518/MCP-OpenStack-Ops/commit/d3e0c981505a6e635e016ea40036cb920976e391))
- docs: clarify quickstart deployment requirements ([26b3ad6](https://github.com/call518/MCP-OpenStack-Ops/commit/26b3ad6019b37a20f5b3c70a4ded624d70756e42))

## [3.6.7](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.6...3.6.7) - 2026-11-04

- feat: allow insecure HTTP for multi-user testing ([96a47d4](https://github.com/call518/MCP-OpenStack-Ops/commit/96a47d45996ff17ea0053c5d8611b9763e31e118))

## [3.6.6](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.5...3.6.6) - 2026-11-04

- fix: align MCPO quickstart with OpenWebUI 0.13 ([aa90edf](https://github.com/call518/MCP-OpenStack-Ops/commit/aa90edf20556e98473f45fcad56ecfb922824736))
- fix: order release commits newest first ([6e2c5e4](https://github.com/call518/MCP-OpenStack-Ops/commit/6e2c5e41184aa1f4895963288a3a46b77d44dd69))

## [3.6.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.4...3.6.5) - 2026-11-04

- fix: layer multi-user authentication and repair quickstart ([7c18dcf](https://github.com/call518/MCP-OpenStack-Ops/commit/7c18dcfcf1005e365531a7cb0cf8673e016d5c10))
- fix: document multi-user environment configuration ([eb5b360](https://github.com/call518/MCP-OpenStack-Ops/commit/eb5b3605b13a17c3e04efdd6e9667b9ac788e76d))

## [3.6.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.3...3.6.4) - 2026-11-04

- fix: align MCP tool schemas with supported operations ([0c09c64](https://github.com/call518/MCP-OpenStack-Ops/commit/0c09c64f12fdfef77145e9dd301c0cf06fbee572))

## [3.6.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.2...3.6.3) - 2026-11-04

- fix: clarify server event completion details ([aae6646](https://github.com/call518/MCP-OpenStack-Ops/commit/aae664600a95833b9511c0df032b072cb88a29f6))
- fix: harden multi-user OpenStack operation handling ([a597404](https://github.com/call518/MCP-OpenStack-Ops/commit/a597404410f900bcf6da5433e2001e49d1997cc9))

## [3.6.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.1...3.6.2) - 2026-11-03

- fix: improve multi-user connection diagnostics and discovery handling ([a57b165](https://github.com/call518/MCP-OpenStack-Ops/commit/a57b1651705ff7fa6c9d49d9ab2ad05fab0b8631))

## [3.6.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.6.0...3.6.1) - 2026-11-02

- fix: stabilize multi-user OpenStack operations ([1853725](https://github.com/call518/MCP-OpenStack-Ops/commit/18537254bd84547d87f9638e0266139770af3896))

## [3.6.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.9...3.6.0) - 2026-10-30

- fix: repair OpenStack tools and document validation coverage ([6a36b6e](https://github.com/call518/MCP-OpenStack-Ops/commit/6a36b6e8c289970f7712125f51e792d77303cf52))
- docs: clarify test branch installation with uv ([9441331](https://github.com/call518/MCP-OpenStack-Ops/commit/94413310e653b9c088f239491cdf92edcf6e8431))
- chore: ignore Zone.Identifier files and remove image metadata ([c28063a](https://github.com/call518/MCP-OpenStack-Ops/commit/c28063abd39f062f0bff2c82bb7ec3abccd88cd3))
- feat: add experimental per-user OpenStack connections over HTTP ([2a44b10](https://github.com/call518/MCP-OpenStack-Ops/commit/2a44b10358bde64daabb3393fec8fb9945b48e69))

## [3.5.9](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.8...3.5.9) - 2026-10-29

- fix: correct floating IP allocation parameter mapping ([c6e58c7](https://github.com/call518/MCP-OpenStack-Ops/commit/c6e58c79ca70e79c3ca7d6bdea3cdf1bf4aa50df))
- feat: implement missing OpenStack tools and correct monitoring results ([69fd7fc](https://github.com/call518/MCP-OpenStack-Ops/commit/69fd7fc89655b1fd37b62e146225517e35097570))
- chore(deps): bump dnspython from 2.8.0 to 2.9.0 ([392026d](https://github.com/call518/MCP-OpenStack-Ops/commit/392026db4cebbed8e59699c7b04be0f4a12a7075))
- chore(deps): bump authlib from 1.6.12 to 1.9.1 ([f6116e5](https://github.com/call518/MCP-OpenStack-Ops/commit/f6116e5add832915b01d41f2bd479443bf8b063e))
- deps(deps): update openstacksdk requirement ([6e24fe8](https://github.com/call518/MCP-OpenStack-Ops/commit/6e24fe88f10da6e5df6399e6476227e81f8cd0eb))

## [3.5.8](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.7...3.5.8) - 2026-10-25

- chore(deps): bump fastmcp from 3.2.0 to 3.4.10 ([d48ed88](https://github.com/call518/MCP-OpenStack-Ops/commit/d48ed8810766426aa8ca895e4b9381af18f5a61d))
- chore(deps): bump certifi from 2026.1.4 to 2026.10.19 ([e4840be](https://github.com/call518/MCP-OpenStack-Ops/commit/e4840be82799af756ab9dd6444917e1addb50d99))
- chore(deps): bump opentelemetry-api from 1.39.1 to 1.45.1 ([daf1cb9](https://github.com/call518/MCP-OpenStack-Ops/commit/daf1cb921bb4e70b7e3b3ec6eaacdc92df2fb4a3))
- fix(deps): bump setuptools to 84.2.1 to address security alert ([886fd9f](https://github.com/call518/MCP-OpenStack-Ops/commit/886fd9fef56205247ced79c8e07bdc17392a15b8))
- chore(deps): bump filelock from 3.29.0 to 4.2.1 ([3d5f19a](https://github.com/call518/MCP-OpenStack-Ops/commit/3d5f19a19d0bd5084f74cfd998280a27dfd2a339))
- chore(deps): bump virtualenv from 21.7.13 to 21.14.13 ([81292b9](https://github.com/call518/MCP-OpenStack-Ops/commit/81292b944f378bc5e3736b6848217bb8477b2e06))
- docs: add MCPVault claimed badge to README ([de3009a](https://github.com/call518/MCP-OpenStack-Ops/commit/de3009a7018bf09f67fc7a9c596ad5120f54e4a8))

## [3.5.7](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.6...3.5.7) - 2026-10-24

- docs: remove PyPI publishing and GitHub Release details from README ([cf2349f](https://github.com/call518/MCP-OpenStack-Ops/commit/cf2349f49bdda7322083fcebde270dbb7f441672))

## [3.5.6](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.5...3.5.6) - 2026-10-24

- ci: publish GitHub Releases after package deployment ([41f8358](https://github.com/call518/MCP-OpenStack-Ops/commit/41f8358a600a2396e41e6d5b6e4326a6550ab2a0))
- fix(deps): align OpenStack SDK constraint in uv.lock ([768cd40](https://github.com/call518/MCP-OpenStack-Ops/commit/768cd40e87b0bfcf652e0ffb0b017dd125b1bf29))

## [3.5.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.4...3.5.5) - 2026-10-22

- chore(deps): bump mcp from 1.28.1 to 1.30.0 ([6eb02e4](https://github.com/call518/MCP-OpenStack-Ops/commit/6eb02e43bcd3d9d2dbc09cf18394c2850239787d))
- Fix project ID lookup for connections scoped by project name ([0a9d980](https://github.com/call518/MCP-OpenStack-Ops/commit/0a9d9808fdb6de32714de9da75ef146a0f7dd167))
- deps(deps): update openstacksdk requirement ([b1aaba9](https://github.com/call518/MCP-OpenStack-Ops/commit/b1aaba9f1d4edfbccc2b7bceb8c0b69cab8e1e17))

## [3.5.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.3...3.5.4) - 2026-10-09

- chore(deps): bump urllib3 from 2.7.0 to 2.8.0 ([738f812](https://github.com/call518/MCP-OpenStack-Ops/commit/738f812a127e88b7037c52dc8be92716e9a7cd94))
- chore(deps): bump virtualenv from 21.2.4 to 21.7.13 ([a98925a](https://github.com/call518/MCP-OpenStack-Ops/commit/a98925ae64457afdf59bbf0a6cba833a661b482a))
- chore(deps): bump pyjwt from 2.13.0 to 2.15.0 ([1c89493](https://github.com/call518/MCP-OpenStack-Ops/commit/1c89493b368f7e1afcb07f00fa896982d93117f6))
- chore(deps): bump anyio from 4.12.1 to 4.14.2 ([3b7e39c](https://github.com/call518/MCP-OpenStack-Ops/commit/3b7e39c227773769732fb3dab629a16b26702d27))
- Fix DeepWiki Badge Image ([17163d4](https://github.com/call518/MCP-OpenStack-Ops/commit/17163d457d4e9595538580784bddf9cbaf54e879))

## [3.5.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.2...3.5.3) - 2026-09-14

- deps: update setuptools lockfile ([5891bed](https://github.com/call518/MCP-OpenStack-Ops/commit/5891bedbc1dc95e0a7e2f897d329c6da15b8be94))
- deps(deps): update openstacksdk requirement ([8eed077](https://github.com/call518/MCP-OpenStack-Ops/commit/8eed0777078b545bb7fe946eaacd9e12a2c830fc))
- chore(deps): bump cryptography from 48.0.1 to 50.0.0 ([c8da4f0](https://github.com/call518/MCP-OpenStack-Ops/commit/c8da4f092ae2d3099359e2782743330942686b4c))
- ci(deps): bump actions/setup-python from 6 to 7 ([d5f8bdd](https://github.com/call518/MCP-OpenStack-Ops/commit/d5f8bddeb2d1d0d526140dba2935aa442e0aca9d))
- chore(deps): bump mcp from 1.26.0 to 1.28.1 ([08bfbaa](https://github.com/call518/MCP-OpenStack-Ops/commit/08bfbaa5881494015c78cdd213c246bebecd6e10))

## [3.5.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.1...3.5.2) - 2026-07-04

- deps(deps): update openstacksdk requirement ([30f9305](https://github.com/call518/MCP-OpenStack-Ops/commit/30f93057ef538db7ed3f56035a394849eee5985c))
- ci(deps): bump actions/checkout from 6 to 7 ([f3c0f14](https://github.com/call518/MCP-OpenStack-Ops/commit/f3c0f14b37b67337c200e62873bab6d8e4a05803))
- Bump pydantic-settings from 2.12.0 to 2.14.2 ([a460e32](https://github.com/call518/MCP-OpenStack-Ops/commit/a460e32527bacd18a90bd6bc25195f354248d05e))
- Bump cryptography from 46.0.7 to 48.0.1 ([3b1bb94](https://github.com/call518/MCP-OpenStack-Ops/commit/3b1bb9476cb1ae8dca45b9a161acdc683c8facac))
- Bump starlette from 0.52.1 to 1.3.1 ([f2d1035](https://github.com/call518/MCP-OpenStack-Ops/commit/f2d1035c27d765d0df0610a4065ec778b8d65f8b))
- Bump python-multipart from 0.0.26 to 0.0.31 ([61b6064](https://github.com/call518/MCP-OpenStack-Ops/commit/61b6064f2dccb74bf195679435b9bc5fe0c0b67c))
- Bump pyjwt from 2.12.0 to 2.13.0 ([d174b7c](https://github.com/call518/MCP-OpenStack-Ops/commit/d174b7cfdb57daa10ee660331ae9d2f4d14b6a4d))
- Bump idna from 3.11 to 3.15 ([f4deac6](https://github.com/call518/MCP-OpenStack-Ops/commit/f4deac6cec428f8de41cce6987efcf0b62a7ce87))
- Bump authlib from 1.6.11 to 1.6.12 ([64308e5](https://github.com/call518/MCP-OpenStack-Ops/commit/64308e537fc3d64a9d98e5ad2db8c3cfcd5f5c41))
- Bump urllib3 from 2.6.3 to 2.7.0 ([8aeb461](https://github.com/call518/MCP-OpenStack-Ops/commit/8aeb4611abbc2c4972be29460973ef464b02e688))

## [3.5.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.5.0...3.5.1) - 2026-04-30

- refactor: update versioning scheme comments in pyproject.toml ([d06c11a](https://github.com/call518/MCP-OpenStack-Ops/commit/d06c11a786dfe5dd91329d539f6a11685aa2b8f5))
- docs: remove smithery badge from README.md ([63defbc](https://github.com/call518/MCP-OpenStack-Ops/commit/63defbc18d80e0f4a58f9f082a8d84560d21a505))
- deps: add pre-commit and update dependencies in pyproject.toml and uv.lock ([1674d9a](https://github.com/call518/MCP-OpenStack-Ops/commit/1674d9a1d05f810c06758cbe30994b7e51bc3f37))

## [3.5.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.9...3.5.0) - 2026-04-25

- refactor: update PyPI publish workflow and project dependencies ([3971600](https://github.com/call518/MCP-OpenStack-Ops/commit/3971600d84b968bd47198b4e54e29d07cf807270))

## [3.4.9](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.8...3.4.9) - 2026-04-23

- Bump python-dotenv from 1.2.1 to 1.2.2 ([4f9aa9e](https://github.com/call518/MCP-OpenStack-Ops/commit/4f9aa9e7862df4c2bcfb35a47de07108522341b1))

## [3.4.8](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.7...3.4.8) - 2026-04-20

- deps(deps): update openstacksdk requirement ([1cbd54d](https://github.com/call518/MCP-OpenStack-Ops/commit/1cbd54d693405ccf7303aaf24c1cf0bb4b1d2b00))

## [3.4.7](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.6...3.4.7) - 2026-04-17

- Bump authlib from 1.6.9 to 1.6.11 ([adc50f4](https://github.com/call518/MCP-OpenStack-Ops/commit/adc50f417adeb21a770c9622463c53a508ea2a1e))
- Bump python-multipart from 0.0.22 to 0.0.26 ([d02447a](https://github.com/call518/MCP-OpenStack-Ops/commit/d02447a660dc1727984f5e0d8af07384e894811f))

## [3.4.6](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.5...3.4.6) - 2026-04-14

- Bump pytest from 9.0.2 to 9.0.3 ([1d04e3f](https://github.com/call518/MCP-OpenStack-Ops/commit/1d04e3fd61232d9de48179ca8d8b5d6399859ada))
- Bump cryptography from 46.0.5 to 46.0.7 ([923d67f](https://github.com/call518/MCP-OpenStack-Ops/commit/923d67f85305ba7dc6b37de00452f5a20f8f44cb))
- Bump fastmcp from 2.14.4 to 3.2.0 ([ef00e57](https://github.com/call518/MCP-OpenStack-Ops/commit/ef00e57b883308ba91e47a24bff47f2daca3cd16))
- Bump pygments from 2.19.2 to 2.20.0 ([95f644e](https://github.com/call518/MCP-OpenStack-Ops/commit/95f644e13a2f2c11183e7da2e84cb043cdb65a0d))
- Bump requests from 2.32.5 to 2.33.0 ([3dfb9d3](https://github.com/call518/MCP-OpenStack-Ops/commit/3dfb9d33f116ae62d0e3ffed94f2c38b09f63646))

## [3.4.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.4...3.4.5) - 2026-03-18

- Bump authlib from 1.6.7 to 1.6.9 ([04f8278](https://github.com/call518/MCP-OpenStack-Ops/commit/04f8278eaa2ce5524b0e0047e09aad5cb870973a))

## [3.4.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.3...3.4.4) - 2026-03-15

- Bump pyjwt from 2.10.1 to 2.12.0 ([19d138d](https://github.com/call518/MCP-OpenStack-Ops/commit/19d138df6e70972fc7555cbd02e79e6b1bd00d50))

## [3.4.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.2...3.4.3) - 2026-03-09

- ci(deps): bump actions/upload-artifact from 6 to 7 ([4fee911](https://github.com/call518/MCP-OpenStack-Ops/commit/4fee9115096ef9f4a0dd6ce8b8b4dad372b9292c))
- ci(deps): bump actions/download-artifact from 7 to 8 ([b128364](https://github.com/call518/MCP-OpenStack-Ops/commit/b128364360719bd7250f7a24e1e1e28c63676c31))
- Bump authlib from 1.6.6 to 1.6.7 ([51aa360](https://github.com/call518/MCP-OpenStack-Ops/commit/51aa360c42f92e8602daf6c6508522a73ba94b1b))
- chore(.gitignore): add entry to ignore swap files (\*.swp) ([40817af](https://github.com/call518/MCP-OpenStack-Ops/commit/40817af71afbb0fde5db905edd989ed43b60319c))

## [3.4.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.1...3.4.2) - 2026-02-25

- refactor(auth): streamline authentication setup and improve CLI argument handling in mcp\_main.py ([33458b1](https://github.com/call518/MCP-OpenStack-Ops/commit/33458b1190111d11767d6039a7993d92a3dbe76e))

## [3.4.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.4.0...3.4.1) - 2026-02-23

- deps(deps): update openstacksdk requirement ([afbff53](https://github.com/call518/MCP-OpenStack-Ops/commit/afbff530ac4f30539eee32e3ec59b83206c61317))

## [3.4.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.9...3.4.0) - 2026-02-12

- Add pre-commit configuration for gitleaks to enhance security checks ([37adf51](https://github.com/call518/MCP-OpenStack-Ops/commit/37adf5123fcf5dbbd540d501f8867ae4b1fc7fac))

## [3.3.9](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.8...3.3.9) - 2026-02-12

- Bump cryptography from 46.0.3 to 46.0.5 ([37e0520](https://github.com/call518/MCP-OpenStack-Ops/commit/37e052039fc3388276b5a0e6f3656171e1ed5263))

## [3.3.8](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.7...3.3.8) - 2026-01-27

- Update OpenWebUI image version in docker-compose.yml and add configuration note in README.md ([aea3435](https://github.com/call518/MCP-OpenStack-Ops/commit/aea3435806ed6152d9f1f817cd9757058d0c98cc))
- Fix missing newline at end of file in build-mcp-server-docker-image.sh ([d14d8dd](https://github.com/call518/MCP-OpenStack-Ops/commit/d14d8dd038fb3a49a056811a0d0789ca46bf824b))

## [3.3.7](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.6...3.3.7) - 2026-01-27

- Enhance Docker push script output for clarity in build-mcp-server-docker-image.sh and build-mcpo-server-docker-image.sh ([56415f0](https://github.com/call518/MCP-OpenStack-Ops/commit/56415f04b7e1278c9c3ceb780cebde82fe908c4d))

## [3.3.6](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.5...3.3.6) - 2026-01-27

- Refactor code structure for improved readability and maintainability ([8287e15](https://github.com/call518/MCP-OpenStack-Ops/commit/8287e159bf0ec041b16a5c133015963e60a94c7e))

## [3.3.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.4...3.3.5) - 2026-01-27

- Bump python-multipart from 0.0.20 to 0.0.22 ([64dafd4](https://github.com/call518/MCP-OpenStack-Ops/commit/64dafd407f5391a1c90ef7db38343d6e8bd97a51))
- Bump fastmcp from 2.12.3 to 2.14.0 ([eb6cef2](https://github.com/call518/MCP-OpenStack-Ops/commit/eb6cef233d6c5d4180761963f55b50db54feef67))
- Bump werkzeug from 3.1.1 to 3.1.5 ([4939a20](https://github.com/call518/MCP-OpenStack-Ops/commit/4939a20401278f657626c7b98853b1770329de81))
- Bump urllib3 from 2.5.0 to 2.6.3 ([eaeea4b](https://github.com/call518/MCP-OpenStack-Ops/commit/eaeea4bb492cb46f8e661cc8e7e18df03f071bd6))
- Bump starlette from 0.48.0 to 0.49.1 ([c925cf5](https://github.com/call518/MCP-OpenStack-Ops/commit/c925cf5babe966c62d9476d6f8c6d0d37658b179))
- Bump mcp from 1.14.1 to 1.23.0 ([b424705](https://github.com/call518/MCP-OpenStack-Ops/commit/b424705bafde1397eadf08c5f2edd7780a169cd9))
- Bump authlib from 1.6.4 to 1.6.6 ([3ff539c](https://github.com/call518/MCP-OpenStack-Ops/commit/3ff539c6d419243a55e814cfcedd497f90a6d6e8))
- Additional Update/Fix for openstacksdk\>=4.1.0,\<=4.9.0 (PR-#10) ([ed9e5f6](https://github.com/call518/MCP-OpenStack-Ops/commit/ed9e5f6b8618821777be48bdef76fce285c9f463))
- deps(deps): update openstacksdk requirement ([74fb835](https://github.com/call518/MCP-OpenStack-Ops/commit/74fb835593d02f894a33822b5647348a58233876))

## [3.3.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.3...3.3.4) - 2025-12-22

- docs: add OpenStackSDK version customization instructions for older releases in README.md ([c6972e4](https://github.com/call518/MCP-OpenStack-Ops/commit/c6972e44fb6626578e77647b85a52cad3c0f4309))
- docs: add guide for setting up OpenStack multinode cluster in README.md ([bcd7c2f](https://github.com/call518/MCP-OpenStack-Ops/commit/bcd7c2fbc2f1f463fdf30c0a42e5c38bb953d3b0))
- GitHub ISSUE #7 - feat: add OpenStack connection protocol and SSL configuration support ([db51abb](https://github.com/call518/MCP-OpenStack-Ops/commit/db51abb80e250219aa6ae656f2ad404296ac6b9d))

## [3.3.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.2...3.3.3) - 2025-12-16

- ci(deps): bump actions/download-artifact from 6 to 7 ([8a8b994](https://github.com/call518/MCP-OpenStack-Ops/commit/8a8b994d6950a9602fb41bbedf192a849af6f431))
- ci(deps): bump actions/upload-artifact from 5 to 6 ([f0a503e](https://github.com/call518/MCP-OpenStack-Ops/commit/f0a503e649e7e2e2e567cba1c78ba19fbf77a877))
- ci(deps): bump actions/checkout from 5 to 6 ([d24b10f](https://github.com/call518/MCP-OpenStack-Ops/commit/d24b10f3e412794766767c88687d9e0d4af3358d))
- deps(deps): update openstacksdk requirement ([e44b785](https://github.com/call518/MCP-OpenStack-Ops/commit/e44b785171ae554e6b859791b3639732104bfcc0))
- Add Buy Me a Coffee funding option ([bfcb806](https://github.com/call518/MCP-OpenStack-Ops/commit/bfcb806bc639901fae210c4c9fa72707f6f3777b))

## [3.3.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.1...3.3.2) - 2025-10-27

- ci(deps): bump actions/download-artifact from 5 to 6 ([6a6321f](https://github.com/call518/MCP-OpenStack-Ops/commit/6a6321f6fa9598ac63f1226ecc93756ecc2de55c))
- ci(deps): bump actions/upload-artifact from 4 to 5 ([aa8bd65](https://github.com/call518/MCP-OpenStack-Ops/commit/aa8bd6577163995532609ee7e1f38f2c1b232c42))

## [3.3.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.3.0...3.3.1) - 2025-10-05

- Update .env.template ([bb42cf4](https://github.com/call518/MCP-OpenStack-Ops/commit/bb42cf442d96609bccf00963460b589e44e40ef7))

## [3.3.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.2.3...3.3.0) - 2025-10-04

- Update Name of MCP-Server ([1acd4f6](https://github.com/call518/MCP-OpenStack-Ops/commit/1acd4f6c18dcab5ac29a857d670e37e30a73abcb))

## [3.2.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.2.2...3.2.3) - 2025-10-04

- OpenWebUI 도커이미지 버전 고정 :  main -\> 0.6.22 ([3c69873](https://github.com/call518/MCP-OpenStack-Ops/commit/3c69873b9d61d901fd19df7a44fe02e9d28b9a50))
- Update README.md - Adding Custom Tools ([3a51edd](https://github.com/call518/MCP-OpenStack-Ops/commit/3a51edd2e300c03a49215bb384fa57bbe9e9f2cb))
- Update Badges ([bc14013](https://github.com/call518/MCP-OpenStack-Ops/commit/bc14013e00f6f1d465ba0e8cb967b5fb1a829419))
- Add PyPi Badges ([c49bf29](https://github.com/call518/MCP-OpenStack-Ops/commit/c49bf291fc22c847eece5208afcd72323e5b4b0c))

## [3.2.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.2.1...3.2.2) - 2025-09-24

- Update README.md - Features ([7575b24](https://github.com/call518/MCP-OpenStack-Ops/commit/7575b242b5e653fe335ea4bd0d9197fa174b4114))

## [3.2.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.2.0...3.2.1) - 2025-09-24

- Remove Smithery.ai ([ebf4660](https://github.com/call518/MCP-OpenStack-Ops/commit/ebf4660eefbc334cc0201b40f039d9f0bd596a5c))

## [3.2.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.7...3.2.0) - 2025-09-24

- MCP Tools 파일 분할 및 간소화 - mcp\_main.py 파일에 포함된 tool 함수들을 다수의 tools/\*.py 개별 파일로 이동 및 정리 ([3f77935](https://github.com/call518/MCP-OpenStack-Ops/commit/3f7793521362cdcb5298b6cbbcf626cb142defae))

## [3.1.7](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.6...3.1.7) - 2025-09-24

- Update smithery.yaml ([cd8b6a5](https://github.com/call518/MCP-OpenStack-Ops/commit/cd8b6a53b0da8ca33311b7f4054b60522bfe0367))

## [3.1.6](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.5...3.1.6) - 2025-09-24

- Smithery.ai 배치 추가 ([27cc9eb](https://github.com/call518/MCP-OpenStack-Ops/commit/27cc9eb67a3de67a30688fcbbef26e487bad44b7))

## [3.1.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.4...3.1.5) - 2025-09-24

- Update README.md ([b1b4560](https://github.com/call518/MCP-OpenStack-Ops/commit/b1b4560de7d0958eff3d1929aaa456cc015c39d2))

## [3.1.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.3...3.1.4) - 2025-09-24

- Smithery.ai 배포 로직 주차 완료 ([0953856](https://github.com/call518/MCP-OpenStack-Ops/commit/0953856607d855230dabc1cf6a6664beb2fc6307))
- Testing Smithery.ai ([0879413](https://github.com/call518/MCP-OpenStack-Ops/commit/087941395aaea50876fc46d2dfa4c83e482355cc))
- Update uv.lock ([6e70db6](https://github.com/call518/MCP-OpenStack-Ops/commit/6e70db6c2231a72f682b6946f620df19551b9877))
- Testing Smithery.ai ([8075800](https://github.com/call518/MCP-OpenStack-Ops/commit/8075800aaa29acf80bdc9eb272c4e9fd59cd6803))
- Update uv.lock ([655b977](https://github.com/call518/MCP-OpenStack-Ops/commit/655b977c748c1f32c9f5e3fa10d4e8c8fe2831a0))
- Update Dockerfile ([8c95777](https://github.com/call518/MCP-OpenStack-Ops/commit/8c957773a3dd60ad3a121d637646da0e2be25ff3))
- Testing Smithery.ai ([8858a27](https://github.com/call518/MCP-OpenStack-Ops/commit/8858a272a9077fc0225939b056f63520dd5b22dc))
- Testing Smithery.ai ([535091b](https://github.com/call518/MCP-OpenStack-Ops/commit/535091bd98d0eb605ea91a32d496e961a73355f4))
- Testing Smithery.ai ([931f825](https://github.com/call518/MCP-OpenStack-Ops/commit/931f825dcc75c64d5241970ad76e615d66ef184d))

## [3.1.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.2...3.1.3) - 2025-09-24

- 기본 런타임 Python 버전  업그레이드 : 3.11 -\> 3.12 : uv.lock 업데이트 ([8cde261](https://github.com/call518/MCP-OpenStack-Ops/commit/8cde261dee5b6bdc31832cc427b5a5a9f1a27f94))

## [3.1.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.1...3.1.2) - 2025-09-24


## [3.1.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.1.0...3.1.1) - 2025-09-24

- 기본 런타임 Python 버전  업그레이드 : 3.11 -\> 3.12 ([ac032c1](https://github.com/call518/MCP-OpenStack-Ops/commit/ac032c14866b01abb096c3e114ecb4313cf706c3))

## [3.1.0](https://github.com/call518/MCP-OpenStack-Ops/compare/3.0.5...3.1.0) - 2025-09-22

- 변경/조작 오퍼레이션 도구/함수들에 대해 벌크 작업 시스템 구현 및  버그 수정 ([9d1324e](https://github.com/call518/MCP-OpenStack-Ops/commit/9d1324e0176c48cbe8ed7967f21a630bcd2b63e8))

## [3.0.5](https://github.com/call518/MCP-OpenStack-Ops/compare/3.0.4...3.0.5) - 2025-09-22

- promt\_template.md 문법 에러 수정 ([2afbc61](https://github.com/call518/MCP-OpenStack-Ops/commit/2afbc61b5c5b9fde0a265e250a59f360eb9b6468))

## [3.0.4](https://github.com/call518/MCP-OpenStack-Ops/compare/3.0.3...3.0.4) - 2025-09-22

- 주요 set\_\* 도구들 기능 개선/확장 - 대상 필터링 및 다수 대상 벌크 작업 지원 기능 개선 ([d7aa2b0](https://github.com/call518/MCP-OpenStack-Ops/commit/d7aa2b066aaa4671afdfd3daecc96e43b8bca3ac))

## [3.0.3](https://github.com/call518/MCP-OpenStack-Ops/compare/3.0.2...3.0.3) - 2025-09-22

- 비동기 처리 오퍼레이션 응답 결과 강화 및 create\_\* 도구명 set\_\*으로 변경 ([b044a94](https://github.com/call518/MCP-OpenStack-Ops/commit/b044a94afea0d4afc1f6b04da551b0afd709fb75))

## [3.0.2](https://github.com/call518/MCP-OpenStack-Ops/compare/3.0.1...3.0.2) - 2025-09-22

- deps(deps): update openstacksdk requirement ([1216f70](https://github.com/call518/MCP-OpenStack-Ops/commit/1216f703bbe30591bb5630c0b4d798e200e7e538))

## [3.0.1](https://github.com/call518/MCP-OpenStack-Ops/compare/3.0.0...3.0.1) - 2025-09-21


## [3.0.0](https://github.com/call518/MCP-OpenStack-Ops/compare/2.0.4...3.0.0) - 2025-09-21

- 마이너 버그 수정/보완 ([aa62f20](https://github.com/call518/MCP-OpenStack-Ops/commit/aa62f20b7b9fe48b74fa0130aa658e2bcd8f5a2c))
- 요건 부족에 의한 도구 실패시 피드백 강화 ([80195ab](https://github.com/call518/MCP-OpenStack-Ops/commit/80195abf035c0fb8b7e5d50c18574d77db10b3ed))
- Project Scpoe로 격리/보안 강화 및 Example Queries 내용 prompt\_template.md에 추가 ([33ab1ec](https://github.com/call518/MCP-OpenStack-Ops/commit/33ab1ec75c98f4011e270fec3532a698256acfb7))
- 동작 Scope를 Project로 축소 및 함수/도구 전체 개선/간소화 ([7afd7d5](https://github.com/call518/MCP-OpenStack-Ops/commit/7afd7d524d21b4dbaecd27f19ebf27970f0dfc0e))

## [2.0.4](https://github.com/call518/MCP-OpenStack-Ops/compare/2.0.3...2.0.4) - 2025-09-20

- cluster\_status() 정보 강화 ([4bdb73f](https://github.com/call518/MCP-OpenStack-Ops/commit/4bdb73fae1712c631f248e85b35ff038e34a4353))

## [2.0.3](https://github.com/call518/MCP-OpenStack-Ops/compare/2.0.2...2.0.3) - 2025-09-20

- 하이퍼바이져 정보 추출 오류 수정 및 clsuter\_status() 결과 정보 강화 ([cac4608](https://github.com/call518/MCP-OpenStack-Ops/commit/cac46087b0ac0a8b02c668cf60a06290494e4f0b))

## [2.0.2](https://github.com/call518/MCP-OpenStack-Ops/compare/2.0.1...2.0.2) - 2025-09-19

- 'openstack floating \*' CLI 기능 모두 구현 ([d1331bc](https://github.com/call518/MCP-OpenStack-Ops/commit/d1331bc5116c5896fc61147c1297fa35444a8ac9))

## [2.0.1](https://github.com/call518/MCP-OpenStack-Ops/compare/2.0.0...2.0.1) - 2025-09-19

- 'openstack server \*' CLI 기능등 tool로 대거 추가 구현 및 tool별 parameter 누락 버그 수정. ([294486d](https://github.com/call518/MCP-OpenStack-Ops/commit/294486dd0e86d48284fbefcb7c3f312c40890a96))

## [2.0.0](https://github.com/call518/MCP-OpenStack-Ops/compare/1.4.1...2.0.0) - 2025-09-19

- 거대 functions.py를 세부 기능별 \*.py 파일로 분할 ([1c4c4db](https://github.com/call518/MCP-OpenStack-Ops/commit/1c4c4db8e25b5de30a08ffaf124592deec91d230))

## [1.4.1](https://github.com/call518/MCP-OpenStack-Ops/compare/1.4.0...1.4.1) - 2025-09-19

- Octavia(Loadbalancer) 누락 CLI 기능들 MCP Tool로 추가 구현 완료 (openstack sdk에서 미지원 3개 제외) ([bed228b](https://github.com/call518/MCP-OpenStack-Ops/commit/bed228b272647d7c58cc4d2a6dd6a1cf84993476))

## [1.4.0](https://github.com/call518/MCP-OpenStack-Ops/compare/1.3.3...1.4.0) - 2025-09-19

- OpenStack Loadbalancer(Octavia)  MCP 도구 추가 및 ALLOW\_MODIFY\_OPERATIONS=false 제어 불가 BUG 해결/수정 완료 ([d91b782](https://github.com/call518/MCP-OpenStack-Ops/commit/d91b782e3f94911b4d10ec1f1899147d09158cab))
- Update README.md - DeepWiki ([20eaaed](https://github.com/call518/MCP-OpenStack-Ops/commit/20eaaedff7894df163ea24a42c3c381cf2427aaf))
- Update README.md - DeepWiki ([b78651c](https://github.com/call518/MCP-OpenStack-Ops/commit/b78651cfcf6d40ec3266bb8a6353caeb747de65a))
- Update README.md ([94febb1](https://github.com/call518/MCP-OpenStack-Ops/commit/94febb1662dfc9bacc6309f837f5bb0d31bcc26a))
- Update README.md ([4788d57](https://github.com/call518/MCP-OpenStack-Ops/commit/4788d57d712c65d02bb2eb9d7e86d58b1592aa6e))
- Update README.md - Add MCP-Workflow-of-Quickstart-Tutorial.png ([a371a17](https://github.com/call518/MCP-OpenStack-Ops/commit/a371a1793582773fe35375cd0d6ef6823e785fec))
- Update README.md ([42869cd](https://github.com/call518/MCP-OpenStack-Ops/commit/42869cd91a3a9b152bf63dd6729c12bb07205c49))
- Update README.md ([7edec5e](https://github.com/call518/MCP-OpenStack-Ops/commit/7edec5e16c3252edfe9773a275025d5bae7260db))
- Update README.md ([e76fa69](https://github.com/call518/MCP-OpenStack-Ops/commit/e76fa690d466621cd031284f8441529ed66fddab))
- Add LICENSE file ([5977484](https://github.com/call518/MCP-OpenStack-Ops/commit/5977484e6a7b08e08e2591d27b28e92cac6f94bc))

## [1.3.3](https://github.com/call518/MCP-OpenStack-Ops/compare/1.3.2...1.3.3) - 2025-09-18

- Update README.md ([a2607f8](https://github.com/call518/MCP-OpenStack-Ops/commit/a2607f874dedb5e3178099949fed0c593b91f558))

## [1.3.2](https://github.com/call518/MCP-OpenStack-Ops/compare/1.3.1...1.3.2) - 2025-09-18

- Update .env.template ([2aa011f](https://github.com/call518/MCP-OpenStack-Ops/commit/2aa011fd01dbe68357461b94023edfb0bbe3dc91))
- Update README.md ([aac6cf4](https://github.com/call518/MCP-OpenStack-Ops/commit/aac6cf4b14adf793f9db128915011753c5a688b6))
- Update README.md - Add Claude Desktop Screenshot ([00453ad](https://github.com/call518/MCP-OpenStack-Ops/commit/00453ad552ad9a56cbbc5b816a41401b036ba0d3))
- Update README.md ([844fa20](https://github.com/call518/MCP-OpenStack-Ops/commit/844fa2046e11852e5a40120e615e2aa08c27c25f))
- Update README.md ([c82c8af](https://github.com/call518/MCP-OpenStack-Ops/commit/c82c8afbd1d1abd16dfb1525f7faf7b04ec2c721))
- Update README.md - ALLOW\_MODIFY\_OPERATIONS 옵션으로 조작 액션에 대한 허용/차단 기능 설명 추가 ([b5bb4f5](https://github.com/call518/MCP-OpenStack-Ops/commit/b5bb4f5101d53a85a40a8bff5ff1123e48d2d5b8))

## [1.3.1](https://github.com/call518/MCP-OpenStack-Ops/compare/1.3.0...1.3.1) - 2025-09-17

- Update docker-compose - Add healthcheck ([e206447](https://github.com/call518/MCP-OpenStack-Ops/commit/e206447605cc4645c15c0e21615c8145fb1fb610))

## [1.3.0](https://github.com/call518/MCP-OpenStack-Ops/compare/1.2.0...1.3.0) - 2025-09-17

- OpenStack CLI 전체 기능 들을  신규 혹은 기존 tool 들로 추가 구현 완료 ([c4ea3b3](https://github.com/call518/MCP-OpenStack-Ops/commit/c4ea3b368890481a5a7f091f505647a118dff695))

## [1.2.0](https://github.com/call518/MCP-OpenStack-Ops/compare/1.1.3...1.2.0) - 2025-09-17

- openstack CLI 기능들 tool로 추가 ([ee11e0f](https://github.com/call518/MCP-OpenStack-Ops/commit/ee11e0f843d9ae955fe73042310b3968565dbefb))

## [1.1.3](https://github.com/call518/MCP-OpenStack-Ops/compare/1.1.2...1.1.3) - 2025-09-17

- Quota 실행시 project\_name 필수 버그 수정 및 README.md 와 prompt\_template.md 현행화 ([5564af8](https://github.com/call518/MCP-OpenStack-Ops/commit/5564af8591f56cd5d7e91fb862eab63476c9d1e1))
- project 관련 도구 추가 및 도구 이름 manage\_\* 을 set\_\* 형태로 변경 ([48732d2](https://github.com/call518/MCP-OpenStack-Ops/commit/48732d2dc1bc56c083a95eb5e0a9cbb46806c7bc))
- Quota 도구 추가 ([44b34c4](https://github.com/call518/MCP-OpenStack-Ops/commit/44b34c4cf5061118e1f17961fe64e59612e94f18))
- usgae 조회 도구 추가 ([3a1ba20](https://github.com/call518/MCP-OpenStack-Ops/commit/3a1ba205d576771f5f31a5ab0ffeb17c90bc104d))

## [1.1.2](https://github.com/call518/MCP-OpenStack-Ops/compare/1.1.1...1.1.2) - 2025-09-17

- Glance 이미지 통계 기능 고부하로 제거 ([9565d4a](https://github.com/call518/MCP-OpenStack-Ops/commit/9565d4af2841a527e72c3f46f1b3dc1eac647e13))

## [1.1.1](https://github.com/call518/MCP-OpenStack-Ops/compare/1.1.0...1.1.1) - 2025-09-17

- heat 개선 내역 README 반영 ([366d039](https://github.com/call518/MCP-OpenStack-Ops/commit/366d0399b01cf6748b108d6bccefb409a11e3e00))

## [1.1.0](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.9...1.1.0) - 2025-09-17

- OpenStack 상태 변경 작업 허용/차단 기능 관련 보완 - README.md 설명 추가 및 프롬프트템플릿에도 내용 반영 ([8d7f768](https://github.com/call518/MCP-OpenStack-Ops/commit/8d7f7682c34737635582e833e5be0410ca181af6))

## [1.0.9](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.8...1.0.9) - 2025-09-17

- OpenStack 상태 변경 작업 허용/차단 기능 추가 완료. ALLOW\_MODIFY\_OPERATIONS=true/false ([1c1a455](https://github.com/call518/MCP-OpenStack-Ops/commit/1c1a455796b79395d2185a4880da5f10c8aa5652))
- OpenStack 상태 변경 작업 허용/차단 기능 추가 진행중... ([ff1af8a](https://github.com/call518/MCP-OpenStack-Ops/commit/ff1af8aed9de7901589838600049a34a724fbb38))

## [1.0.8](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.7...1.0.8) - 2025-09-17

- Auth 서비스를 시작해서 각종 API서비스 접속 정보를 .env 파일에서 변수로 조절 가능하게 변경 ([3bf2949](https://github.com/call518/MCP-OpenStack-Ops/commit/3bf294990bbbecb086dbd54bb9110da319bbecf5))

## [1.0.7](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.6...1.0.7) - 2025-09-17

- get\_cluster\_status 함수 최적화 (유사 기능의 다른 함수의 재사용으로 부분 기능 대체) ([1b525f4](https://github.com/call518/MCP-OpenStack-Ops/commit/1b525f46f93d91c174fb9ab8c8e1310f8c41dcf1))

## [1.0.6](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.5...1.0.6) - 2025-09-17

- clsuter\_status 도구 고도화 ([7d3516b](https://github.com/call518/MCP-OpenStack-Ops/commit/7d3516b8510092b5bec00ae225e28cbd158ce328))

## [1.0.5](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.4...1.0.5) - 2025-09-17

- 자원 사용량 현황 보고 작업 개선 ([2f3cdc6](https://github.com/call518/MCP-OpenStack-Ops/commit/2f3cdc666c20711b174854f403b4926e178f37dd))

## [1.0.4](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.3...1.0.4) - 2025-09-17

- CPU/Memory 등 자원 사용량 현황 집계 출력 형식 개선 : Physical Usage 와 Quota Usage 각각 출력 ([c8db876](https://github.com/call518/MCP-OpenStack-Ops/commit/c8db876f7c29da655eddf880df26dbdd329a8e4e))

## [1.0.3](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.2...1.0.3) - 2025-09-17

- CPU/Memory 등 자원 사용량 현황 집계 안되는 버그 수정 및 SDK호환성 내용 README.md에 추가. ([dc10704](https://github.com/call518/MCP-OpenStack-Ops/commit/dc107047c61597b3b814f3090ebd8408d75217d1))

## [1.0.2](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.1...1.0.2) - 2025-09-17

- OpenStack 릴리즈 통합 지원 제거 (추후 지원 고려 대상) ([d943caf](https://github.com/call518/MCP-OpenStack-Ops/commit/d943caf1dd7de1df8102445650ce8f2de7d42fa7))

## [1.0.1](https://github.com/call518/MCP-OpenStack-Ops/compare/1.0.0...1.0.1) - 2025-09-17

- README.md 업데이트 - OPENSTACK\_RELEASE 변수 설명 추가 ([fbc06c8](https://github.com/call518/MCP-OpenStack-Ops/commit/fbc06c85a72a8aef83802f712f3dc1120a940f3c))
- 오픈스택 릴리즈 맞춤으로 OpenStack SDK 버전 선택 기능 추가 ([f7ce4a7](https://github.com/call518/MCP-OpenStack-Ops/commit/f7ce4a7d1b5b94a608f2e948c2c8b3e4c18941ed))
- 도구들 사소한 동작 버그 수정 및 openstacksdk 버전 선택 정보 제공 추가 ([26dee9c](https://github.com/call518/MCP-OpenStack-Ops/commit/26dee9ce71e6f972da0d3a1ae69ba0cfa149fdc2))

## [1.0.0](https://github.com/call518/MCP-OpenStack-Ops/compare/0.0.5...1.0.0) - 2025-09-16

- Update README.md and prompt\_template.md (for New Tools) ([5ba306c](https://github.com/call518/MCP-OpenStack-Ops/commit/5ba306cf0f98e8a79d23cd48916665aafeb25956))
- Add enhanced functionality for OpenStack management tools ([6b17430](https://github.com/call518/MCP-OpenStack-Ops/commit/6b17430e33fbf6d0f13c22de3ba7145fc4b448e8))

## [0.0.5](https://github.com/call518/MCP-OpenStack-Ops/compare/0.0.4...0.0.5) - 2025-09-16

- Update REAMDE.md for Example Queries ([c1aa938](https://github.com/call518/MCP-OpenStack-Ops/commit/c1aa93809a8bc5be57c9cd5a9031ead5266ac92b))
- feat: Enhanced large-scale environment support with pagination and advanced search ([adcb513](https://github.com/call518/MCP-OpenStack-Ops/commit/adcb5134c0103678609f01ab6c7cf7b174a91670))
- Update README.md ([e37c5f0](https://github.com/call518/MCP-OpenStack-Ops/commit/e37c5f09da0ab829a0ab1ae062b14c70e77d37ba))

## [0.0.4](https://github.com/call518/MCP-OpenStack-Ops/compare/0.0.3...0.0.4) - 2025-09-16

- functions.py 버그(함수 중복 등) 수정 및 get\_instance\_details() 함수 버그 수정 ([acfa2ec](https://github.com/call518/MCP-OpenStack-Ops/commit/acfa2ecd0a1aff4908200f14b62cac201e6a89ac))

## [0.0.3](https://github.com/call518/MCP-OpenStack-Ops/compare/0.0.2...0.0.3) - 2025-09-16

- 도구 이름 단순화 과정에서 생긴 호출 함수명 버그 수정 ([f172f60](https://github.com/call518/MCP-OpenStack-Ops/commit/f172f6020c1e3f4e7060104e1f2e5302df027873))
- 도구 이름 단순화 ([e980126](https://github.com/call518/MCP-OpenStack-Ops/commit/e980126337715df7d10fe08ca56e77952f97bfa2))

## [0.0.2](https://github.com/call518/MCP-OpenStack-Ops/compare/0.0.1...0.0.2) - 2025-09-16

- mcp inspector 동작 버그 수정 - prompt list 동작 정상화 확인 ([421e10c](https://github.com/call518/MCP-OpenStack-Ops/commit/421e10c05bfc9d6fd221632cc6fbbc336846254c))
- mcp inspector 동작 버그 수정 ([2362abb](https://github.com/call518/MCP-OpenStack-Ops/commit/2362abb9be9aa86ad2556e76c4023f4727d921f2))
- Update uv.lock ([fc04f8a](https://github.com/call518/MCP-OpenStack-Ops/commit/fc04f8a0ccfa4887e373ad799bcd6caadd711b2c))
- pyproject.toml에서 version = "0.0.0" 로 수정함. (tag기반 빌드 위해) ([414a900](https://github.com/call518/MCP-OpenStack-Ops/commit/414a900bef9a20ff0f0d0bc0522d9b836b264858))

## [0.0.1](https://github.com/call518/MCP-OpenStack-Ops/commits/0.0.1) - 2025-09-16

- MCP서버에 Bearer 토큰 인증 기능 추가 ([834cc1e](https://github.com/call518/MCP-OpenStack-Ops/commit/834cc1eea5337d8d0434fe10b4e0538769b67642))
- Update README.md ([f415cfc](https://github.com/call518/MCP-OpenStack-Ops/commit/f415cfcb2e3c46eb38ece0876f13894dc015b02d))
- Update README.md and prompt\_template.md ([dcb9eae](https://github.com/call518/MCP-OpenStack-Ops/commit/dcb9eae9a4b8bc5e2e2e8d3748ebdd215cce18fd))
- Remove .env ([a519c17](https://github.com/call518/MCP-OpenStack-Ops/commit/a519c17e680dbe9196210a2b34a2a3c8fdcd5c0f))
- remove .env ([8f7be08](https://github.com/call518/MCP-OpenStack-Ops/commit/8f7be0870642f1bd73a0bbe4e34589413ba45539))
- docker-compose.yml 로 정상기동 확인. ([30c313b](https://github.com/call518/MCP-OpenStack-Ops/commit/30c313b5c15f5cddf0001e88b6d4e6f0a0260327))
- OpenStack SDK 동작 확인 및 기초적인 Tool 추가 및 Docker 환경 구성 완료 ([c2587b0](https://github.com/call518/MCP-OpenStack-Ops/commit/c2587b09d07bdbf9142ed52d513b436ff36c8388))
- 프로젝트명 변경 완료 ([ca12608](https://github.com/call518/MCP-OpenStack-Ops/commit/ca1260870fb695d04bbd1040fb707134a78e5123))
- first commit ([db88862](https://github.com/call518/MCP-OpenStack-Ops/commit/db88862500ae1fadeda2f7ca69c26c8c380f81c7))
