# news-image-20261129 — NOTES

Competition: news-image-20261129, "Sum up 29 November's world news in one image"
($100; 1st $20, 2nd $12, 3rd $6, 4th-10th $2, 11th-50th $1.20).
Opens 2026-11-29T00:00:00Z, closes 2026-12-01T00:00:00Z (Dec 1, 06:00 Dhaka).
Judge: z-ai/glm-5.3-flash, pairwise, no news feed — the image must name the
day and show dated, recognisable stories. Account: @rakib-hossain.
Kit: https://make.fun/c/news-image-20261129/kit
(bundle sha256 b86e69376891f9fcd4a7d2c9edf71f7640fea3d35cce9b273fe2f53e309d0894,
harness c66ba6ab82d1613bf660086cc740738c8f1627ca14e451a980e6b1a6afa588f9).
No local grade tool in this kit — the server grades every entry.

## Entry

`main.py` (Python 3.13 stdlib only: binascii, os, struct, zlib, math) draws a
1024x1024 newspaper front page with a hand-written 5x7 bitmap font and vector
icons, and encodes a deterministic PNG with zlib+struct. No network at run
time; all content is baked in. Output: `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`).

Layout: masthead "THE WORLD IN ONE DAY / SUNDAY 29 NOVEMBER 2026", lead story
(Spain votes, ballot-box scene), 12 region-tagged story cards (3 x 4) with a
vector icon each, a "THE DAY IN DATES" timeline strip (27-30 Nov), and a
sources footer. 15 stories referenced in total (13 in hero+cards, 2 more in
the timeline: Afghan school blast, Duterte trial).

## Stories used (all verified 29 Nov 2026 by web search)

Day summed up: Sunday 29 November 2026. Each story is dated with its event
date on the image; every story happened or was first reported 27-30 Nov 2026,
and all were in the news on 29 Nov 2026. An in-code audit (`audit()` in
main.py) enforces the date range 27-30 Nov 2026 and prints the check on
every run.

1. SPAIN VOTES — 29 Nov. Snap general election; 38.7m eligible; polls put
   Feijoo's People's Party ahead, Vox in sight of government. Sources:
   Reuters "Spain heads to polls with far-right in sight of power" (29 Nov),
   WIO, Turkiye Today, Tehran Times.
2. TAIWAN VOTES — 29 Nov. Local "9-in-1" elections + nuclear-power
   referendum; Taipei mayor re-elected in a tight race. Sources: AFP via
   Manila Times (29 Nov), CNA/Bernama.
3. MYANMAR STRIKES — 28 Nov, reported 29 Nov. About 60 killed in three days
   of air strikes; wedding venue in Moe Bye hit, 21 dead incl. 5 children.
   Sources: AFP via Dawn (published 29 Nov), Al Jazeera, Channel News Asia.
4. LA QUAKE M5.0 — 28 Nov, reported 29 Nov. M5.0 off Manhattan Beach,
   09:30 PT; 40+ aftershocks (M4.5 at 11:41 PT); Delta flight aborts LAX
   landing; no major damage. Sources: CNN, USGS, NY Post.
5. UKRAINE: DRONES — 29 Nov. Russian drone attacks kill at least 10
   civilians in Ukraine; Russia claims 1,246 Ukrainian drones downed.
   Sources: Qatar Tribune world page (29 Nov), Daily Telegraph NZ.
6. HORMUZ TENSIONS — 29 Nov. Iran says the Strait of Hormuz "will remain
   closed" until its conditions are met; US strikes an alleged Iran blockade
   runner. Sources: ANI/Desi Talk (29 Nov), Daily Telegraph NZ, The Hindu.
7. CANARY BOAT: 14 DEAD — 28 Nov, reported 29 Nov. 14 migrants found dead
   on a boat of about 100 off El Hierro; record 2,100 arrivals in one day
   on 25 Nov. Sources: EFE via Deccan Herald / Arab News (28-29 Nov).
8. PUTIN'S NEW SUB — 27 Nov, reported 28-29 Nov. Nuclear sub 'Perm'
   commissioned at Severodvinsk, first Zircon hypersonic-missile carrier;
   five more subs by 2030. Sources: AFP via Manila Times/Al Jazeera.
9. OPENAI v APPLE — 27 Nov, reported 28-29 Nov. OpenAI countersues Apple
   in San Jose (trade secrets, supplier pressure). Sources: Reuters via
   Tribune/CNA, BBC.
10. ISRAEL UNITY TALKS — 29 Nov. Eisenkot invites Netanyahu to
    unity-government talks after a rotating-PM offer. Source: The Hindu
    Morning Digest, 29 Nov 2026.
11. BRENTFORD 4-0 UTD — 28 Nov, reported 29 Nov. Brentford thrash Man Utd
    4-0 at Old Trafford on Pochettino's first home game. Sources: Premier
    League, BSN Live, Daily Telegraph NZ (29 Nov).
12. MESSI'S TITLE OVER — 29 Nov. Columbus Crew beat Inter Miami 1-0 (2-0
    series) to end Messi's MLS title defence. Source: BatBricks7 (29 Nov).
13. INDIA v NZ, DAY 3 — 29 Nov. Christchurch Test: India 206-8 reply to
    New Zealand's 356; Jurel 55 not out. Source: Reuters (29 Nov 00:18 UTC).
14. AFGHAN SCHOOL BLAST (timeline only) — 28 Nov, reported 29 Nov.
    Explosion near a school in Kunar kills 10, hurts 110, mostly children.
    Source: ANI (29 Nov).
15. DUTERTE TRIAL (timeline only) — opens 30 Nov, reported 29 Nov. ICC
    trial; prosecutors expect about 100 witnesses. Source: Manila Times
    (29 Nov).

Deliberately NOT used: stories dated before 27 Nov, and unverified claims
from low-quality aggregators (e.g. casualty figures that only appeared in
single-source roundups). Death tolls are given as reported ("about 60",
"at least 10", "14").

## Test results

- `MAKEFUN_OUTPUT_DIR=/tmp/news29a python3 main.py` → AUDIT OK, wrote
  entry.png, 29,796 bytes, 1024x1024, SIZE OK.
- Rerun to a second directory: byte-identical.
  sha256 `0a599cfee338b4bbde61224095af2b9ec354bb7e35dcb5043120f5091a24dbf8`
  (both runs). PNG signature and IHDR verified by parsing the file.
- Size 29,796 bytes <= 1,048,576. Dimensions 1024x1024 (max allowed).
- Imports: only stdlib (binascii, os, struct, zlib, math). No Pillow.
- Viewed the rendered PNG at full size and at a 300px downscale:
  - v1 flaws found and fixed: card body text overflowed card bottoms and
    overlapped the next row (bodies too long for 108px cards); timeline
    labels ran into each other; footer second line was clipped past 1024px.
  - v2: 12 cards (was 14) at 140px, bodies trimmed to <=4 lines, timeline
    labels shortened to <=22 chars, footer moved inside the canvas.
  - v3 (final): re-viewed full size — every card's headline and body sits
    inside its border, no clipped text; masthead, hero, timeline and footer
    all fully visible. At 300px the masthead, "SPAIN VOTES" hero headline
    and card structure stay readable; card body text is small at that size,
    as on any dense front page.
- Build history: main.py written in the first write, then revised in 4
  further edit messages across two run-view-fix cycles (never a single-write
  entry). No previous day's entry code was read or copied; all code is fresh
  in this session.

## Commit

Full 40-char commit sha of the local build commit (main.py, README.md,
LICENSE, .makefun/owner.json, and this NOTES.md's pre-sha text):
`da433f910f23af0a0a3f80339ffc807879ba1ceb`
Note: this NOTES.md line naming the sha was added after that commit, so the
coordinator should make a fresh commit when pushing to the GitHub repo; the
sha above identifies the entry code as built and tested here.

## For the coordinator (submit step — NOT done by this build)

- Do NOT run `makefun init/check/submit/bundle` from this session; the
  coordinator bundles and submits.
- Repo: ~/workspace/makefun/news-image-20261129/repo — contains only
  main.py, NOTES.md, README.md, LICENSE, .makefun/owner.json.
- Public GitHub repo must be owned by MDRAKIB222, created after
  2026-11-29T00:00:00Z, OSI license (LICENSE is the kit starter's MIT-style
  license, already in the repo).
- Claim file .makefun/owner.json names wallet
  FRYD9t2LqCzRGQDgY2AuqZr1F9nXmmy1V5gbax1e7EyL (@rakib-hossain).
- Bundle must include this session (the builder session) — it wrote main.py
  in 2+ write/edit messages with a run-revise cycle — plus the coordinator's
  own session handling per the standing bundle recipe.
