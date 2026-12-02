# Affiliate marketing plan

**Created:** 2026-11-30 · **Updated:** 2026-11-30 · **Owner:** Josh · **Review by:** 2027-03-01

A living plan for earning modest, honest affiliate income from joshuapsteele.com, Steele Notes, and social posts. Claude and Codex both work from this file. It is a tracker, not a changelog: `git log` is the history of record.

> This repository is public, so this file is public. Keep earnings, account IDs other than public link tags, payout details, and anything about income in the private Obsidian vault, not here.

## How to use this file (agents read first)

1. Read `CLAUDE.md` for repo conventions, then this whole file.
2. Pick the highest unchecked task tagged **[agent]** whose blockers are cleared. Tasks tagged **[Josh]** need accounts, sign-ups, terms, money, or his judgment. Never do those, and never sign up for a program, accept terms, or enter credentials.
3. Do one task per commit or PR. Put the task ID in the commit subject, e.g. `affiliate: I2 add product shortcode`.
4. In the same commit, check the task off, move it to **Completed** with a one-line verification note (what you ran, what passed), and add any new decision to the **Decisions log**.
5. Only mark a task done after verifying it: `npm run verify` passes, and for template or content changes, a visual check in `npm run dev`.
6. Never publish, push, or send without Josh's explicit go-ahead for that change. Newsletter work always lands in Buttondown as a draft.
7. If a task turns out to need a decision, add it to **Open decisions** and stop rather than guessing.

## Goal and how we'll judge it

- **Goal:** turn existing reader intent into income without costing reader trust. Affiliate income should come from writing Josh would do anyway (reading lists, tools/DIY, running gear), not reshape what he writes.
- **Measures:** monthly earnings by program and by channel (site, social, newsletter, LinkLog); clicks per affiliate page. Recorded privately in the vault.
- **Decision point (2027-03-01):** compare three months of earnings against time spent. Keep, expand, or pare back. Josh earlier judged technical writing (OpenFGA/authorization) a more efficient side-income path, so this plan should stay low-effort unless the numbers say otherwise.

## Guardrails

These hold for every task.

- **No Amazon affiliate links in email.** Amazon's Operating Agreement does not allow Special Links in emails, offline promotions, PDFs, or email attachments. Plain, untagged amazon.com links are fine. To earn on an Amazon item, Steele Notes links to the post on joshuapsteele.com, and the post links to Amazon. `Publish: Newsletter` blocks tagged and short (amzn.to, a.co) Amazon links. Bookshop.org, Libro.fm, and Buttondown links are fine in email.
- **No RSS-to-email automation** of full-text posts while posts contain Amazon links (`showFullTextInRSS: true` in `hugo.yaml`).
- **Recommend only what Josh has used or read.** If something is listed but untried (e.g., hats he's testing), say so in the text.
- **No affiliate links on pastoral or prayer pages:** `prayers-for-the-sick`, `12-prayers-for-tough-days`, `prayer-of-st-thomas-aquinas-before-study`, sermons, wedding vows, death/grief pages, and similar.
- **Argument pieces** (theology, ethics, politics) default to plain, untagged links. Reading-list posts and book recommendations are fine. See Open decision D2 for existing links.
- **Disclose every program** on every page that uses it, and keep the build check covering it (see I3). Mark affiliate links `rel="sponsored"`.
- **Per-channel tracking IDs** for Amazon so channels can be compared. Every site or social account that carries Amazon links must be listed in the Associates account.

## Current state (snapshot 2026-11-30)

### Affiliate setup

- Amazon Associates only, tag `joshuapsteele-20`. About 111 content files contain Amazon links. The heaviest are `pages/recommended-tools-and-resources.md` (58), the women's ordination reading list (46), the Christianity and politics 2024 reading list (25), `/carry`, and the wish lists.
- Compliance tooling already exists: `layouts/partials/amazon_disclosure.html` (Associate statement), `layouts/_default/_markup/render-link.html` (inline `(paid link)` marker), `scripts/check-amazon-disclosures.py` (runs in `npm run build`), `scripts/check-amazon-links.py` (link health), and the `/amazon-purchases` pipeline in `scripts/amazon/`.
- Amazon is the only live program. Josh is signing up for Bookshop.org and Impact, and verification is pending on both platforms. Walmart has a separate program approval step through Impact.

### Traffic (Tinylytics, Oct 31 to Nov 30, 2026)

5,503 views / 5,025 unique (+70.7% / +79.1% vs. prior 30 days). Lifetime: 124,496 views.

| Page | Views/Unique | Affiliate links today | Buying intent |
|---|---|---|---|
| `/romans-13/` | 456/398 | Amazon (4) | Low |
| `/hyper-tough-hyper-stack-meme-tool-for-half-price/` | 335/330 | **None** (plain Walmart + Harbor Freight links) | **High** |
| `/14-characteristics-of-fascism/` | 211/191 | Amazon (3) | Low |
| `/bonhoeffer-on-stupidity/` | 193/156 | None | Medium (book) |
| `/what-color-is-my-parachute-the-flower-petal-exercise/` | 185/166 | Amazon (2) | High (book) |
| `/prayers-for-the-sick/` | 170/153 | None (keep it that way) | n/a |
| `/vintage-craftsman-table-saw/` | 106/87 | **None** | High |
| `/they-say-i-say-writing-templates/` | 74/44 | Amazon (1) | High (book; students) |
| `/finding-a-hat-for-my-big-bald-head/` | 69/64 | Amazon (6) | High |
| `/help-im-addicted-to-mini-toolkits-the-edc-tool-struggle-is-real/` | 54/46 | Amazon (8) | High |
| `/logos-bible-software-needs-an-mcp-server/` | 51/47 | None | Medium (Logos) |

Referrers: Direct 3,390; Google 1,341; Kagi 314 (Tinylytics flags as possible spam); DuckDuckGo 85; Bing 75; Facebook ~65; Micro.blog 34; Google Classroom 34; Threads 19. Tracked sources: Evergreen Recycler 79, chatgpt.com 77.

**Takeaway:** search, not social, drives readers. The money is in improving pages people already find through search and that carry buying intent, not in posting more links on social.

## Programs

Rates checked 2026-11-30. Recheck before relying on them.

| Program | Status | Network | Terms (approx.) | OK in email? | Next step |
|---|---|---|---|---|---|
| Amazon Associates | Live | Direct | Books 4.5%, most other categories 4%; 24-hr cookie | **Untagged links only** | P0.1, P0.2 |
| Bookshop.org | Sign-up in progress, verification pending | Direct (payouts via Stripe) | 10%; 48-hr cookie, last click | Yes | P0.3 |
| Buttondown referral | Not set up | Direct | 25% lifetime on referred paid accounts | Yes | P0.4 |
| Walmart | Impact sign-up in progress, verification pending | Impact | ~1–4% (rates not published by Walmart); ~3-day cookie | Check terms | P0.5 |
| Harbor Freight | No active sales program verified | FlexOffers listing inactive | Historical listing: 3.2%, 7 days | Unverified | Keep retailer links direct (R1) |
| Libro.fm | Later | Awin | 10% purchases, 30% first monthly membership; 30-day cookie | Yes | After traffic case is ready |
| Logos | Later | Impact | 10% subscriptions + renewals up to 3 years | Check terms | Only if Josh uses Logos (D3) |
| COROS / TrackBetter | Later | FlexOffers / direct | 7.2% / 10% | Check terms | After Dad of Steele posts are publishing |

## Tasks

### Phase 0: Accounts and baseline

- [ ] **P0.1 [Josh]** Record the Amazon Associates baseline (last 90 days: clicks, orders, earnings, by tracking ID) in the vault.
- [ ] **P0.2 [Josh]** Create per-channel Amazon tracking IDs: site (`joshuapsteele-20`), social/Micro.blog, LinkLog. Record the tag names (they are public) in this file under Programs.
- [ ] **P0.3 [Josh]** Finish Bookshop.org verification, fill in the storefront profile, and set up Stripe payouts. Add the public affiliate/storefront slug here.
- [ ] **P0.4 [Josh]** Turn on the Buttondown referral program, set the PayPal/Venmo payout, and add the public referral link here.
- [ ] **P0.5 [Josh]** Finish Impact verification, then apply to Walmart. Q1 can start once Walmart approves the application and provides a qualifying link. The Hyper Tough post is the #2 page during holiday tool-buying season.
- [ ] **P0.6 [Josh]** Confirm every site and social account carrying Amazon links is listed in the Associates account (joshuapsteele.com, social.joshuapsteele.com, links.joshuapsteele.com, Mastodon, Threads, Facebook).

### Phase 1: Infrastructure [agent]


### Phase 2: Pages that already get traffic and buying intent

- [ ] **Q1 [agent, blocked by P0.5]** Hyper Tough post: Walmart affiliate links, disclosure, and a short "where to buy" line near the top. Keep the Harbor Freight comparison honest (and see R1).
- [ ] **Q3 [agent, blocked by P0.3]** *Parachute* post: "get the current edition" link near the top, Bookshop first with Amazon as fallback.
- [ ] **Q4 [agent, blocked by P0.3]** Bonhoeffer on stupidity: Bookshop link to *Letters and Papers from Prison*.
- [ ] **Q5 [agent, blocked by P0.3]** *They Say / I Say*: confirm the current edition and add a Bookshop link beside the Amazon one.
- [ ] **Q7 [agent, blocked by P0.3 and Bookshop lists]** Reading lists (women's ordination, Christianity and politics 2024, Barth/Bonhoeffer): Josh creates the matching Bookshop lists, then the agent adds one "Get the whole list on Bookshop" link per post.

### Phase 3: Evergreen pages people search for

- [ ] **E1 [Josh decides, agent implements]** Consolidate dated gift guides (`fathers-day-gift-ideas-2026`, `birthday-wishlist-2025`) into evergreen URLs (e.g., `/gifts/fathers-day/`) that get updated each year. Preserve old URLs with aliases.
- [ ] **E2 [agent, blocked by P0.4]** Add the Buttondown referral link to `/colophon`, `/uses`, and `/subscriptions`, with disclosure.
- [ ] **E3 [agent, blocked by P0.3]** Link the Bookshop storefront from `/resources` and `/canon`.
- [ ] **E4 [later]** Dad of Steele gear page once that series is publishing (only gear Josh uses).

### Phase 4: Newsletter and social

- [ ] **N3 [Josh]** Social habit: share the joshuapsteele.com post, not raw affiliate links. If posting an Amazon link directly, use the social tracking ID from P0.2.

### Phase 5: Measure and decide

- [ ] **M1 [Josh + agent]** Monthly check (first week of the month): Josh records earnings per program/tracking ID in the vault. An agent can pull Tinylytics top pages and referrers and update the traffic snapshot above.
- [ ] **M2 [Josh]** 2027-03-01: decide keep, expand, or pare back. Record the decision in the log.

## Open decisions (Josh)

- **D2** Existing Amazon links in argument pieces (`you-cant-follow-jesus-and-hate-immigrants`, `what-is-fascism`, `romans-13`, etc.): leave, convert to Bookshop, or strip the tag?
- **D3** Do you use Logos now? (Decides whether to apply.)
- **D5** Gift guides: OK to move to evergreen URLs with aliases (E1)?

## Tinylytics click measurement (I5)

- The site's existing Tinylytics embed already supports Events by adding `events` to its query string. The Events dashboard requires an active plan or trial. No extra script is needed. [Tinylytics widget parameters](https://tinylytics.app/docs/widgets), [Event tracking](https://tinylytics.app/docs/analytics/events)
- Tag paid anchors with `data-tinylytics-event="affiliate.amazon"` (one name per program) and use Tinylytics path segments for page-level reporting. Start without event values. The automatic outbound mode groups clicks by destination host, so it mixes direct and affiliate links to the same store and splits Amazon across its short-link domains.
- Use beacon delivery if the test shows clicks getting dropped during navigation. Treat clicks as an estimate because middle-clicks and some browsers bypass collection. Use program reports for orders and earnings. [Tinylytics click delivery and reporting](https://tinylytics.app/docs/analytics/events#clicks-that-leave-the-page)

## Harbor Freight affiliate research (R1)

- FlexOffers lists historical terms of 3.2% on sales and a seven-day cookie, and says the program is currently unavailable. No active sales affiliate offer or current commission terms could be verified from public merchant or network sources. [FlexOffers program listing](https://www.flexoffers.com/affiliate-programs/harbor-freight-tools-affiliate-program/)
- Harbor Freight's official partnership page points to its Creator and Influencer Program. The public program describes product access, occasional review samples, and potential exposure. Keep direct Harbor Freight links in the toolkit comparisons until an active commission program is verified. [Harbor Freight partnership page](https://www.harborfreight.com/customer-support/marketing/partenering), [Creator and Influencer Program](https://creators.harborfreight.com/)

## Decisions log

- 2026-11-30: Plan created. Search-driven buying-intent pages come before social distribution. No Amazon links in email. No affiliate links on pastoral/prayer pages.
- 2026-11-30 (I1): Catalog entries use optional retailer fields. `used: true` requires documented firsthand use of the item or edition. `verified` records the identifier check date. Q2 accessories await D4, and Q7 uses whole-list links when the Bookshop lists exist.
- 2026-11-30 (I2): Use `{{< product "catalog-slug" >}}` beside the item name for books and gear. ASINs use the site's Amazon tag. Bookshop ISBNs and the current Walmart and other retailer URLs render as direct links. Amazon affiliate URLs share the existing paid-link marker and use `rel="sponsored noopener"`. I3 handles the other affiliate programs as they are added. D1 still governs book links on published pages.
- 2026-11-30 (I3): Hugo and the build check share [disclosure text and recognized URL patterns](../data/affiliate/programs.json) for Bookshop, Walmart, Libro.fm, and Buttondown. For referral URLs the site cannot classify, such as an opaque Awin link or a Buttondown referral, use an HTML link with `data-affiliate-program="libro"` or `data-affiliate-program="buttondown"` and `rel="sponsored noopener"`.
- 2026-11-30 (D6/I7): Josh approved affiliate-only Tinylytics Events. The existing embed uses `events` for explicitly tagged links. Reports use one `affiliate.<program>` event per program, with no event value. Add the matching `data-tinylytics-event` attribute when writing a paid link in raw HTML. After deployment, confirm that a paid click appears under Events for the source page. [Tinylytics event documentation](https://tinylytics.app/docs/analytics/events)
- 2026-11-30 (D1): Josh chose Bookshop.org as the primary link for book recommendations, with Amazon as a fallback.
- 2026-11-30 (D4/Q2): Josh identified nine restoration purchases. The saw keeps its original rip fence, and the parts list links to the hardware used to repair it and the post describing the work.
- 2026-12-02: Josh chose to allow plain, untagged Amazon links in Steele Notes. The Drafts newsletter actions now block only affiliate-tagged links and Amazon short links, which can't be checked for a tag. Affiliate Amazon links still stay on the site.

## Completed

- [x] **I1 [agent]** Seeded [the product catalog](../data/affiliate/products.yaml) with 21 Phase 2 items and editions. Verified the YAML fields, ISBN-13 checksums, ASIN formats, and retailer URL formats, and ran `npm run verify`.
- [x] **I2 [agent]** Added the [product shortcode](../layouts/shortcodes/product.html). `npm run verify` passed, a dev preview confirmed labels and disclosures, and an unknown slug failed the build with its source position.
- [x] **I3 [agent]** Added program disclosures and regression tests. `npm run verify`, post and note previews, and a byte-for-byte comparison of 109 existing Amazon disclosure blocks passed.
- [x] **I4 [agent]** Added `rel="sponsored"` to Amazon affiliate Markdown links. `npm run verify`, a dev preview, and a comparison of 550 sponsored links confirmed that URLs, text, and paid-link markers were preserved.
- [x] **I5 [agent]** Compared tagged and automatic outbound events against Tinylytics documentation and the existing embed. Recorded the implementation decision as D6. `npm run verify` passed.
- [x] **I6 [agent]** Added `check-external-links.py --affiliate-retailers` for Bookshop and Walmart links in built pages. The scoped audit verified five unique URLs across the site and a Bookshop test page. `npm run verify` passed.
- [x] **I7 [agent]** Added affiliate-only Tinylytics event tags and build validation. `npm run verify`, a dev preview, and a rendered fixture covering five programs and direct retailer links passed.
- [x] **Q2 [agent]** Added nine catalog-backed links to the Craftsman saw post, including the Ortis front switch. Verified the affiliate tags and disclosures in rendered HTML, the dev preview, the internal link audit, and `npm run verify`.
- [x] **Q6 [agent]** Added “What I'd buy today” boxes to the hat and EDC posts using their existing picks. The Amazon checker found no confirmed dead URLs among 12 checked. Six were inconclusive due to Amazon challenges. `npm run verify` and both dev previews passed.
- [x] **Q8 [agent]** Linked the Resources page to the Hyper Tough vs. ICON comparison and directly to the Craftsman restoration parts. Both destinations opened in the dev preview, and the internal link audit and `npm run verify` passed.
- [x] **Q9 [agent]** Added a short buying verdict to the top of the Hyper Tough vs. ICON comparison. The dev preview showed it above the recap, and `npm run verify` passed.
- [x] **E5 [agent]** Expanded the Resources fitness section with firsthand running and indoor cardio gear and links to existing fitness posts. The dev preview, internal link audit, and `npm run verify` passed.
- [x] **N1 [agent]** Blocked Amazon links before the issue builder saves a local draft and before Publish calls Buttondown. Mocked both Drafts actions and verified the clean Buttondown path still submits draft status. `npm run verify` passed.
- [x] **N2 [agent]** Added the optional Recs section with direct-link, disclosure, and site-link instructions. The mocked issue builder and `npm run verify` passed.
- [x] **R1 [agent]** Checked Harbor Freight and public affiliate-network listings, documented the inactive FlexOffers listing and Creator Program, and ran `npm run verify`.

## References

- Amazon Associates: [Operating Agreement](https://affiliate-program.amazon.com/help/operating/agreement), [commission rates](https://affiliate-program.amazon.com/help/node/topic/GRXPHT8U84RAYDXZ), [offline/email use](https://associates.amazon.ca/help/node/topic/GQ5CMSPVXBXSFDFV)
- Bookshop.org: [become an affiliate](https://bookshop.org/affiliates/profile/introduction), [program explainer](https://support.bookshop.org/en/support/solutions/articles/65000191390-can-you-explain-bookshop-org-s-affiliate-program-)
- Buttondown: [referral program](https://docs.buttondown.com/affiliate-program)
- Walmart: [affiliate FAQ](https://affiliates.walmart.com/faqs)
- Libro.fm: [affiliate program](https://libro.fm/affiliate), [earnings](https://support.libro.fm/support/solutions/articles/48001200239-how-much-do-libro-fm-affiliates-earn-)
- Logos: [how the program works](https://support.logos.com/hc/en-us/articles/20469836224397-How-the-Logos-Affiliate-Program-works), [apply](https://www.logos.com/apply-to-partner)
- COROS: [FlexOffers listing](https://www.flexoffers.com/affiliate-programs/coros-affiliate-program/); [TrackBetter partners](https://trackbetter.com/pages/partners)
