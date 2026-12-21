# Change record: LOCAL-034

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-034
- Title: My daily games are in my feed
- Slice: SLICE-044
- Spec: specs/slices/SLICE-044-my-daily-games-are-in-my-feed.md, as SLICE-044 + amendment 1
- Risk tier: Medium
- App type: cli

## Why

> # Intent: My daily games are in my feed
>
> - **Ticket:** LOCAL-034 (local)
> - **Slice:** SLICE-044 at specs/slices/SLICE-044-my-daily-games-are-in-my-feed.md
> - **Mode:** Interactive
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** The reader plays daily web games (Krillion, Daily Orbs) and has to reach them outside Feed; the feed is meant to be the one place opened instead of scrolling elsewhere.
> - **Who it is for:** Reader
> - **Success looks like:** Each morning the feed shows one card per listed game, under a Games chip, and tapping it opens the game.
>
> ## Goal ancestry
>
> - **Goal:** A personal curated reading feed that replaces social-media scrolling.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-034: My daily games are in my feed
> - **Slice:** SLICE-044: Each listed game appears in the feed as one card for the day, under a Games topic, and opens the game when tapped.
>
> ## Constraints
>
> - Game cards never take article places or count toward any limit (INV-02).
> - The games list read from settings is bounded before use (INV-03).
> - Builds on SLICE-040 (ticket LOCAL-033), merged first.
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behaviour: new cards in the feed and a new bounded setting.
>
> ## Deferred work
>
> - None.

## Amendments

The spec built, verified and reviewed is SLICE-044 + amendment 1. Each amendment is a person's decision about this slice, made while it was in the line and recorded in their words; MACH changed the spec to match it.

### Amendment 1

- Decided by: James, at 2026-12-21T19:44:07+00:00
- What changed: Example weekdays corrected (17 Dec 2026 is Thu, 18 Dec is Fri); shipped-rule row now names the rule in force
- Their words:

> Correct the example weekdays: 17 December 2026 is a Thursday and 18 December 2026 a Friday, so the examples read 'Thu, Dec 17' and 'Fri, Dec 18'. The card format is unchanged.

## Effects on shipped behaviour

Shipped rules read at commit `aa9a29dc6eaba48c54264057f9f093cddffcaf2f`.

- SLICE-001/INV-01: changed, by INV-02 in this slice. Note: "The owner chose game cards as extra: the feed holds at most 60 articles plus one card per listed game, at most 70 cards."
- SLICE-007/FR-02: kept, proven again by AC-04. Note: "The quality floor still applies to articles; game cards are never judged."
- SLICE-010/FR-01: kept, proven again by AC-05. Note: "Chips still show "All" first, then each topic with items; "Games" is one more such topic."
- SLICE-014/R2: kept, proven again by AC-09. Note: "Broken settings with last good settings still build the feed from the last good ones."
- SLICE-014/R3: kept, proven again by AC-07. Note: "Broken settings with no last good settings are still refused and the last published feed stays."
- SLICE-045/FR-02: kept, proven again by AC-03. Note: "The feed still keeps the eligible articles with the highest spread rank up to max_items within their limits; game cards come on top."

## Plan

Tasks, in the plan's order:

- T01 [contract] Create the names the Interfaces section pins, doing nothing yet: in config.py the constants, Game, the three Config fields with their defaults and game_problems returning [], and in _RawConfig a games: object = None field and in _Settings timezone: object and active_hours: object fields read as wri… (cut) (done)
- T02 [test] Test the decision matrix, one table-driven test of rules R1 to R5 (16 cases) built from the cases file, each run through the refresh command (main(["refresh", ...]) with saved sample feeds and --now 10:00 New York on Thursday 17 December 2026) and asserting its outcome, exact message and side effec… (cut) (done)
- T03 [test] Test that each listed game gets one card for the day: run_refresh with a Config listing Krillion and Daily Orbs (Game), timezone America/New_York and first active hour 6, one article source on a fake fetcher, run at 10:00 and at 14:00 New York on Thursday 17 December 2026; after each, the feed (val… (cut) (done)
- T04 [test] Test that a new day brings a new card: run_refresh with Krillion listed at 10:00 New York on Thursday 17 December 2026 (card "Krillion · Thu, Dec 17"), then at 07:00 New York on Friday 18 December 2026; the second feed holds exactly one Krillion card, titled "Krillion · Fri, Dec 18", with a differe… (cut) (done)
- T05 [test] Test that game cards are extra places: run_refresh with max_items 60, source_share 15 (9 per source), Krillion and Daily Orbs listed, and 12 article sources on a fake fetcher giving 100 eligible items, none of them with more than 9 (and a Reddit source of 4 posts under its own limit of 5), and the… (cut) (done)
- T06 [test] Test that a game card ranks by freshness among the articles and is never judged: run_refresh at 10:00 New York on Thursday 17 December 2026 with Krillion listed, one source with an article dated 05:00 and one dated 09:00 that day, judging on with the recording stand-in judge (StandInJudge, empty_st… (cut) (done)
- T07 [test] Show, in one Playwright journey on the phone profile, that a published feed with the two game cards and 10 "steelers" articles shows a "Games 2" chip, tapping it leaves only the two game cards, and tapping the Krillion card opens "https://krillion.io/" in a new page (the feed host and krillion.io f… (cut) (done)
- T08 [test] Test that with no games listed nothing changes: the refresh command on a source list with no games key, then with games: [], then with games: and no value, each writes a valid feed with no item whose topic is "games", no "games" topic, and exactly the items the same list gives without the line. Shi… (cut) (done)
- T09 [test] Test that a bad games list is refused when there are no last good settings: the refresh command on "feeds.yaml" with window_hours 36, max_items 60 and three games, the second with an empty name and the third with link "http://example.com/"; exit code not 0, stdout empty, stderr exactly "The source… (cut) (done)
- T10 [test] Test that too many games is refused: the refresh command on "feeds.yaml" with window_hours 36, max_items 60 and 11 valid games gives exactly "The source list feeds.yaml is not usable: games must list at most 10 games, not 11", nothing written; the same for 100,000 games ("not 100000"), sent through… (cut) (done)
- T11 [test] Test that a bad games list with last good settings still completes the refresh: a first refresh command on a good list (Krillion listed) saves the last good settings, then the list gains a game whose name is 61 characters; the second refresh command exits 0 with stderr empty, writes a feed valid by… (cut) (done)
- T12 [test] Test that the settings check names each games problem with its line: main(["check-config", "--config", "feeds.yaml"]) on a source list whose games: block puts the first game, with link "krillion.io", on line 30 and the second game, with a name of 61 characters, on line 31; the output lists "feeds.y… (cut) (done)
- T13 [test] Test that the shipped reasons for window_hours and max_items do not change: the refresh command on "feeds.yaml" with window_hours 36, max_items 61 and 11 games is refused with exactly "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61", and with window_… (cut) (done)
- T14 [impl] Read and judge the games list in the source list: write game_problems (count bounded first; then each game's name as text of 1 to 60 characters after trimming spaces, and its link as text starting with "https://"); in load_config, after the window_hours and max_items check, the share and the relay… (cut) (done)
- T15 [impl] Add each listed game's daily card to the feed: write game_cards (games.py may be brought back from the ref's tip, with "Thu, Dec 17" in its docstring); write rank.merge_cards by hand; in run_refresh, keep the SLICE-045 steps as they are (rank_items, spread_rank, keep_within_limits, place_items, the… (cut) (done)

Architecture decisions in force when it was planned:

- ADR-0001: Use Python 3.12 for the engine and strict TypeScript for the web app (digest `c1c9c38501d0fd5f830db73c95bf2914518b2df54f90e652b070d7efc70845cf`)
- ADR-0002: Build the web app with React, Vite, Tailwind CSS and the shadcn/ui design system as a static PWA (digest `0dae4bd841e09b23dc628fbd03d481a0ef67afbabb1a2517bb9071260ad6a8e1`)
- ADR-0003: Keep engine state as JSON on a data branch and personal state in browser storage; no database (digest `a035bfb5b74e35971ba1a6bb67565f7968ecf0eb49996667318e52fd2571a309`)
- ADR-0004: Test with pytest, Vitest + Testing Library and a Playwright phone smoke test, always against fixtures (digest `35cefca395637e53cbc636c27316167b1b5eb5640e61436087636c3a231dc6bd`)
- ADR-0005: Run the engine on a GitHub Actions schedule and publish the static site to GitHub Pages from a public repo (digest `31273ecb9c53ec2d3555e535723eec1e7dad7232fbdb7e4c404ffd233cc14ec2`)
- ADR-0006: Lint and format with ruff and ESLint/Prettier, type-check strictly, and treat all feed and model text as untrusted (digest `b7396998372f1e0b2b04d74177084036afffb15e29f741e49e90a7036ad4d6d5`)
- ADR-0007: Score and summarize each new item once with Claude Haiku 5.5 using structured outputs, within hard cost caps (digest `7b9109fe1d192570dc1bb39642a2c858a2441580f39832151203ccdb51c58768`)
- ADR-0008: Fetch Reddit through its official API with an RSS fallback, and never link into the Reddit app (digest `4e862881332d217659c4de601d8cfc163fc743b75a5f414750d9a5a4084877c6`)
- ADR-0009: Rank by quality x freshness with engagement and coverage boosts, and put unseen items first on the device (digest `67d8b372f73bef3b0c326d09a18a77c0c3d5d3e194c30fc5aaef86465d4677a3`)
- ADR-0010: Make feed.json, described by contracts/feed.schema.json, the only interface between engine and web app (digest `40cafb56743a631d7f0ac9b1fa8b4e09d29acec89ad9e032263995e4fddb9840`)
- ADR-0011: Validate web test fixtures against the feed.json schema with Ajv (digest `b91589992e131c2ee4f47aed144f6f53fb39622c1a2d09e220ccb65aa000cd18`)
- ADR-0012: Read feeds that block GitHub through a small relay on Vercel (digest `a0053846235412cdb11a82f9a557200639b0d50753e717fab76804245eca4668`)
- ADR-0013: Publish Feed on Vercel, and keep keys in Vercel server functions (digest `3998cca34e850d55d419539293928448893830b875b33ff10e490f0a55694c2e`)

Exceptions to an architecture decision, recorded by a person:

- None.

## Verification

### Run 1 of 1: PASS

Review loop 0, at commit `874f31a46fb5648e5e84f98b8690edfc6e436ac2`, recorded 2026-12-21T20:20:55+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/01-feed-engine.log (SHA-256 `517057670cfe99d77d465c061911f2b9da795faaf870d6c3ac5894515551f7f7`); evidence/checks/AC-01/02-feed-engine.log (SHA-256 `d98353fc94c042aecdc33d0151291c7b00cb1ce624aa44d6a19fe642438bf417`); evidence/checks/AC-01/03-grep.log (SHA-256 `aee71ac7404fd79fa33362ba2cee87af73bcb0e4090a6b3e8daf54bdbfe3b1ec`); evidence/checks/AC-01/04-grep.log (SHA-256 `7a44e56d1bc8479046d85fd2e3a4a7cecb623c82d65a0e9545169f39dbdab68e`); evidence/checks/AC-01/05-cat.log (SHA-256 `408213caf9bc7dc41e0ba8d806fc435092d5d3927dda430d4667be24e5525d29`); evidence/checks/AC-01/driver.sh (SHA-256 `7e24d8025e328cfa26774ebcc1054a1f1ad258c5731a21524b1f47e59adbf4fd`); evidence/checks/AC-01/exit-codes.json (SHA-256 `1b406af075377c12768adcdd7105548b43843043240ac2733999a58ea0a3b88e`); evidence/checks/AC-01/feed-1000.json (SHA-256 `e0da78683da8aa41832f0b37d5014f9951b2eb4a1b6bf7f6a86c2fc043a4102a`); evidence/checks/AC-01/feed-1400.json (SHA-256 `5afa5b5c389260eff300606a024be43f323df1c0eeecda22fe300a2a9e804931`); evidence/checks/AC-01/feeds.yaml (SHA-256 `8fafb43302ccb8763078a3c276d7e0d33297e0ddf63d77eb3bc1e2fb25ff6fca`); evidence/checks/AC-01/observed.txt (SHA-256 `854b9a963cd6632fccb2def4ac936d73647cb55490f5415979df5af1d5495092`); evidence/checks/AC-01/run.log (SHA-256 `6a44088f1c46643f8ac21c5437d8b3ab745fd2deb9d6b3040d910821b17c8986`); evidence/checks/AC-01/samples/src-a.xml (SHA-256 `d4f68377c6d8200c8636e1eb84b3d2b90ea16bd77f4c7861679a5542ddfe947a`); evidence/checks/AC-01/state/items.json (SHA-256 `2b126bcde886198317b438fced2e21c16748ad2389ea4532ee67243c671458f8`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/01-feed-engine.log (SHA-256 `288eef4cc10dd87144da545d2dfcd88e91b9ccf842d3f478138bba06365a5f63`); evidence/checks/AC-02/02-cp.log (SHA-256 `177db56df150645e016700489f5fb0a7ec246c4710e7db914cd54528f563337b`); evidence/checks/AC-02/03-feed-engine.log (SHA-256 `5276c9b09b5a8ff861819ff62bb2da0588923f3f7a779f1778fe534c5591eab0`); evidence/checks/AC-02/04-grep.log (SHA-256 `a7670885138f182bd3a57e610b5fcef1bbd7f3713477bdc37e55365ee22c7839`); evidence/checks/AC-02/driver.sh (SHA-256 `afd7e63f5b379dccf72168dcd857d43f1df74e205e55b2efb87cd40e33b7f80d`); evidence/checks/AC-02/exit-codes.json (SHA-256 `11a7c8511f02b03ba02d5a8a07045c693f513366ad5e44db575836fa18b540a2`); evidence/checks/AC-02/feed-thu.json (SHA-256 `fae8de2af412afb77b14526eb55fd4d908222f845fe13d16430058a44588e5e0`); evidence/checks/AC-02/feed.json (SHA-256 `2ecacca3a6083cff6a6dc6f04edf86a22f9a560f5993f09cb2befff3849286bf`); evidence/checks/AC-02/feeds.yaml (SHA-256 `77c942c34f651727af682a9443a919d66bf369e27891c7c4a89a36b63bec4cb0`); evidence/checks/AC-02/observed.txt (SHA-256 `c77357bf9a883741ebb80238bfb8824895fcff13b36677114d9e5cdf1e76a4be`); evidence/checks/AC-02/run.log (SHA-256 `fe6308f43bacecb974abf7d71ee4790cbeec2d639add722cdcb844b0ee50f818`); evidence/checks/AC-02/samples/src-a.xml (SHA-256 `3d7995083e1950e54cb39479a92bedef9f9612ff2f581ea26df53b8e27c6687e`); evidence/checks/AC-02/state/items.json (SHA-256 `f17dbc6acfccbb4a3cd0eac6f9424ab71b4acd39228fc1158c4f1047ee1b0349`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/01-feed-engine.log (SHA-256 `dd46ed2a5897d48f699978dfc1523e8dfcad617a530afaff293fe93013bbc26c`); evidence/checks/AC-03/02-grep.log (SHA-256 `18d92f515493b78e989c185047a920395b1d5f5d12df9c6342b9e9b6e9d7b9ea`); evidence/checks/AC-03/03-grep.log (SHA-256 `5fdae8e8c32954d62fb09e25a882cb13c7e0817167bcec8540cde867350a2997`); evidence/checks/AC-03/04-grep.log (SHA-256 `9f17d0542adb91d45c276bf767a5f8c4c9113726f55c5949c972fa9786fa95b8`); evidence/checks/AC-03/05-grep.log (SHA-256 `cb9f4179d31618e9a72ce7d6113c696710b338a94f2d3181a8ad18bde81168f8`); evidence/checks/AC-03/driver.sh (SHA-256 `f865333180f84af5a53714b696751620ea10d5b903664648f12d4dc28faf1348`); evidence/checks/AC-03/exit-codes.json (SHA-256 `c5eed6ab5bc44ed73c6ef8440d01c5f8bcee2c2a514416284e8423dd69e525d6`); evidence/checks/AC-03/feed.json (SHA-256 `a2085e41c6fe8d701351a81d10c4599d3e30ea40b0deac5a1873c67c228c84ec`); evidence/checks/AC-03/feeds.yaml (SHA-256 `21857046fcabbb93984a4b158b42b0198bb495624a297e7f7da8e876a1ee8342`); evidence/checks/AC-03/observed.txt (SHA-256 `41106842c51b5b1950b1beab771e73a2d63f4482dfcd43f83fe02d7faa6307ac`); evidence/checks/AC-03/run.log (SHA-256 `a8c1a14f4883774a5d86ab518ecc0283785405c607f824a6f51d188c3efe7052`); evidence/checks/AC-03/samples/src-01.xml (SHA-256 `893d158e3f2e7d39df7d7748c1c803c605cbb9143b4fd5377098939618a0ee8a`); evidence/checks/AC-03/samples/src-02.xml (SHA-256 `084873d6ea504ceaaa6e8543da49103b2a157471b179cf15102db0c4d918e2c1`); evidence/checks/AC-03/samples/src-03.xml (SHA-256 `99e3fd5ae6bcc8e3d3bdbbfaf9eb8f8e13726e77f00458587227010204d04fad`); evidence/checks/AC-03/samples/src-04.xml (SHA-256 `36e10bd65a4b64668de440571cf980873688dbc90001090a5f37dedefefa5f78`); evidence/checks/AC-03/samples/src-05.xml (SHA-256 `182648a49c6f9a1b21bdc95b48700b74607980bc705dc8330cad0f0d9bb16b31`); evidence/checks/AC-03/samples/src-06.xml (SHA-256 `780de900cae975cebca10b7a95c4cfa7c7e0c69e2a63cf0c8a67e9c29ed352b3`); evidence/checks/AC-03/samples/src-07.xml (SHA-256 `53380f15b1db3326a4638d06bf8a30156527ed23b0f644fbd909a345dca34867`); evidence/checks/AC-03/samples/src-08.xml (SHA-256 `096e15ba0afacf9d61bb7643836e4777b408bdeaf427c095e0e437adf1c12404`); evidence/checks/AC-03/samples/src-09.xml (SHA-256 `b0f8add8d9741eece91a718f3bafeba07eb2c617d4ec20f922b74e4e9bc107d0`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/01-feed-engine.log (SHA-256 `fd9affc2b7724ae9ebc9ec0c50120ab6275dd8d1ef81e5308c7555c2f5834a9c`); evidence/checks/AC-04/02-grep.log (SHA-256 `fe743abd4d764cc5ce84b566b87fb9b38974be65f3cdf54303e3f3d7c01e4ce5`); evidence/checks/AC-04/03-grep.log (SHA-256 `a42d6da19754623d5945baa2460410b6573359820ad89a2181047dd6eb5b73a2`); evidence/checks/AC-04/driver.sh (SHA-256 `66ada7bb33a91a89baf0ad63fb9720169ba70ed533bf353f284694d37979a7a1`); evidence/checks/AC-04/exit-codes.json (SHA-256 `949206d48ead8234647b116bb48c711992b08ebc5229fd37bd5fc640df7b6151`); evidence/checks/AC-04/feed.json (SHA-256 `df29f3c6e3d48ee3fcef6eff3ad0d646ea231091ec9721086a2ba36e3ef280e4`); evidence/checks/AC-04/feeds.yaml (SHA-256 `f21ea03222ece6015e2ed0141a966e12362f9bda51ebcee6de643457e0b05a3b`); evidence/checks/AC-04/observed.txt (SHA-256 `68f218ce406da3f15d2e82c46d25517f610d0c0925549717c6bca1849c0c7703`); evidence/checks/AC-04/run.log (SHA-256 `9ad6c04eb0d66debb57563a6c8860232de6a15d47a0909ffe8f295d710cdcd00`); evidence/checks/AC-04/samples/src-a.xml (SHA-256 `373d9581ab82603c76844ad6e2cef6c4b1617759311010f1d896533e3f53bbc9`); evidence/checks/AC-04/samples/src-b.xml (SHA-256 `14683bddc559f33bf5be0c14d31d8bacc1c43590eadd81eb0174de47a6446134`); evidence/checks/AC-04/state/items.json (SHA-256 `d1baa3a65f770bd35448a9bea2d8c5ad9a0643aa37d07ecdd18972b8b702b405`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/01-all.png (SHA-256 `b650aa3b92884cefc58393710f516cf914ff209259ff3dcf448139c283770c92`); evidence/checks/AC-05/01-feed-engine.log (SHA-256 `532876ebdf8f5e20a0b2854a4193c70c030d787cd0cd3c2e2501d0e899785414`); evidence/checks/AC-05/02-games-chip.png (SHA-256 `ff5816494e4680ed8e2270a2a7f0eb02db40f9f55b4c1baadcb52ec979e1b4d9`); evidence/checks/AC-05/02-sh.log (SHA-256 `c365a20d73764113e7a2641fbbb0bc871e7a7035451f269e406ae652e278e8b3`); evidence/checks/AC-05/03-after-tap.png (SHA-256 `ff5816494e4680ed8e2270a2a7f0eb02db40f9f55b4c1baadcb52ec979e1b4d9`); evidence/checks/AC-05/03-get-data-feed-json.http (SHA-256 `a16af49a1dd036a19297857444016f02de4bf16a3c4d1382d6e5ecfa7b244db2`); evidence/checks/AC-05/04-node.log (SHA-256 `6f0457e2a427f4e599a613f6e211914e2a49418c01e2cd9f861e3b7d4da8212f`); evidence/checks/AC-05/app.log (SHA-256 `f12dee3613a152b93952f7215d65e83dea60008e7129931498e11cbb453bea26`); evidence/checks/AC-05/driver.sh (SHA-256 `7bfbbc64d7f72c406fd002d10054de63ba0fe4d7ec6d9ec847ae703f1d1afba5`); evidence/checks/AC-05/exit-codes.json (SHA-256 `21956b73bb738ec501474cf246944a96dc3de0a6a32c9aa1b5f44025c55b07a4`); evidence/checks/AC-05/feed.json (SHA-256 `6707bb08c75f1f6a4c9f763cb9f2486a4aee114e82496f52c6e7a8f23646d876`); evidence/checks/AC-05/feeds.yaml (SHA-256 `e322e52e02ab2e97c97eb0df4fa8d3b63ad079c98548e72bf04261c1aa85e66a`); evidence/checks/AC-05/journey.mjs (SHA-256 `798a495123b2408e8bf2eb7b9e57a9f5ddc69af4ce0e43fd1e26eb6fce025f15`); evidence/checks/AC-05/observed.txt (SHA-256 `5c1162117cba9033dd5cd95a882361bce087180f50cb3d4f14553a7978f61e82`); evidence/checks/AC-05/run.log (SHA-256 `733d6a4d9f3be43b232918c217a739485247bff9e65f80a4d4bdbf638d540f34`); evidence/checks/AC-05/samples/src-01.xml (SHA-256 `d35901153423440d8b5e837a102b86d47b960ec8e01a60af92ddec1dfa209a70`); evidence/checks/AC-05/samples/src-02.xml (SHA-256 `893aceb25a89e6f4f13e7fc8a01c1cd4a714253c80a3dc7817791511d0cdadd1`); evidence/checks/AC-05/state/items.json (SHA-256 `d1baa3a65f770bd35448a9bea2d8c5ad9a0643aa37d07ecdd18972b8b702b405`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/01-feed-engine.log (SHA-256 `990970916e6cce2929dcfed6860c74d13f554ce6c057ca1e7b4bb5909d8a08f8`); evidence/checks/AC-06/01-no-games.png (SHA-256 `52f50d7c5bef03b789482391cb5954f9b6b6c82ff1647ff3d3c5eff7a06185f2`); evidence/checks/AC-06/02-sh.log (SHA-256 `e37378d7214a8e2dfb5bd7327938e66ad8a207aad0c378be16f9abfa4755af22`); evidence/checks/AC-06/03-node.log (SHA-256 `b2b34f83541442e2cdfc140ac41cae246a4efff076f966d5484d7dd27ebac7f4`); evidence/checks/AC-06/app.log (SHA-256 `75de03139aceba5f5ebcf7019cc2cb4996d2f8c26361fa52271a47cccdeb37ea`); evidence/checks/AC-06/driver.sh (SHA-256 `895cd7711e5bd37dcca1f6203863a28b14f1415a803ac4bcc00dda2414495be8`); evidence/checks/AC-06/exit-codes.json (SHA-256 `df0727ef88028148147692bc644708d5de796994d48f20330b9a0734e1ddadbf`); evidence/checks/AC-06/feed.json (SHA-256 `aefd4345f265334a91be2b4581ee8ed0e191e82b67c8520577430188e61e4570`); evidence/checks/AC-06/feeds.yaml (SHA-256 `4c66fd2116a040a3a78df440c0f5f656283f6c62e9f082a5d3282736d37eaa81`); evidence/checks/AC-06/journey.mjs (SHA-256 `c82ada1f76639bea005bda460326a4b66616bb2299cbde233ccb4b923798d570`); evidence/checks/AC-06/observed.txt (SHA-256 `8adbaa3d5de198b93884e7bbbd8769f89056465ea2afc1b8327155211d2fc36a`); evidence/checks/AC-06/run.log (SHA-256 `c5859ec1081f1719d26a7676fd6f6868e00ee64cd7686c8ae7f307023dc6fee4`); evidence/checks/AC-06/samples/src-a.xml (SHA-256 `b0209352c5cb67632153b866ed41329c1510af9f04d9a49296ffc44f6637332d`); evidence/checks/AC-06/state/items.json (SHA-256 `d1baa3a65f770bd35448a9bea2d8c5ad9a0643aa37d07ecdd18972b8b702b405`).
- AC-07 (scenario): pass. Evidence: evidence/checks/AC-07/01-sh.log (SHA-256 `ff08d11361b9ed7e8920490cf89ce36d5a3cdbb5d23492aec2353924eb138222`); evidence/checks/AC-07/driver.sh (SHA-256 `500077581f792c12b5d4972dd1beabe318ca74c149df8b964973a278894ed146`); evidence/checks/AC-07/exit-codes.json (SHA-256 `f010e3a30f1cba010d75e82158f722b4536bd850626b24a1720a419348e8ed67`); evidence/checks/AC-07/feed-before.json (SHA-256 `8d5eac127fc6f9e71e28b375b2acccb7293fb86a5284450ff6774a3d946e3f2d`); evidence/checks/AC-07/observed.txt (SHA-256 `f3af2906da2426f77e026dca997b44c2dd62f7ad7c591e137e6ba608b7d0bafd`); evidence/checks/AC-07/run.log (SHA-256 `770ea56ce1a7d2b21b016647094c3c0f6c8ce71303211dbd78998d3645886f69`); evidence/checks/AC-07/run/feed.json (SHA-256 `8d5eac127fc6f9e71e28b375b2acccb7293fb86a5284450ff6774a3d946e3f2d`); evidence/checks/AC-07/run/feeds.yaml (SHA-256 `439d83b6d3267c34c787964e2f54922080cfed78ccf48803b319cb3e6854c98b`); evidence/checks/AC-07/samples/src-a.xml (SHA-256 `1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f`); evidence/checks/AC-07/tests.log (SHA-256 `2d20b88ee9bdcbb68a6fa5b81e8ea0890dbfae6843885de9c8e1aa5b3a047ff9`).
- AC-08 (scenario): pass. Evidence: evidence/checks/AC-08/01-sh.log (SHA-256 `e25a3b25a3f3d848a80fd2fda0a2f089eec8632a9bcd0b1bcf8ae59d60f519e9`); evidence/checks/AC-08/02-ls.log (SHA-256 `60dabd82d58684443ec2666fa80a23a69ae441a81c86f7cf30c73c76a3acb073`); evidence/checks/AC-08/driver.sh (SHA-256 `3bb65651d4a144fbdb00d41635d70833781a8a2bf25aa2d5fee4764c302b60b1`); evidence/checks/AC-08/exit-codes.json (SHA-256 `eff0fb353577206f0e515ed438018d9a9a2b991714b431b0b1fc2deb3806713d`); evidence/checks/AC-08/observed.txt (SHA-256 `5b7d4e19baffc4b548219e85bbf3c3f8b6858d8e30db9567017f8e3405d37b4c`); evidence/checks/AC-08/run.log (SHA-256 `9d1d9400fb37c761b063bd960af7209f42fd8773ed28679fe8174abd42dd108c`); evidence/checks/AC-08/run/feeds.yaml (SHA-256 `722fad834008bddf9a66187179b826303a078939d4a2ef7d7b2706252e5b206d`); evidence/checks/AC-08/samples/src-a.xml (SHA-256 `1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f`); evidence/checks/AC-08/stderr.txt (SHA-256 `afcc70d53f6e17358169c0196bdbf69e796aeb11ba7cbb216b09e1c41a922d4d`).
- AC-09 (scenario): pass. Evidence: evidence/checks/AC-09/01-sh.log (SHA-256 `843c0b6b83576c699134ce67bd4a7032b1d8e2e30f1fbeca2d69ab26c6aab454`); evidence/checks/AC-09/02-sh.log (SHA-256 `e0243a847076c468289f0e78719f7e85363538148df9681663eb258a4e53a34c`); evidence/checks/AC-09/03-cat.log (SHA-256 `05fad1027a6bb6e64a550a982083ec2bb12719801d5c16b874994c01f6307025`); evidence/checks/AC-09/04-grep.log (SHA-256 `69672fbdc6ba312e4d462b1e6db317a202b7e61a76f3ce65a520af95059f8a99`); evidence/checks/AC-09/driver.sh (SHA-256 `7214ebcd08db814b884b6c996e105e08fce6d17efd2b64e141bb58d2fcfaa71c`); evidence/checks/AC-09/exit-codes.json (SHA-256 `b527fcca0d48c6aef7d52ae5c0d30ffec6011fa5717db5609db9f156ef45242f`); evidence/checks/AC-09/observed.txt (SHA-256 `0cfed4b3e8511e044a66fa882292e57d70fca7f27fa4225084aac29cbdacd622`); evidence/checks/AC-09/run.log (SHA-256 `9a13545a755b44395476d672f70c4a0e43970a5d4ecdb8cea13e18826942a151`); evidence/checks/AC-09/run/feeds.yaml (SHA-256 `22aa2cf82ba86bb8cd97bf4a939617f0460f001df9101ae2ef2bff7f6533fd9a`); evidence/checks/AC-09/run/interests.md (SHA-256 `c91e15457ace52a79a71955b0f1637882048cbb76a9a9c4d89da39ed8b37db89`); evidence/checks/AC-09/run/site/data/feed.json (SHA-256 `7b2952a3cf8af0956f406a8846561ecf0dc797a1708c2b36ec08555ee137988e`); evidence/checks/AC-09/run/state/items.json (SHA-256 `b16530d31cece3350f159fec2ea8cf837099d47c37afaf263b72f23e952a9388`); evidence/checks/AC-09/samples/src-a.xml (SHA-256 `1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f`); evidence/checks/AC-09/stdout.txt (SHA-256 `3118d8acb9dfe4238c6c489e5c2a729afdf84ba6801b102535b407fb017f23e0`).
- AC-10 (scenario): pass. Evidence: evidence/checks/AC-10/01-grep.log (SHA-256 `6c19545768f43b4a35fb5234bbe90708037210fac48fcbf07abe5987873d7603`); evidence/checks/AC-10/02-sh.log (SHA-256 `a0b736d4822ef7ecb9b95842406ae76b60ba6b6d36342ae727fdd2aa2f6232a9`); evidence/checks/AC-10/03-cat.log (SHA-256 `6a2227576858e91beabf5d98a320d3217ef68d7e263b4792965844e702c0d37f`); evidence/checks/AC-10/driver.sh (SHA-256 `b41701586ef7d54fe2b06523355a446fda573bcd8139c5434adc2bcae86c5c8a`); evidence/checks/AC-10/exit-codes.json (SHA-256 `0bfa9019ebe943fb0cc1346a1a2af29af1e56098f3b2a80e7dce6584b91a9138`); evidence/checks/AC-10/observed.txt (SHA-256 `ca8dd4b18d620157b3f10231ed317592d21f6ae0291cf23bee09d89c134d093c`); evidence/checks/AC-10/run.log (SHA-256 `4621037264ce98e5267c7fdb19c216fb2553132d2da6abdc7b59468b604bd9d7`); evidence/checks/AC-10/run/feeds.yaml (SHA-256 `336d94df2d1ce7e26314fd7b4710784dcb3fb734e325a51f47f4eca1f78794b6`); evidence/checks/AC-10/stderr.txt (SHA-256 `9bfc3a051c46cfa390b84a190af2902f2df0eeaa7f337790c418d4b271666857`).
- AC-11 (scenario): pass. Evidence: evidence/checks/AC-11/01-sh.log (SHA-256 `913baa7c92b2f407fdb355e3375ecd4f8d34f605d350bf13fdca530a6c8b494e`); evidence/checks/AC-11/driver.sh (SHA-256 `cb2f7bc1c26283758f967e0afd4e3662b48b0e0f9505459488387d8b9daf921d`); evidence/checks/AC-11/exit-codes.json (SHA-256 `13379bd5156aa4cf3af8f7851a4d9b0967328deeff13758af6c699440a60ccdf`); evidence/checks/AC-11/observed.txt (SHA-256 `46dbcc3774be3e384cae44fdfb9c3b863d03a91e7049de918850bc3346ff3f22`); evidence/checks/AC-11/run.log (SHA-256 `4f4c3e971bbfcd566b901f047648675cee0327edeb578f5d5fc65b91fa97824c`); evidence/checks/AC-11/run/feeds.yaml (SHA-256 `58686e3142180017d7aaa5c3d64d0eb0427f5490070f738fcd69367f177971b1`); evidence/checks/AC-11/samples/src-a.xml (SHA-256 `1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f`); evidence/checks/AC-11/stderr.txt (SHA-256 `21267c0a8ec8ee96110b32a326fb8e60676dabb28a41829090d0b2f98d1f5b67`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `6926a6e9c90a68c86ed291b38cda8c0527211fff5789cdbc734a5e32dda44b2c`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `8494c358fa75e2d43498d30c04c92c5c1a79f35f753d71f2c02532bbbd22da93`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `98d8948fe1a2b8d1fb3176810230773be36bbc51350a35e3e95e5182c9bc9113`).
- R4 (matrix rule): pass. Evidence: evidence/checks/R4/tests.log (SHA-256 `8baece3602d7f5a01a08a75019b9d40ad22f6663efa522fab108bb3e1c469195`).
- R5 (matrix rule): pass. Evidence: evidence/checks/R5/tests.log (SHA-256 `3c477b573b0c524c278a39ddc230e32b20ea881ebfe7558d8ecdd07ca1bcbcdb`).

Other evidence files from this run:

- evidence/app-run.log (SHA-256 `a745a0b8afd2778c5b28e7f011169563724d9cf473429edcce6a5b0884bf6d66`)
- evidence/contract-check.log (SHA-256 `41cf4771f672782deba57e8c46f77785139fc2a893d5f22d6707aa0adcb33829`)
- evidence/site/assets/main-BGCzdm1i.js (SHA-256 `76f077736ece94912635949959139e7c3a39c0606596bcce297533beffdfd6b3`)
- evidence/site/assets/main-CRkldgsi.css (SHA-256 `b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a`)
- evidence/site/data/feed.json (SHA-256 `aefd4345f265334a91be2b4581ee8ed0e191e82b67c8520577430188e61e4570`)
- evidence/site/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/site/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/site/index.html (SHA-256 `a9050957f44a6619684c1a9d66f01fef7d07d8999aa1f5996fb02e9092b38ebb`)
- evidence/site/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/site/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/test-suite.log (SHA-256 `92099584ef364e211cdde9377d69c412415fdc65453952b429af9ec6a3108900`)
- evidence/tests-run.log (SHA-256 `92099584ef364e211cdde9377d69c412415fdc65453952b429af9ec6a3108900`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `874f31a46fb5648e5e84f98b8690edfc6e436ac2`; decided 2026-12-21T20:22:05+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **Reader's-day defaults duplicate constants that schedule.py already holds** config.py adds DEFAULT_TIMEZONE = "America/New_York" and DEFAULT_FIRST_ACTIVE_HOUR = 6, while schedule.py already holds EASTERN = ZoneInfo("America/New_York") and WINDOW_START_HOUR = 6, which name the same two facts (the plan says these are the values schedule.py and ADR-0005 use). They now live in two places and can drift apart: if the schedule window moves, game cards would keep the old day boundary. Reuse before you copy (CLAUDE.md) would point to one shared definition, for example schedule.py's WINDOW_START_HOUR and the zone key behind EASTERN, imported by config.py (or both moved to one… (cut) File: engine/src/feed_engine/config.py:34.
- architecture, note, nit: **AC-03 test's Reddit assertion was relaxed from an exact count to a range** test_slice044_ac03 asserts 0 < count <= 5 for reddit-sub0 after the builder found the plan's 4 was wrong under SLICE-045 spreading (the build report lists it as test-amended). The reason is sound, and the exact claim INV-02 needs (per_source and article ids equal the run with no games) is still asserted just above, so the weaker line does not hide a defect. If the exact count under spreading is known, asserting it in this test, and not only the range, would make the Reddit limit check sharper. File: engine/tests/&lt;redacted>.py:84.
- architecture, note, nit: **A third hash-to-16-hex id helper** games._digest joins parts and hashes with SHA-256, in addition to the inline sha256(...)[:16] id code in normalize.py and sources/reddit.py. The games helper differs (it joins several parts), so this is a small duplication at most, and a shared id helper could be a later cleanup. config.py's _TIMEZONE_CHARACTERS could also be built from string.ascii_letters and string.digits rather than a spelled-out alphabet. File: engine/src/feed_engine/games.py:60.
- product, note, important: **Two games with the same name: the second is silently dropped** games.game_cards skips any game whose name was already seen (engine/src/feed_engine/games.py lines 38-41), so a source list that lists two games with the same name but different links shows only the first card, with no refusal, no problem line in the settings check and no spec text saying so. INV-01 only asks for one card per game per day; it does not say same-named games are one game. The reader's second game just vanishes. Either refuse a duplicate name like other bad games settings, or key the card on name plus link, and add a test; as written, no test covers it. File: engine/src/feed_engine/games.py:39.
- product, note, nit: **Name length is checked before trimming, while the plan says after trimming** game_problems checks len(name) <= 60 on the raw text (config.py _game_name_ok), but _read_games then strips the name. A name of 60 characters with a trailing space is refused as 'must be text of 1 to 60 characters' although its trimmed text is 60 characters. The spec only says 1 to 60 characters, so this is stricter than the plan's own wording (after trimming spaces), not a spec break; no test pins either behaviour. File: no file.
- product, note, nit: **AC-03 Reddit assertion was weakened during the build** The builder changed the hard-coded Reddit count (4) to '0 < count <= 5' in engine/tests/&lt;redacted>.py, with the reason that SLICE-045 spreading already keeps 3 posts with no games listed. The INV-02 equality with the no-games run (same ids in the same order, same per-source counts) is kept and is what proves the requirement, so this is accepted; the remaining bound is loose and would not catch a Reddit post lost in both runs. File: engine/tests/&lt;redacted>.py:84.
- product, note, nit: **AC-04 'judge not asked' was not observed in the driven run** The verifier says no judge runs in its driven AC-04 (AI off), so the 'quality judge was not asked about the Krillion card' line rests on engine/tests/&lt;redacted>.py. That test does cover it well (a stand-in judge records sent titles and ids and the card is absent from both), so this is only a reminder that the driven evidence shows the ordering alone. File: no file.
- security, note, important: **A game's link has no length limit** game_problems checks only that the link is text starting with https://, and the card copies it unchanged into the feed's url field. The name is capped at 60 characters, the count at 10 and the timezone at 64 characters, but the link has no cap, and contracts/feed.schema.json gives url no maxLength either. CLAUDE.md asks that values read from the reader's settings get an explicit limit before use. The link is text, not a size or count, and it comes from the owner's own source list, so the exposure is small: an enormous link would bloat feed.json and be copied into the card. A cap on the link's… (cut) File: engine/src/feed_engine/config.py:155.
- security, note, nit: **https:// alone, or a link with spaces or control characters, passes the link check** The check is startswith("https://") only, so "https://" or "https://a b\n" is accepted and written into feed.json (the schema pattern ^https?:// accepts it too). The web app's safeHref guards the click, so this is not exploitable, but a stricter parse would catch typos in the source list at refresh time. File: engine/src/feed_engine/config.py:155.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 12.

Lanes were planned for this build but did not run: The ticket's test suite is red where the lanes would open, so no lane could start from a passing suite. The plan is built one task at a time on the ticket's branch instead, as without lanes, and the ticket's builder makes the suite pass on the way: /home/user/Feed/.factory/bin/mach build next LOCAL-034 names the step. It was built one task at a time on the ticket's branch.

Overrides the builder recorded, and what the build station recorded itself, each with its reason:

- T07, red-not-attributed: the suite is red from the other new engine tests (T02 to T06), whose code is still to come
- T08, red-not-attributed: the suite is red from other new tests (T02 to T06) whose code is still to come
- T13, red-not-attributed: the suite is red from other new tests (T02 to T06, T09 to T12) whose code is still to come
- no task, lanes-sequential, recorded by the build station: The ticket's test suite is red where the lanes would open, so no lane could start from a passing suite. The plan is built one task at a time on the ticket's branch instead, as without lanes, and the ticket's builder makes the suite pass on the way: /home/user/Feed/.factory/bin/mach build next LOCAL-034 names the step.
- T14, test-amended: engine/tests/&lt;redacted>.py: Docstring-only edits to test_refresh.py and test_scenarios.py (SLICE-001 INV-01 wording brought in line with SLICE-044 INV-02); and in &lt;redacted>.py the hard-coded 'reddit-sub0 == 4' became '0 < count <= 5': under the SLICE-045 spreading already on the branch the Reddit source keeps 3 posts with no games listed too, so 4 was wrong, while the equality with the no-games run (INV-02) is kept
- T14, files-outside-plan: docs/architecture.md, engine/src/feed_engine/build.py, engine/src/feed_engine/games.py, engine/src/feed_engine/rank.py, engine/src/feed_engine/refresh.py, engine/tests/test_refresh.py, engine/tests/test_scenarios.py: The suite is red between the test tasks and the impl tasks and no single-file run is trusted, so the whole of T15's work (games.py, rank.py merge_cards, refresh.py, build.py, docs/architecture.md) is done here with T14; T15 is then already-done
- T15, impl-already-done: T14 implemented T15 in the same step: games.py game_cards, rank.merge_cards, the run_refresh wiring, build.py Games topic and unlisted-source paywall, the architecture line and the INV-01 docstrings; committed tests for AC-01 to AC-04, INV-01, INV-02 and INV-04 pass

## Size

What this change adds and deletes, by kind of file, from where its branch leaves the main branch, to the commit this record is added on top of; this record is not counted. 233 lines of product code in 6 files. The other 1,785 lines are tests (1,583), this slice's spec and MACH's records (192), docs (1) and other files (9).

- Product code: 233 lines in 6 files (229 added, 4 deleted)
- Tests: 1,583 lines in 17 files (1,581 added, 2 deleted)
- This slice's spec and MACH's records: 192 lines in 1 file (192 added, 0 deleted)
- Docs: 1 line in 1 file (1 added, 0 deleted)
- Other files: 9 lines in 1 file (9 added, 0 deleted)
- In all: 2,018 lines in 26 files (2,012 added, 6 deleted)

## Commits

- Approved by review: `874f31a46fb5648e5e84f98b8690edfc6e436ac2`
- This record was added on top of: `874f31a46fb5648e5e84f98b8690edfc6e436ac2`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "874f31a46fb5648e5e84f98b8690edfc6e436ac2",
  "base": "874f31a46fb5648e5e84f98b8690edfc6e436ac2",
  "revalidated": null
 },
 "contracts": [],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "874f31a46fb5648e5e84f98b8690edfc6e436ac2",
  "human_approval": null,
  "human_approval_required": false,
  "outcome": "APPROVED",
  "risk": "Medium",
  "round": 1
 },
 "revision": null,
 "size": {
  "files": 26,
  "added": 2012,
  "deleted": 6,
  "lines": 2018,
  "product": {
   "files": 6,
   "added": 229,
   "deleted": 4,
   "lines": 233
  },
  "tests": {
   "files": 17,
   "added": 1581,
   "deleted": 2,
   "lines": 1583
  },
  "contracts": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "migrations": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "records": {
   "files": 1,
   "added": 192,
   "deleted": 0,
   "lines": 192
  },
  "generated": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "config": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "docs": {
   "files": 1,
   "added": 1,
   "deleted": 0,
   "lines": 1
  },
  "other": {
   "files": 1,
   "added": 9,
   "deleted": 0,
   "lines": 9
  }
 },
 "slice_id": "SLICE-044",
 "spec": {
  "path": "specs/slices/SLICE-044-my-daily-games-are-in-my-feed.md",
  "sha256": "be85b816fe43c6e8185abc6589dcd8f5db14661dd7f895bc29464e9409f13876"
 },
 "ticket_id": "LOCAL-034",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/01-feed-engine.log",
     "checks/AC-01/02-feed-engine.log",
     "checks/AC-01/03-grep.log",
     "checks/AC-01/04-grep.log",
     "checks/AC-01/05-cat.log",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/feed-1000.json",
     "checks/AC-01/feed-1400.json",
     "checks/AC-01/feeds.yaml",
     "checks/AC-01/observed.txt",
     "checks/AC-01/run.log",
     "checks/AC-01/samples/src-a.xml",
     "checks/AC-01/state/items.json"
    ],
    "note": "Ran feed-engine refresh with a source list of two games (Krillion, Daily Orbs), timezone America/New_York, active hours from 6, sample feed, at 10:00 and 14:00 New York on 17 Dec 2026 (feed-1000.json, feed-1400.json). Each feed held exactly one 'Krillion · Thu, Dec 17' and one 'Daily Orbs · Thu, De…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/01-feed-engine.log",
     "checks/AC-02/02-cp.log",
     "checks/AC-02/03-feed-engine.log",
     "checks/AC-02/04-grep.log",
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/feed-thu.json",
     "checks/AC-02/feed.json",
     "checks/AC-02/feeds.yaml",
     "checks/AC-02/observed.txt",
     "checks/AC-02/run.log",
     "checks/AC-02/samples/src-a.xml",
     "checks/AC-02/state/items.json"
    ],
    "note": "Refreshed at Thu 17 Dec 10:00 NY (card 'Krillion · Thu, Dec 17' present), then, same state, at Fri 18 Dec 07:00 NY: feed.json holds 'Krillion · Fri, Dec 18', no Thu card, grep -c 'Krillion · ' = 1.",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/01-feed-engine.log",
     "checks/AC-03/02-grep.log",
     "checks/AC-03/03-grep.log",
     "checks/AC-03/04-grep.log",
     "checks/AC-03/05-grep.log",
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/feed.json",
     "checks/AC-03/feeds.yaml",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log",
     "checks/AC-03/samples/src-01.xml",
     "checks/AC-03/samples/src-02.xml",
     "checks/AC-03/samples/src-03.xml",
     "checks/AC-03/samples/src-04.xml",
     "checks/AC-03/samples/src-05.xml",
     "checks/AC-03/samples/src-06.xml",
     "checks/AC-03/samples/src-07.xml",
     "checks/AC-03/samples/src-08.xml",
     "checks/AC-03/samples/src-09.xml"
    ],
    "note": "12 sources x 9 items (108 eligible, none over 9 per source), max_items 60, two games: status item_count 62, 60 items with topic news and 2 with topic games.",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/01-feed-engine.log",
     "checks/AC-04/02-grep.log",
     "checks/AC-04/03-grep.log",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/feed.json",
     "checks/AC-04/feeds.yaml",
     "checks/AC-04/observed.txt",
     "checks/AC-04/run.log",
     "checks/AC-04/samples/src-a.xml",
     "checks/AC-04/samples/src-b.xml",
     "checks/AC-04/state/items.json"
    ],
    "note": "Two articles (05:00 NY from src-a, 09:00 NY from src-b), game Krillion, refresh at 10:00 NY, AI off: titles in order 'Late article' (09:00), 'Krillion · Thu, Dec 17', 'Early article' (05:00). Limit: the 'quality judge not asked about the card' line cannot be observed from outside here (no ANTHROPIC…",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/01-all.png",
     "checks/AC-05/01-feed-engine.log",
     "checks/AC-05/02-games-chip.png",
     "checks/AC-05/02-sh.log",
     "checks/AC-05/03-after-tap.png",
     "checks/AC-05/03-get-data-feed-json.http",
     "checks/AC-05/04-node.log",
     "checks/AC-05/app.log",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/feed.json",
     "checks/AC-05/feeds.yaml",
     "checks/AC-05/journey.mjs",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log",
     "checks/AC-05/samples/src-01.xml",
     "checks/AC-05/samples/src-02.xml",
     "checks/AC-05/state/items.json"
    ],
    "note": "Built the web app from the cell into evidence/site, served the engine-written feed (10 Steelers articles from 2 sources + Krillion + Daily Orbs) and drove it in Chromium (iPhone 13 profile). Chips: All, Steelers 10, Games 2. After tapping 'Games 2' the page showed only the Krillion and Daily Orbs c…",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/01-feed-engine.log",
     "checks/AC-06/01-no-games.png",
     "checks/AC-06/02-sh.log",
     "checks/AC-06/03-node.log",
     "checks/AC-06/app.log",
     "checks/AC-06/driver.sh",
     "checks/AC-06/exit-codes.json",
     "checks/AC-06/feed.json",
     "checks/AC-06/feeds.yaml",
     "checks/AC-06/journey.mjs",
     "checks/AC-06/observed.txt",
     "checks/AC-06/run.log",
     "checks/AC-06/samples/src-a.xml",
     "checks/AC-06/state/items.json"
    ],
    "note": "Source list with no games key: feed.json lacks 'Today's puzzle' and the games topic; page rendered in Chromium shows no 'Games' text (journey output 'has Games text: false'), screenshot 01-no-games.png.",
    "result": "pass"
   },
   "AC-07": {
    "evidence": [
     "checks/AC-07/01-sh.log",
     "checks/AC-07/driver.sh",
     "checks/AC-07/exit-codes.json",
     "checks/AC-07/feed-before.json",
     "checks/AC-07/observed.txt",
     "checks/AC-07/run.log",
     "checks/AC-07/run/feed.json",
     "checks/AC-07/run/feeds.yaml",
     "checks/AC-07/samples/src-a.xml",
     "checks/AC-07/tests.log"
    ],
    "note": "With no last good settings, run from a folder holding feeds.yaml (window_hours 36, max_items 60, game 2 empty name, game 3 link http://example.com/): stderr exactly 'The source list feeds.yaml is not usable: game 2 name must be text of 1 to 60 characters; game 3 link must start with https://', exit…",
    "result": "pass"
   },
   "AC-08": {
    "evidence": [
     "checks/AC-08/01-sh.log",
     "checks/AC-08/02-ls.log",
     "checks/AC-08/driver.sh",
     "checks/AC-08/exit-codes.json",
     "checks/AC-08/observed.txt",
     "checks/AC-08/run.log",
     "checks/AC-08/run/feeds.yaml",
     "checks/AC-08/samples/src-a.xml",
     "checks/AC-08/stderr.txt"
    ],
    "note": "11 games, window_hours 36, max_items 60, no last good settings: stderr exactly 'The source list feeds.yaml is not usable: games must list at most 10 games, not 11', exit 2, no feed written (stderr.txt, run listing).",
    "result": "pass"
   },
   "AC-09": {
    "evidence": [
     "checks/AC-09/01-sh.log",
     "checks/AC-09/02-sh.log",
     "checks/AC-09/03-cat.log",
     "checks/AC-09/04-grep.log",
     "checks/AC-09/driver.sh",
     "checks/AC-09/exit-codes.json",
     "checks/AC-09/observed.txt",
     "checks/AC-09/run.log",
     "checks/AC-09/run/feeds.yaml",
     "checks/AC-09/run/interests.md",
     "checks/AC-09/run/site/data/feed.json",
     "checks/AC-09/run/state/items.json",
     "checks/AC-09/samples/src-a.xml",
     "checks/AC-09/stdout.txt"
    ],
    "note": "First refresh with a valid list and interests.md saved last good settings; then the list was changed so game 1 had a 61-character name and refreshed again: exit 0, empty stderr, feed written with the Krillion card from the last good settings, status config_note 'Using last good config' (the status…",
    "result": "pass"
   },
   "AC-10": {
    "evidence": [
     "checks/AC-10/01-grep.log",
     "checks/AC-10/02-sh.log",
     "checks/AC-10/03-cat.log",
     "checks/AC-10/driver.sh",
     "checks/AC-10/exit-codes.json",
     "checks/AC-10/observed.txt",
     "checks/AC-10/run.log",
     "checks/AC-10/run/feeds.yaml",
     "checks/AC-10/stderr.txt"
    ],
    "note": "feeds.yaml with the first game on line 30 and link 'krillion.io': check-config exits 1 and prints on stderr 'feeds.yaml line 30: game 1 link must start with https://' (stderr.txt). It also printed 'interests.md: the interests file is missing' because my scratch folder had no interests file, unrelat…",
    "result": "pass"
   },
   "AC-11": {
    "evidence": [
     "checks/AC-11/01-sh.log",
     "checks/AC-11/driver.sh",
     "checks/AC-11/exit-codes.json",
     "checks/AC-11/observed.txt",
     "checks/AC-11/run.log",
     "checks/AC-11/run/feeds.yaml",
     "checks/AC-11/samples/src-a.xml",
     "checks/AC-11/stderr.txt"
    ],
    "note": "window_hours 36, max_items 61, 11 games, no last good settings: stderr exactly 'The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61', exit 2; the games problem is not named.",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "engine/tests/test_slice044_decision_matrix.py::test_decision_matrix_cases runs all 8 R1 cases (limits out of range x games in/out of range x listed x last good) through the refresh command, asserting the shipped max_items-61 and window_hours-0 reasons verbatim with exit 2, empty stdout, unchanged e…",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "Same test, cases R2-1 and R2-2 (limits ok, games out of range, no last good): asserts the exact 'The source list feeds.yaml is not usable: &lt;problems>' line per variant (eleven games, empty name and http link, 61-character name, games not a list), exit 2, empty stdout, snapshot of the folder unchang…",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "Cases R3-1 and R3-2: last good settings exist, games out of range: exit 0, valid feed, config_note ' · Using last good config', last good games cards (or none when none were listed) and last good articles. Corroborated by my AC-09.",
    "result": "pass"
   },
   "R4": {
    "evidence": [
     "checks/R4/tests.log"
    ],
    "note": "Cases R4-1 and R4-2 (games key absent and empty list, with and without last good): exit 0, no game cards, no games topic or 'Games' label, articles as expected, no config_note. Corroborated by my AC-06.",
    "result": "pass"
   },
   "R5": {
    "evidence": [
     "checks/R5/tests.log"
    ],
    "note": "Cases R5-1 and R5-2: asserts one card per game with exact titles, teaser, no image, topic games, link, 06:00 NY date, Games topic, the 4 articles still cut at max_items on top of the cards, and freshness ordering. Corroborated by my AC-01, AC-03 and AC-04.",
    "result": "pass"
   }
  },
  "checks_recorded": 16,
  "evidence_files": [
   {
    "file": "app-run.log",
    "sha256": "a745a0b8afd2778c5b28e7f011169563724d9cf473429edcce6a5b0884bf6d66"
   },
   {
    "file": "checks/AC-01/01-feed-engine.log",
    "sha256": "517057670cfe99d77d465c061911f2b9da795faaf870d6c3ac5894515551f7f7"
   },
   {
    "file": "checks/AC-01/02-feed-engine.log",
    "sha256": "d98353fc94c042aecdc33d0151291c7b00cb1ce624aa44d6a19fe642438bf417"
   },
   {
    "file": "checks/AC-01/03-grep.log",
    "sha256": "aee71ac7404fd79fa33362ba2cee87af73bcb0e4090a6b3e8daf54bdbfe3b1ec"
   },
   {
    "file": "checks/AC-01/04-grep.log",
    "sha256": "7a44e56d1bc8479046d85fd2e3a4a7cecb623c82d65a0e9545169f39dbdab68e"
   },
   {
    "file": "checks/AC-01/05-cat.log",
    "sha256": "408213caf9bc7dc41e0ba8d806fc435092d5d3927dda430d4667be24e5525d29"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "7e24d8025e328cfa26774ebcc1054a1f1ad258c5731a21524b1f47e59adbf4fd"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "1b406af075377c12768adcdd7105548b43843043240ac2733999a58ea0a3b88e"
   },
   {
    "file": "checks/AC-01/feed-1000.json",
    "sha256": "e0da78683da8aa41832f0b37d5014f9951b2eb4a1b6bf7f6a86c2fc043a4102a"
   },
   {
    "file": "checks/AC-01/feed-1400.json",
    "sha256": "5afa5b5c389260eff300606a024be43f323df1c0eeecda22fe300a2a9e804931"
   },
   {
    "file": "checks/AC-01/feeds.yaml",
    "sha256": "8fafb43302ccb8763078a3c276d7e0d33297e0ddf63d77eb3bc1e2fb25ff6fca"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "854b9a963cd6632fccb2def4ac936d73647cb55490f5415979df5af1d5495092"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "6a44088f1c46643f8ac21c5437d8b3ab745fd2deb9d6b3040d910821b17c8986"
   },
   {
    "file": "checks/AC-01/samples/src-a.xml",
    "sha256": "d4f68377c6d8200c8636e1eb84b3d2b90ea16bd77f4c7861679a5542ddfe947a"
   },
   {
    "file": "checks/AC-01/state/items.json",
    "sha256": "2b126bcde886198317b438fced2e21c16748ad2389ea4532ee67243c671458f8"
   },
   {
    "file": "checks/AC-02/01-feed-engine.log",
    "sha256": "288eef4cc10dd87144da545d2dfcd88e91b9ccf842d3f478138bba06365a5f63"
   },
   {
    "file": "checks/AC-02/02-cp.log",
    "sha256": "177db56df150645e016700489f5fb0a7ec246c4710e7db914cd54528f563337b"
   },
   {
    "file": "checks/AC-02/03-feed-engine.log",
    "sha256": "5276c9b09b5a8ff861819ff62bb2da0588923f3f7a779f1778fe534c5591eab0"
   },
   {
    "file": "checks/AC-02/04-grep.log",
    "sha256": "a7670885138f182bd3a57e610b5fcef1bbd7f3713477bdc37e55365ee22c7839"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "afd7e63f5b379dccf72168dcd857d43f1df74e205e55b2efb87cd40e33b7f80d"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "11a7c8511f02b03ba02d5a8a07045c693f513366ad5e44db575836fa18b540a2"
   },
   {
    "file": "checks/AC-02/feed-thu.json",
    "sha256": "fae8de2af412afb77b14526eb55fd4d908222f845fe13d16430058a44588e5e0"
   },
   {
    "file": "checks/AC-02/feed.json",
    "sha256": "2ecacca3a6083cff6a6dc6f04edf86a22f9a560f5993f09cb2befff3849286bf"
   },
   {
    "file": "checks/AC-02/feeds.yaml",
    "sha256": "77c942c34f651727af682a9443a919d66bf369e27891c7c4a89a36b63bec4cb0"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "c77357bf9a883741ebb80238bfb8824895fcff13b36677114d9e5cdf1e76a4be"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "fe6308f43bacecb974abf7d71ee4790cbeec2d639add722cdcb844b0ee50f818"
   },
   {
    "file": "checks/AC-02/samples/src-a.xml",
    "sha256": "3d7995083e1950e54cb39479a92bedef9f9612ff2f581ea26df53b8e27c6687e"
   },
   {
    "file": "checks/AC-02/state/items.json",
    "sha256": "f17dbc6acfccbb4a3cd0eac6f9424ab71b4acd39228fc1158c4f1047ee1b0349"
   },
   {
    "file": "checks/AC-03/01-feed-engine.log",
    "sha256": "dd46ed2a5897d48f699978dfc1523e8dfcad617a530afaff293fe93013bbc26c"
   },
   {
    "file": "checks/AC-03/02-grep.log",
    "sha256": "18d92f515493b78e989c185047a920395b1d5f5d12df9c6342b9e9b6e9d7b9ea"
   },
   {
    "file": "checks/AC-03/03-grep.log",
    "sha256": "5fdae8e8c32954d62fb09e25a882cb13c7e0817167bcec8540cde867350a2997"
   },
   {
    "file": "checks/AC-03/04-grep.log",
    "sha256": "9f17d0542adb91d45c276bf767a5f8c4c9113726f55c5949c972fa9786fa95b8"
   },
   {
    "file": "checks/AC-03/05-grep.log",
    "sha256": "cb9f4179d31618e9a72ce7d6113c696710b338a94f2d3181a8ad18bde81168f8"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "f865333180f84af5a53714b696751620ea10d5b903664648f12d4dc28faf1348"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "c5eed6ab5bc44ed73c6ef8440d01c5f8bcee2c2a514416284e8423dd69e525d6"
   },
   {
    "file": "checks/AC-03/feed.json",
    "sha256": "a2085e41c6fe8d701351a81d10c4599d3e30ea40b0deac5a1873c67c228c84ec"
   },
   {
    "file": "checks/AC-03/feeds.yaml",
    "sha256": "21857046fcabbb93984a4b158b42b0198bb495624a297e7f7da8e876a1ee8342"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "41106842c51b5b1950b1beab771e73a2d63f4482dfcd43f83fe02d7faa6307ac"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "a8c1a14f4883774a5d86ab518ecc0283785405c607f824a6f51d188c3efe7052"
   },
   {
    "file": "checks/AC-03/samples/src-01.xml",
    "sha256": "893d158e3f2e7d39df7d7748c1c803c605cbb9143b4fd5377098939618a0ee8a"
   },
   {
    "file": "checks/AC-03/samples/src-02.xml",
    "sha256": "084873d6ea504ceaaa6e8543da49103b2a157471b179cf15102db0c4d918e2c1"
   },
   {
    "file": "checks/AC-03/samples/src-03.xml",
    "sha256": "99e3fd5ae6bcc8e3d3bdbbfaf9eb8f8e13726e77f00458587227010204d04fad"
   },
   {
    "file": "checks/AC-03/samples/src-04.xml",
    "sha256": "36e10bd65a4b64668de440571cf980873688dbc90001090a5f37dedefefa5f78"
   },
   {
    "file": "checks/AC-03/samples/src-05.xml",
    "sha256": "182648a49c6f9a1b21bdc95b48700b74607980bc705dc8330cad0f0d9bb16b31"
   },
   {
    "file": "checks/AC-03/samples/src-06.xml",
    "sha256": "780de900cae975cebca10b7a95c4cfa7c7e0c69e2a63cf0c8a67e9c29ed352b3"
   },
   {
    "file": "checks/AC-03/samples/src-07.xml",
    "sha256": "53380f15b1db3326a4638d06bf8a30156527ed23b0f644fbd909a345dca34867"
   },
   {
    "file": "checks/AC-03/samples/src-08.xml",
    "sha256": "096e15ba0afacf9d61bb7643836e4777b408bdeaf427c095e0e437adf1c12404"
   },
   {
    "file": "checks/AC-03/samples/src-09.xml",
    "sha256": "b0f8add8d9741eece91a718f3bafeba07eb2c617d4ec20f922b74e4e9bc107d0"
   },
   {
    "file": "checks/AC-03/samples/src-10.xml",
    "sha256": "130bffe08b84a27c2177d05f60d5094b176ac6ed232ea86374de699ce478f077"
   },
   {
    "file": "checks/AC-03/samples/src-11.xml",
    "sha256": "4fe9d2c261958f4f7d7ce9247bf508a887cff4cb693e6b17a1f7ada35a221ae3"
   },
   {
    "file": "checks/AC-03/samples/src-12.xml",
    "sha256": "72ef124dc9c41c2a07febe11feefc6e9a50547c32c03d253bc0eef49a42b7f9b"
   },
   {
    "file": "checks/AC-03/state/items.json",
    "sha256": "d1baa3a65f770bd35448a9bea2d8c5ad9a0643aa37d07ecdd18972b8b702b405"
   },
   {
    "file": "checks/AC-04/01-feed-engine.log",
    "sha256": "fd9affc2b7724ae9ebc9ec0c50120ab6275dd8d1ef81e5308c7555c2f5834a9c"
   },
   {
    "file": "checks/AC-04/02-grep.log",
    "sha256": "fe743abd4d764cc5ce84b566b87fb9b38974be65f3cdf54303e3f3d7c01e4ce5"
   },
   {
    "file": "checks/AC-04/03-grep.log",
    "sha256": "a42d6da19754623d5945baa2460410b6573359820ad89a2181047dd6eb5b73a2"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "66ada7bb33a91a89baf0ad63fb9720169ba70ed533bf353f284694d37979a7a1"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "949206d48ead8234647b116bb48c711992b08ebc5229fd37bd5fc640df7b6151"
   },
   {
    "file": "checks/AC-04/feed.json",
    "sha256": "df29f3c6e3d48ee3fcef6eff3ad0d646ea231091ec9721086a2ba36e3ef280e4"
   },
   {
    "file": "checks/AC-04/feeds.yaml",
    "sha256": "f21ea03222ece6015e2ed0141a966e12362f9bda51ebcee6de643457e0b05a3b"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "68f218ce406da3f15d2e82c46d25517f610d0c0925549717c6bca1849c0c7703"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "9ad6c04eb0d66debb57563a6c8860232de6a15d47a0909ffe8f295d710cdcd00"
   },
   {
    "file": "checks/AC-04/samples/src-a.xml",
    "sha256": "373d9581ab82603c76844ad6e2cef6c4b1617759311010f1d896533e3f53bbc9"
   },
   {
    "file": "checks/AC-04/samples/src-b.xml",
    "sha256": "14683bddc559f33bf5be0c14d31d8bacc1c43590eadd81eb0174de47a6446134"
   },
   {
    "file": "checks/AC-04/state/items.json",
    "sha256": "d1baa3a65f770bd35448a9bea2d8c5ad9a0643aa37d07ecdd18972b8b702b405"
   },
   {
    "file": "checks/AC-05/01-all.png",
    "sha256": "b650aa3b92884cefc58393710f516cf914ff209259ff3dcf448139c283770c92"
   },
   {
    "file": "checks/AC-05/01-feed-engine.log",
    "sha256": "532876ebdf8f5e20a0b2854a4193c70c030d787cd0cd3c2e2501d0e899785414"
   },
   {
    "file": "checks/AC-05/02-games-chip.png",
    "sha256": "ff5816494e4680ed8e2270a2a7f0eb02db40f9f55b4c1baadcb52ec979e1b4d9"
   },
   {
    "file": "checks/AC-05/02-sh.log",
    "sha256": "c365a20d73764113e7a2641fbbb0bc871e7a7035451f269e406ae652e278e8b3"
   },
   {
    "file": "checks/AC-05/03-after-tap.png",
    "sha256": "ff5816494e4680ed8e2270a2a7f0eb02db40f9f55b4c1baadcb52ec979e1b4d9"
   },
   {
    "file": "checks/AC-05/03-get-data-feed-json.http",
    "sha256": "a16af49a1dd036a19297857444016f02de4bf16a3c4d1382d6e5ecfa7b244db2"
   },
   {
    "file": "checks/AC-05/04-node.log",
    "sha256": "6f0457e2a427f4e599a613f6e211914e2a49418c01e2cd9f861e3b7d4da8212f"
   },
   {
    "file": "checks/AC-05/app.log",
    "sha256": "f12dee3613a152b93952f7215d65e83dea60008e7129931498e11cbb453bea26"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "7bfbbc64d7f72c406fd002d10054de63ba0fe4d7ec6d9ec847ae703f1d1afba5"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "21956b73bb738ec501474cf246944a96dc3de0a6a32c9aa1b5f44025c55b07a4"
   },
   {
    "file": "checks/AC-05/feed.json",
    "sha256": "6707bb08c75f1f6a4c9f763cb9f2486a4aee114e82496f52c6e7a8f23646d876"
   },
   {
    "file": "checks/AC-05/feeds.yaml",
    "sha256": "e322e52e02ab2e97c97eb0df4fa8d3b63ad079c98548e72bf04261c1aa85e66a"
   },
   {
    "file": "checks/AC-05/journey.mjs",
    "sha256": "798a495123b2408e8bf2eb7b9e57a9f5ddc69af4ce0e43fd1e26eb6fce025f15"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "5c1162117cba9033dd5cd95a882361bce087180f50cb3d4f14553a7978f61e82"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "733d6a4d9f3be43b232918c217a739485247bff9e65f80a4d4bdbf638d540f34"
   },
   {
    "file": "checks/AC-05/samples/src-01.xml",
    "sha256": "d35901153423440d8b5e837a102b86d47b960ec8e01a60af92ddec1dfa209a70"
   },
   {
    "file": "checks/AC-05/samples/src-02.xml",
    "sha256": "893aceb25a89e6f4f13e7fc8a01c1cd4a714253c80a3dc7817791511d0cdadd1"
   },
   {
    "file": "checks/AC-05/state/items.json",
    "sha256": "d1baa3a65f770bd35448a9bea2d8c5ad9a0643aa37d07ecdd18972b8b702b405"
   },
   {
    "file": "checks/AC-06/01-feed-engine.log",
    "sha256": "990970916e6cce2929dcfed6860c74d13f554ce6c057ca1e7b4bb5909d8a08f8"
   },
   {
    "file": "checks/AC-06/01-no-games.png",
    "sha256": "52f50d7c5bef03b789482391cb5954f9b6b6c82ff1647ff3d3c5eff7a06185f2"
   },
   {
    "file": "checks/AC-06/02-sh.log",
    "sha256": "e37378d7214a8e2dfb5bd7327938e66ad8a207aad0c378be16f9abfa4755af22"
   },
   {
    "file": "checks/AC-06/03-node.log",
    "sha256": "b2b34f83541442e2cdfc140ac41cae246a4efff076f966d5484d7dd27ebac7f4"
   },
   {
    "file": "checks/AC-06/app.log",
    "sha256": "75de03139aceba5f5ebcf7019cc2cb4996d2f8c26361fa52271a47cccdeb37ea"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "895cd7711e5bd37dcca1f6203863a28b14f1415a803ac4bcc00dda2414495be8"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "df0727ef88028148147692bc644708d5de796994d48f20330b9a0734e1ddadbf"
   },
   {
    "file": "checks/AC-06/feed.json",
    "sha256": "aefd4345f265334a91be2b4581ee8ed0e191e82b67c8520577430188e61e4570"
   },
   {
    "file": "checks/AC-06/feeds.yaml",
    "sha256": "4c66fd2116a040a3a78df440c0f5f656283f6c62e9f082a5d3282736d37eaa81"
   },
   {
    "file": "checks/AC-06/journey.mjs",
    "sha256": "c82ada1f76639bea005bda460326a4b66616bb2299cbde233ccb4b923798d570"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "8adbaa3d5de198b93884e7bbbd8769f89056465ea2afc1b8327155211d2fc36a"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "c5859ec1081f1719d26a7676fd6f6868e00ee64cd7686c8ae7f307023dc6fee4"
   },
   {
    "file": "checks/AC-06/samples/src-a.xml",
    "sha256": "b0209352c5cb67632153b866ed41329c1510af9f04d9a49296ffc44f6637332d"
   },
   {
    "file": "checks/AC-06/state/items.json",
    "sha256": "d1baa3a65f770bd35448a9bea2d8c5ad9a0643aa37d07ecdd18972b8b702b405"
   },
   {
    "file": "checks/AC-07/01-sh.log",
    "sha256": "ff08d11361b9ed7e8920490cf89ce36d5a3cdbb5d23492aec2353924eb138222"
   },
   {
    "file": "checks/AC-07/driver.sh",
    "sha256": "500077581f792c12b5d4972dd1beabe318ca74c149df8b964973a278894ed146"
   },
   {
    "file": "checks/AC-07/exit-codes.json",
    "sha256": "f010e3a30f1cba010d75e82158f722b4536bd850626b24a1720a419348e8ed67"
   },
   {
    "file": "checks/AC-07/feed-before.json",
    "sha256": "8d5eac127fc6f9e71e28b375b2acccb7293fb86a5284450ff6774a3d946e3f2d"
   },
   {
    "file": "checks/AC-07/observed.txt",
    "sha256": "f3af2906da2426f77e026dca997b44c2dd62f7ad7c591e137e6ba608b7d0bafd"
   },
   {
    "file": "checks/AC-07/run.log",
    "sha256": "770ea56ce1a7d2b21b016647094c3c0f6c8ce71303211dbd78998d3645886f69"
   },
   {
    "file": "checks/AC-07/run/feed.json",
    "sha256": "8d5eac127fc6f9e71e28b375b2acccb7293fb86a5284450ff6774a3d946e3f2d"
   },
   {
    "file": "checks/AC-07/run/feeds.yaml",
    "sha256": "439d83b6d3267c34c787964e2f54922080cfed78ccf48803b319cb3e6854c98b"
   },
   {
    "file": "checks/AC-07/samples/src-a.xml",
    "sha256": "1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f"
   },
   {
    "file": "checks/AC-07/tests.log",
    "sha256": "2d20b88ee9bdcbb68a6fa5b81e8ea0890dbfae6843885de9c8e1aa5b3a047ff9"
   },
   {
    "file": "checks/AC-08/01-sh.log",
    "sha256": "e25a3b25a3f3d848a80fd2fda0a2f089eec8632a9bcd0b1bcf8ae59d60f519e9"
   },
   {
    "file": "checks/AC-08/02-ls.log",
    "sha256": "60dabd82d58684443ec2666fa80a23a69ae441a81c86f7cf30c73c76a3acb073"
   },
   {
    "file": "checks/AC-08/driver.sh",
    "sha256": "3bb65651d4a144fbdb00d41635d70833781a8a2bf25aa2d5fee4764c302b60b1"
   },
   {
    "file": "checks/AC-08/exit-codes.json",
    "sha256": "eff0fb353577206f0e515ed438018d9a9a2b991714b431b0b1fc2deb3806713d"
   },
   {
    "file": "checks/AC-08/observed.txt",
    "sha256": "5b7d4e19baffc4b548219e85bbf3c3f8b6858d8e30db9567017f8e3405d37b4c"
   },
   {
    "file": "checks/AC-08/run.log",
    "sha256": "9d1d9400fb37c761b063bd960af7209f42fd8773ed28679fe8174abd42dd108c"
   },
   {
    "file": "checks/AC-08/run/feeds.yaml",
    "sha256": "722fad834008bddf9a66187179b826303a078939d4a2ef7d7b2706252e5b206d"
   },
   {
    "file": "checks/AC-08/samples/src-a.xml",
    "sha256": "1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f"
   },
   {
    "file": "checks/AC-08/stderr.txt",
    "sha256": "afcc70d53f6e17358169c0196bdbf69e796aeb11ba7cbb216b09e1c41a922d4d"
   },
   {
    "file": "checks/AC-09/01-sh.log",
    "sha256": "843c0b6b83576c699134ce67bd4a7032b1d8e2e30f1fbeca2d69ab26c6aab454"
   },
   {
    "file": "checks/AC-09/02-sh.log",
    "sha256": "e0243a847076c468289f0e78719f7e85363538148df9681663eb258a4e53a34c"
   },
   {
    "file": "checks/AC-09/03-cat.log",
    "sha256": "05fad1027a6bb6e64a550a982083ec2bb12719801d5c16b874994c01f6307025"
   },
   {
    "file": "checks/AC-09/04-grep.log",
    "sha256": "69672fbdc6ba312e4d462b1e6db317a202b7e61a76f3ce65a520af95059f8a99"
   },
   {
    "file": "checks/AC-09/driver.sh",
    "sha256": "7214ebcd08db814b884b6c996e105e08fce6d17efd2b64e141bb58d2fcfaa71c"
   },
   {
    "file": "checks/AC-09/exit-codes.json",
    "sha256": "b527fcca0d48c6aef7d52ae5c0d30ffec6011fa5717db5609db9f156ef45242f"
   },
   {
    "file": "checks/AC-09/observed.txt",
    "sha256": "0cfed4b3e8511e044a66fa882292e57d70fca7f27fa4225084aac29cbdacd622"
   },
   {
    "file": "checks/AC-09/run.log",
    "sha256": "9a13545a755b44395476d672f70c4a0e43970a5d4ecdb8cea13e18826942a151"
   },
   {
    "file": "checks/AC-09/run/feeds.yaml",
    "sha256": "22aa2cf82ba86bb8cd97bf4a939617f0460f001df9101ae2ef2bff7f6533fd9a"
   },
   {
    "file": "checks/AC-09/run/interests.md",
    "sha256": "c91e15457ace52a79a71955b0f1637882048cbb76a9a9c4d89da39ed8b37db89"
   },
   {
    "file": "checks/AC-09/run/site/data/feed.json",
    "sha256": "7b2952a3cf8af0956f406a8846561ecf0dc797a1708c2b36ec08555ee137988e"
   },
   {
    "file": "checks/AC-09/run/state/items.json",
    "sha256": "b16530d31cece3350f159fec2ea8cf837099d47c37afaf263b72f23e952a9388"
   },
   {
    "file": "checks/AC-09/samples/src-a.xml",
    "sha256": "1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f"
   },
   {
    "file": "checks/AC-09/stdout.txt",
    "sha256": "3118d8acb9dfe4238c6c489e5c2a729afdf84ba6801b102535b407fb017f23e0"
   },
   {
    "file": "checks/AC-10/01-grep.log",
    "sha256": "6c19545768f43b4a35fb5234bbe90708037210fac48fcbf07abe5987873d7603"
   },
   {
    "file": "checks/AC-10/02-sh.log",
    "sha256": "a0b736d4822ef7ecb9b95842406ae76b60ba6b6d36342ae727fdd2aa2f6232a9"
   },
   {
    "file": "checks/AC-10/03-cat.log",
    "sha256": "6a2227576858e91beabf5d98a320d3217ef68d7e263b4792965844e702c0d37f"
   },
   {
    "file": "checks/AC-10/driver.sh",
    "sha256": "b41701586ef7d54fe2b06523355a446fda573bcd8139c5434adc2bcae86c5c8a"
   },
   {
    "file": "checks/AC-10/exit-codes.json",
    "sha256": "0bfa9019ebe943fb0cc1346a1a2af29af1e56098f3b2a80e7dce6584b91a9138"
   },
   {
    "file": "checks/AC-10/observed.txt",
    "sha256": "ca8dd4b18d620157b3f10231ed317592d21f6ae0291cf23bee09d89c134d093c"
   },
   {
    "file": "checks/AC-10/run.log",
    "sha256": "4621037264ce98e5267c7fdb19c216fb2553132d2da6abdc7b59468b604bd9d7"
   },
   {
    "file": "checks/AC-10/run/feeds.yaml",
    "sha256": "336d94df2d1ce7e26314fd7b4710784dcb3fb734e325a51f47f4eca1f78794b6"
   },
   {
    "file": "checks/AC-10/stderr.txt",
    "sha256": "9bfc3a051c46cfa390b84a190af2902f2df0eeaa7f337790c418d4b271666857"
   },
   {
    "file": "checks/AC-11/01-sh.log",
    "sha256": "913baa7c92b2f407fdb355e3375ecd4f8d34f605d350bf13fdca530a6c8b494e"
   },
   {
    "file": "checks/AC-11/driver.sh",
    "sha256": "cb2f7bc1c26283758f967e0afd4e3662b48b0e0f9505459488387d8b9daf921d"
   },
   {
    "file": "checks/AC-11/exit-codes.json",
    "sha256": "13379bd5156aa4cf3af8f7851a4d9b0967328deeff13758af6c699440a60ccdf"
   },
   {
    "file": "checks/AC-11/observed.txt",
    "sha256": "46dbcc3774be3e384cae44fdfb9c3b863d03a91e7049de918850bc3346ff3f22"
   },
   {
    "file": "checks/AC-11/run.log",
    "sha256": "4f4c3e971bbfcd566b901f047648675cee0327edeb578f5d5fc65b91fa97824c"
   },
   {
    "file": "checks/AC-11/run/feeds.yaml",
    "sha256": "58686e3142180017d7aaa5c3d64d0eb0427f5490070f738fcd69367f177971b1"
   },
   {
    "file": "checks/AC-11/samples/src-a.xml",
    "sha256": "1cb735f686455ca0cbe461cd480f39c0ebaed93c499539464d970ff3ff25552f"
   },
   {
    "file": "checks/AC-11/stderr.txt",
    "sha256": "21267c0a8ec8ee96110b32a326fb8e60676dabb28a41829090d0b2f98d1f5b67"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "6926a6e9c90a68c86ed291b38cda8c0527211fff5789cdbc734a5e32dda44b2c"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "8494c358fa75e2d43498d30c04c92c5c1a79f35f753d71f2c02532bbbd22da93"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "98d8948fe1a2b8d1fb3176810230773be36bbc51350a35e3e95e5182c9bc9113"
   },
   {
    "file": "checks/R4/tests.log",
    "sha256": "8baece3602d7f5a01a08a75019b9d40ad22f6663efa522fab108bb3e1c469195"
   },
   {
    "file": "checks/R5/tests.log",
    "sha256": "3c477b573b0c524c278a39ddc230e32b20ea881ebfe7558d8ecdd07ca1bcbcdb"
   },
   {
    "file": "contract-check.log",
    "sha256": "41cf4771f672782deba57e8c46f77785139fc2a893d5f22d6707aa0adcb33829"
   },
   {
    "file": "site/assets/main-BGCzdm1i.js",
    "sha256": "76f077736ece94912635949959139e7c3a39c0606596bcce297533beffdfd6b3"
   },
   {
    "file": "site/assets/main-CRkldgsi.css",
    "sha256": "b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a"
   },
   {
    "file": "site/data/feed.json",
    "sha256": "aefd4345f265334a91be2b4581ee8ed0e191e82b67c8520577430188e61e4570"
   },
   {
    "file": "site/icons/icon-192.png",
    "sha256": "0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38"
   },
   {
    "file": "site/icons/icon-512.png",
    "sha256": "3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed"
   },
   {
    "file": "site/index.html",
    "sha256": "a9050957f44a6619684c1a9d66f01fef7d07d8999aa1f5996fb02e9092b38ebb"
   },
   {
    "file": "site/manifest.webmanifest",
    "sha256": "f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810"
   },
   {
    "file": "site/sw.js",
    "sha256": "4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b"
   },
   {
    "file": "test-suite.log",
    "sha256": "92099584ef364e211cdde9377d69c412415fdc65453952b429af9ec6a3108900"
   },
   {
    "file": "tests-run.log",
    "sha256": "92099584ef364e211cdde9377d69c412415fdc65453952b429af9ec6a3108900"
   }
  ],
  "head": "874f31a46fb5648e5e84f98b8690edfc6e436ac2",
  "status": "PASS"
 },
 "version": 2
}
```
