# Dec 2, 2026 X Signal Package (`outputs/dec-02-x-drops.md`)

**Prepared:** `2026-12-01` ~9:15 PM EST (America/Toronto) | **Target Publish Window:** `2026-12-02` Pre-Market / Pre-Dec-3 Catalysts  
**Node:** `x-signal-packager` (Subagent #5, Mission #1 — `frontier-intel-os`)  
**Epistemic Rule:** Every SEC-filed metric is explicitly separated from media-reported figures (`[REPORTED]`) and first-principles estimates (`[ESTIMATE]`). Zero contradicted premises carried forward.

---

## Premise Reconciliation Header (Zero-Escape-Hatch Audit)

| Premise / Narrative | Contradicted / Sloppy Version | Verified Ground Truth (Used Below) | Primary Provenance |
| --- | --- | --- | --- |
| **Anthropic (`ANT`) Market Cap** | `$1.42T` at `$110.76` | **`$1.480T` basic** post-greenshoe (`13.367B` shs @ `$110.76` Dec 1 close); `$1.464T` ex-greenshoe; `$1.387T` accounting-outstanding (ex-846.8M Public Benefit Fund); `18,253.54M` / `~$2.022T` fully diluted. `$1.42T` was stale Nov 30 (`$106.45`). | ANT Form 424B4 (2026-11-19) & Form 8-K (2026-11-25, full 147M greenshoe) |
| **ANT Q3 Loss vs. OpenAI Burn** | Conflating ANT GAAP net loss or treating OpenAI burn as SEC-filed | ANT Q3 SEC-filed: **`$16.96B` rev**, **`$(567)M` GAAP op loss**, **`+$2.5B` Adj op income (15%)**, `$(23.29)B` GAAP net loss (`$21.94B` non-cash FV mark). OpenAI **`$45B` (2026) / `$40B` (2027) burn (`$85B` 2-yr)** & **`$13.5B` Q3 loss** are **`[REPORTED]`** (private, not SEC-filed). | ANT FWP (2026-11-10) & 424B4; *The Information* / Reuters / *FT* (2026-12-01) `[REPORTED]` |
| **Tesla IVRVP Auto-Voting** | "Auto-votes Dec 3" or "guarantees M&A" | Applies **only post-Dec 3** (future meetings). **Option 1 ("All Matters")** auto-votes WITH Board on M&A (w/ pre-meeting reminder); **Option 2** excludes M&A/contested elections. Just **`~7%–8%`** non-Korean retail Option 1 enrollment offsets 100% of Korean drag `[ESTIMATE]`. | Tesla SEC No-Action Incoming Letter & Staff Relief (2026-09-29); DEFA14A (2026-10-19) |
| **Korean `$23.4B` TSLA Swap Tax** | "Flat 22% kills the vote" | **Structure-dependent:** Reverse triangular / HoldCo swap = **22% cashless CGT**; absorption/forward merger where TSLA ceases to exist = **up to 49.5% deemed dividend** (no loss offset); TSLA-survives = **0%** for TSLA holders (shifts to `$3.6B` Korean SPCX). Pre-record-date sell-ahead rotates `~55–57M` shares to U.S. merger arbs (`+52M` net YES swing). | KSD SEIBro (2026-11-30); Korean ITA Arts. 17(2)(4), 88(1), 94(1)(3)(c), 104(1)(12); MoEF `금융세제과-156` (2024) & `322` (2025); NTS `법령해석과-2549` (2020) |
| **SPCX Lockup & S&P 500 Gate** | "`328M` unlock" / "S&P bans dual-class" | Actual Dec 8 unlock ceiling = **`797.6M` Class A (`$109.7B` @ `$137.50`)** after Aug 4 `$175.50` test failed, with **zero Dec index-rebalance cushion**. S&P lifted its dual-class ban in Apr 2023; real risk is **June 4, 2026 anti-waiver precedent** (fails 12-mo seasoning until Jun 12, 2027 & current `-$2.76B` TTM GAAP NI; Q4 needs `>$413M` consolidated / `>$1,084M` common-attributable to turn FY26 positive) risking **`$115B–$137B`** forced TSLA passive outflow. | SpaceX 424B4 (2026-06-12), Q3 10-Q (2026-10-22); S&P DJI Methodology (Nov 2026) & Jun 4 ruling |
| **SpaceX.AI `<1yr` Payback vs. Anthropic 90-Day Exit** | "Anthropic walks = SpaceX stranded" OR "SpaceX is bulletproof" | **Two-cohort split:** **Cohort 1** (`~0.68–0.74 GW`, `$23–$25.3B` capex `[ESTIMATE]`, `$49.0B/GW/yr` EBITDA / `94.2%` margin) pays back in **`8.3` mos** pre-financing (`8.6` mos post-8.5% fin; `$45/W` stress = `9.7` mos; `~$30.6B` locked collections / `~$28.8B` net cash through earliest Apr 30 / Jun 30 exits fully recover capex). **Cohort 2** carries the duration cliff: Oct 24 8-K **`~$40B` Apollo 5-yr Vera Rubin lease** starting 1H 2027 against 90-day customer opt-outs. | ANT 424B4 (2026-11-19); SpaceX Q3 10-Q (2026-10-22), Oct 24 8-K (`tm2628247d1_8k.htm`) |
| **Control Rates & `55 ms` Watchdog** | "60 Hz Optimus cortex + 55 ms Tesla/Grok motor watchdog" | **`60 Hz` (`16.67 ms`)** is Groktimus PC desktop capture `[ESTIMATE]` (verified FSD = **`~36 Hz`**, est. Optimus VLA = **`~50 Hz`** over **`1 kHz` / `1–2 ms` ASIL-D MCU** hardware safety loop). **`~55 ms`** (`54.5 ms` med / `55.5 ms` P95) is **NVIDIA's Dec 1 Groq 3 LPX cognitive security benchmark** (Gemma 4 31B), NOT a motor watchdog; Grok Build's documented hooks currently **fail open** (`failClosed: false`). | NVIDIA Tech Blog (2026-12-01); `docs.grok.com/build/agents-window/hooks`; `@aelluswamy` (`2127840308893532219`); `@TeslaSI` (`2127839462671720813`) |
| **Kyber Galaxy vs. Cerebras** | Conflating into one launch | **Two separate Dec 1 GTC DC launches:** (1) Kyber Galaxy = SpaceX orbital Vera Rubin NVL72 (72 Rubin + 36 Vera, ~500 kg, 2027 target); (2) NVIDIA + Cerebras = terrestrial GB300 NVL72 prefill + CS-3 decode via Dynamo + KVPortal (RoCE RDMA). | NVIDIA Newsroom (2026-12-01, two separate releases); Cerebras PR (2026-12-01) |

---

## Deliverable (A): Lethal Short Receipt Drop — The `$85B` Burn vs. Silicon Commoditization Pincer

### Primary Copy (Ready to Ship Verbatim)

> Dec 1 put the entire AI profit-pool squeeze on one page.
>
> 1. **The P&L divergence:** Per *The Information* (Dec 1, reported — OpenAI is private and hasn't filed an S-1), OpenAI hiked its 2026 cash burn +80% to **$45B** and projects **$40B** in 2027 (**$85B** over two years), with a reported **$13.5B** Q3 loss on ~$35B full-year 2026 revenue, while the *FT* reports its pending round repriced down to **$20B at $1.25T**.
>
> Meanwhile, Anthropic's SEC-filed Q3 (Form 424B4 / Nov 25 greenshoe 8-K; **$1.480T** basic cap at Dec 1's `$110.76` close, `$1.464T` ex-greenshoe): **$16.96B** revenue in Q3 *alone* (~$67.8B annualized), **$(567)M** GAAP operating loss, and **+$2.5B** adjusted operating income (15% margin). Yes, GAAP net loss printed `$(23.29)B` — because **$21.94B (94%)** was a non-cash fair-value mark on convertibles/SAFEs from its own valuation rising.
>
> 2. **The floor just dropped underneath both:** Hours earlier at re:Invent, Amazon shipped open-weights **Ergo** (1.1T total / 55B active, 3:1 sliding-window attention cutting 1M-context KV cache 4x) GA on Bedrock/Trainium3 at **$1.00 / $0.03 cached / $3.00** per 1M tokens at **400+ tok/s** — plus **Trainium3SR** (HBM prefill + SRAM decode) hitting **2,200 tok/s** in preview. Ergo still trails Opus 5.5 on hard SWE quality (65.4% vs 85.3% on FMR-Bench), but completes tasks at **$1.41** (1/10th cost, 3.5x faster).
>
> 3. **NVIDIA's same-day counter:** At GTC DC, NVIDIA paired GB300 NVL72 (prefill) with **Cerebras CS-3** (decode) via open-source **Dynamo + KVPortal** (RDMA over RoCE) — turning SRAM decode chips into pluggable peripherals while keeping CUDA and prefill lock-in.
>
> AWS is attacking token margins from below. NVIDIA is modularizing the decode tier from the side. Any closed lab reportedly burning **$85B** over 24 months to defend $10–$25/M coding tokens is caught in a vice.

### Tactical Variant — Lethal One-Liner / Quote-Tweet (for QTs on OpenAI burn or re:Invent clips)

> *The Information* reports OpenAI raised its 2026–27 cash burn to **$85B** ($45B / $40B) with a reported $13.5B Q3 loss on $35B FY26 rev. SEC filings show Anthropic did **$16.96B in Q3 alone** with a **$(567)M** GAAP op loss (+$2.5B adj op income; 94% of its $23.3B GAAP net loss was non-cash convertible marks). The same morning, AWS dropped open-weights Ergo at **$1/$0.03/$3** (400+ tok/s, 2,200 tok/s on Trainium3SR preview) and NVIDIA opened Dynamo to Cerebras CS-3. The $85B burn isn't buying a moat — it's subsidizing a commodity curve.

### Zero-Escape-Hatch Defense Notes (Deliverable A)
- **Preempts "Anthropic lost $23.3B in Q3":** Explicitly calls out the `$21.94B` non-cash fair-value mark on convertibles/SAFEs from Form 424B4.
- **Preempts "OpenAI numbers aren't audited":** Explicitly tags OpenAI figures as *The Information* / *FT* Dec 1 reported (private company, no S-1).
- **Preempts "ANT cap is $1.42T / $1.46T":** Uses exact Dec 1 `$1.480T` basic cap (`13.367B` shs post-Nov 25 8-K greenshoe) and notes `$1.464T` ex-greenshoe so portal-checkers see why their screen lags.
- **Preempts "Ergo isn't Opus-tier":** Candidly cites FMR-Bench `65.4%` vs Opus 5.5 `85.3%` so engineers know the argument is $/completed-task margin compression, not benchmark cherry-picking.
- **Preempts "Trainium3SR isn't GA / Cerebras specs missing":** Explicitly tags Trainium3SR as preview and never fabricates unannounced Turbo pricing or GB300+CS-3 tok/s.

---

## Deliverable (B): Non-Consensus Institutional Alpha Thread — Hidden SpaceX–Tesla Merger Mechanics

### Primary Copy (7-Post Flagship Thread — Ready to Ship Verbatim)

**1/7**
Everyone on X is arguing SpaceX–Tesla (`SPCX` `$137.50` / `TSLA` `$424.46`, combined `$3.545T` basic cap) on vibes and headlines.

Zero 8-K has been filed yet (only Tesla's Oct 22 Q3 10-Q Special Committee disclosure + WSJ's Nov 29 report). The actual deal won't be decided by narratives — it will be decided by **four binding legal, tax, lock-up, and compute-payback mechanics** almost nobody is modeling.

Here are the filings and the math.

**2/7 — Mechanic #1: Tesla's >50%-of-ALL-Shares Gate & the Sept 29 SEC IVRVP Wildcard**
Under Tesla's Texas charter (§ 4.3(a)), a merger needs **>50% of ALL outstanding shares** (`>= 1,976.37M` YES on `3,952.73M` record shares). Every non-vote = NO. (In 2025, Tesla's supermajority-removal vote hit 73.6% turnout and *failed* at 39.4%.)

Enter Tesla's **Sept 29, 2026 SEC IVRVP no-action letter** (live via Oct 19 DEFA14A on ProxyVote/Say):
- Does **NOT** apply to the Dec 3 Annual Meeting — it activates for *subsequent* meetings (i.e., a 2027 merger vote; Dec 3 voters get prompted post-ballot to enroll).
- **Option 1 ("All Matters")** auto-votes WITH the Board on mergers (with a mandatory pre-meeting reminder & zero-cost override). **Option 2** explicitly carves out M&A.
- Because `423.74M` unearned 2025 CEO Award shares vote proportionally (`1.14x–1.18x` YES echo), **just ~7%–8% of non-Korean retail enrolling in Option 1 offsets 100% of Korean retail opposition** — *provided* Tesla uses Texas SB 29 (`TBOC § 21.4161`) so Musk can vote his `699.58M` shares (`17.70%`). If Musk abstains, even 35% IVRVP adoption fails (`47.2%` YES).

**3/7 — Mechanic #2: The `$23.4B` Korean Retail Tax Trap (22% vs. 49.5% vs. 0%) — and the Arb Paradox**
Per KSD SEIBro (Nov 30), Korean retail holds **$23.4B** of `TSLA` (~55M–57M shares, ~1.4% of Tesla, #1 overseas stock) + **$3.6B** of `SPCX`. Under Korean Income Tax Act Arts. 88/94 and binding MoEF rulings (`금융세제과-156` & `322` on Rocket Lab), U.S. IRC § 368 tax-free rollovers do **not** apply to Korean individuals.

What X is missing is the **three-way structural cliff**:
- **Reverse triangular / HoldCo swap** (TSLA swapped into SPCX): **22% cashless CGT** due next May (`$2.3B–$4.4B` tax bill depending on basis/ratio).
- **Forward / absorption merger** (Tesla ceases to exist): NTS (`법령해석과-2549`) taxes gain as a **deemed dividend** (`의제배당`) up to **49.5%** over ₩20M with zero capital-loss offset.
- **Tesla survives & acquires SpaceX:** **0%** immediate tax on `$23.4B` Korean TSLA (tax shifts to `$3.6B` Korean SPCX).

The counterintuitive twist: if Korean retail dumps ahead of the record date to avoid phantom tax, U.S. merger-arb desks buy those ~55M–57M shares and vote ~95% turnout / ~95% YES — flipping a feared drag into a **+52M net YES swing (+1.3% of TSLA)**. (Spain 19–30% and Italy 26% mirror Korea's CGT trap; Japanese brokers eject U.S. swap shares out of NISA/Tokutei accounts.)

**4/7 — Mechanic #3: The Dec 8 `$109.7B` Lock-Up Cliff & S&P 500 Waiver Asymmetry**
Ignore trackers citing `328.4M` shares: `SPCX` failed the Aug 4 `$175.50` early-release test (`$108–$125` closes), so SpaceX's Form 424B4 unlocks **up to 797.6M Class A shares ($109.7B at $137.50, 5.87% of shares, 7.3x 30D ADV)** after close **Dec 8** (first full session Dec 9). It is a contractual cap — not forced selling — and Musk's ~6.1B–6.4B / extended 7.8B stay locked until June 12, 2027. Still, December Russell/S&P TMI rebalance cutoffs fell *before* Dec 8: **zero automatic index cushion in December**.

And stop saying "S&P 500 bans dual-class." S&P lifted that ban in April 2023. The real risk is **S&P's June 4, 2026 refusal** to fast-track mega-cap IPOs: `SPCX` fails 12-month seasoning (until June 12, 2027) and current TTM GAAP NI (`-$2.76B`, though Q4 only needs `>$413M` consolidated / `>$1,084M` common-attributable GAAP NI to turn FY26 positive). If `SPCX` acquires `TSLA` before seasoning/GAAP clears and S&P's Committee declines a discretionary M&A waiver (Methodology p. 270), deleting `TSLA` forces **$115B–$137B** in direct passive S&P 500 selling (vs. ~$45B–$110B passive buying if waived, partly offset by `-$10B` to `-$14B` `QQQ`/NDX cap selling).

**5/7 — Mechanic #4: SpaceX's `<1-Year` Cohort 1 Payback Flips Anthropic's 90-Day Clause...**
Anthropic's Nov 19 424B4 revealed up to **$120.5B** in SpaceX.AI compute deals (`~$3.1B/mo` at Dec 2026 full delivery), non-cancelable only through **Jan 2027** and **Mar 2027**, then **mutual 90-day written notice** (earliest exits: **Apr 30 / Jun 30, 2027**). SpaceX's Q3 10-Q shows unnamed Customer B = **34.5% of Q3 revenue ($5.03B)** (reported by Bloomberg as Anthropic).

Bears think Anthropic holds a kill-switch over SpaceX's existing fleet. Check the unit economics:
- At SpaceX's disclosed `$52/W/yr` pricing, `$3.0B/GW/yr` OpEx (`$49.0B/GW/yr` cash EBITDA / `94.2%` margin), and `~$34B/GW` all-in capex `[ESTIMATE]`, **Cohort 1 payback is 8.3 months pre-financing** (`8.6` months post-8.5% financing; even at `$45/W/yr` stress, `9.7` months — still `<12 mo`).
- Cumulative locked collections through earliest exits (Apr 30 / Jun 30, 2027) total **~$30.6B gross (~$28.8B net cash)** — **fully recovering `$23.0B–$25.3B` of dedicated Cohort 1 capex (`~0.68–0.74 GW`) BEFORE Anthropic can exit.**
- Past Q2 2027, SpaceX owns paid-for GPUs and holds the call option to re-price Anthropic or reclaim capacity for Grok-5 / Optimus.

**6/7 — ...But Exposes the Real Balance-Sheet Trap: The `$40B` Cohort 2 Duration Cliff**
Cohort 1 is safe. **Cohort 2 is where the real leverage sits.**

SpaceX's **Oct 24, 2026 Form 8-K** binds it to a **~$40B Apollo 5-to-5.25-year Vera Rubin GPU finance lease** commencing **1H 2027** (stacked atop `$35B–$40B` Q4 capex, `$38.8B` Q3 debt/leases incl. `$12.9B` Valor debt at ~10.9%, and `$25.6B` unconditional 2027 obligations).
- If spot compute stays `$55/W/yr`: ~10-month payback.
- If Anthropic exits Apr–Jun 2027 *as* AWS Trainium / Google TPU / Helios flood supply and spot slides to **`$25–$35/W/yr`**: Cohort 2 payback stretches to **17–26+ months** against fixed 5-year lease payments.

That is the under-discussed capital-structure logic for merging with Tesla (`$45.4B` cash, `$30B` Sept 29 credit facility — watch its **2-of-3 Investment Grade** covenant with Moody's at `Baa3` — and an internal Optimus/FSD compute sink). Bonus modeling wrinkle: enforcing contractual Change-in-Control forfeiture on Tesla's `423.74M` unearned 2025 Award shares (accounting for Tranche 1 net vesting above `$2.0T`) shifts the 50/50 economic reverse-takeover threshold from **3.436x** up to **~3.834x** — letting SpaceX offer **3.7x (~$509)** while keeping a **50.9%** economic majority.

**7/7 — The 44-Day Clock to Watch (Dec 3 -> Jan 19)**
Every piece collides inside six weeks:
- **Dec 3:** Tesla AGM turnout vs. 2025's `73.6%` baseline + post-ballot IVRVP Option 1 launch.
- **Dec 8–9:** `SPCX` `797.6M`-share lockup expiry (does `SPCX` hold `>=$128` or crack `<$120`, forcing a VWAP collar or post-Dec-15 signing?).
- **Jan 10 / 12 / 19:** If lockup volatility pushes signing into January, the deal walks into Beijing's **Jan 10** MOFCOM rare-earth suspension expiry + **Jan 19** Texas Gov.-elect Gina Hinojosa's datacenter moratorium & AG-elect Nathan Johnson's Ch. 15 antitrust CID authority (which Texas SB 29 does *not* shield).
- **Jan 19 (est. Q4 10-K) & Jan/Mar 2027:** SpaceX clearing `>$413M` consolidated / `>$1,084M` common-attributable Q4 GAAP NI (turning TTM GAAP positive) + whether Anthropic serves 90-day notice into the Apollo Cohort 2 ramp.

### Tactical Variant — Flagship Single-Post Hook (for X Article / Pin)

> Everyone is debating SpaceX–Tesla on headlines. Four buried SEC/tax mechanics actually run the board: (1) Sept 29 SEC IVRVP Option 1 (activates post-Dec 3; just ~7%–8% non-Korean retail opt-in offsets 100% of Korean drag, while Option 2 carves out M&A), (2) Korea's `$23.4B` TSLA tax cliff (22% CGT on reverse swap, **up to 49.5% deemed dividend** if TSLA ceases to exist, 0% if TSLA survives — plus the arb sell-ahead YES boost), (3) Dec 8's `797.6M`-share (`$109.7B`) SPCX lockup with zero Dec index cushion colliding with S&P's June 4 anti-waiver precedent (`$115B–$137B` deletion risk), and (4) SpaceX's `8.3` mo pre-financing (`94.2%` EBITDA; `9.7` mo at `$45/W`) Cohort 1 payback fully recovering capex before Anthropic's Apr/Jun 2027 exit — contrasted against the Oct 24 8-K **`$40B` Apollo 5-yr Cohort 2 duration cliff**. Full breakdown below.

---

## Deliverable (C): Sharp Pre-Dec-3 Technical Call — The `Grok Bot 1.6.0 -> Optimus` Event-Driven Control Handoff

### Primary Copy (Ready to Ship Verbatim)

> **Pre-Dec-3 Technical Call:** SpaceXSI and TeslaSI just put all three architectural pieces of an **event-driven `Grok Bot 1.6.0 -> Optimus` control handoff** on the public record in 46 days — and almost nobody connected the control-theory dot.
>
> **The verified receipts:**
> 1. **Oct 16, 2026 (6:13 PM EDT) — Michael Truell (`@mntruell`, AI Products @ SpaceXSI, `x.com/mntruell/status/2111218918362861958`):** *"There is a long road to a bot that 'just works' (in the limit, it should be able to handle things in the physical world). More to come."*
> 2. **Nov 30 – Dec 1, 2026 — Grok Bot `1.4.0` & `1.6.0` (`grok.com/product/bot/changelog`, desktop/main — not the stale `1.3.0` x.ai page or Sept iOS `1.6.0`):** `1.4.0` shipped event-triggered routines (HTTP Webhooks + SaaS triggers + bounded autonomous execution) killing polling-loop burn. `1.6.0` hardened state-machine reliability: **cooldown event buffering** (stall/retry events arriving during cooldown fire on expiry instead of dropping or storming), blocked-source isolation, stale-routine auto-pause, disconnect state reconciliation, and token auto-recovery.
> 3. **Dec 1, 2026 (1:57–2:00 PM EST) — `@TeslaSI` (`2127839462671720813`) & Ashok Elluswamy (`@aelluswamy`, `2127840308893532219`):** Live **Groktimus** Diablo IV stream — a joint SpaceXSI <> TeslaSI model taking raw video pixels in and outputting raw mouse/keyboard actions end-to-end using *"the same techniques as Tesla self-driving and Optimus."*
>
> **Why this has to be a dual-rate asynchronous handoff (not one monolithic loop):**
> Pure end-to-end visuomotor policies have a short sensory horizon and trap in **sparse-reward limit cycles** (stuck on a dungeon dead-end, UI modal, or jammed factory part where local visual gradients vanish). Polling a cloud LLM every frame burns 60x compute and blows the frame deadline.
>
> **Keep the control-rate & watchdog physics straight** (don't fall for Twitter conflations):
> - **Tier 0B (Hard Safety MCU — `1 kHz` / `1–2 ms`):** Deterministic C/FPGA ASIL-D heartbeat cutting H-bridges/brakes. **Never an LLM.**
> - **Tier 0A (Edge Visuomotor Cortex):** Groktimus desktop video capture runs at **`60 Hz` (`16.67 ms`)** `[ESTIMATE]`; verified Tesla FSD camera rate is **`~36 Hz` (`27.8 ms`)** on AI4 (where FSD v15's 3B encoder + 1B Reality View already saturate INT8-only AI4 with 28-step emulated softmax — why AI5, ~Apr 2027, is reserved for Optimus/DCs); Optimus Gen 3 VLA is estimated at **`~50 Hz`** (16-action chunks / ~320 ms) over 20–200 Hz whole-body MPC.
> - **Tier 1 (Cognitive / Tool-Call Gate — `~55 ms` class):** Note the exact provenance — **`~55 ms`** (`54.5 ms` median / `55.5 ms` P95) is **NVIDIA's Dec 1 Groq 3 LPX cognitive security benchmark** (Gemma 4 31B gating LLM tool calls across 128 LPUs), **not** a Tesla motor watchdog. And candidly: Grok Build's documented hooks today default to **fail-open** (`failClosed: false`) with 5s–600s timeouts — a real security/containment gap (after Oct 29's marketplace SSH backdoor & Nov's 35,578 open `.grok.me` apps) that SpaceXSI *must* close before bridging cloud agents onto physical actuators.
> - **Tier 2 (Deliberative Event Cortex — `0.05–1 Hz`):** When the edge loop detects a latent-state stall or OOD fault, it fires an async **HTTP Webhook** into **Grok Bot 1.6.0** (cooldown-buffered, non-blocking) + **Grok Build** to synthesize a new subgoal or recovery skill and atomically double-buffer it back into the edge goal latch.
>
> **Falsifiable signposts (Dec 3 – Dec 8, 2026):**
> 1. **Dec 3 AWS re:Invent Technical Keynote (Diamant/Wood):** Trainium3SR's `2,200 tok/s` Ergo Turbo turns out to rely on multi-chip SRAM sharding + DSpark speculation (not a single-tray >=640 GB pure-SRAM die at <=$3/M) — proving SRAM-speed cognitive gating stays a specialized tier, not free general compute.
> 2. **Dec 3 Tesla Annual Meeting:** Watch for Musk/Ashok framing Groktimus + AI5 (~Apr 2027) as the shared Optimus/computer-use backbone — while **omitting** local-AI4 latency/FPS on Dec 1's Diablo IV stream (which also had human teammates playing alongside).
> 3. **Dec 3–8 audit window:** **No public Groktimus API or native AI4-to-Grok-Bot video webhook bridge ships before Dec 8**, and any revealed Dec 1 stream hardware is cloud/DC GPU-assisted rather than single-board local AI4 running 60 Hz pixels + deliberative strategy.
> 4. **Dec 7 `@Cursor -> @Build` cutover:** SpaceXSI enforces `@Build` across Slack/GitHub/Linear/Jira without reinstating OpenAI models; watch whether enterprise CISO friction forces default `failClosed: true` hooks.

### Tactical Variant — Short Pre-Dec-3 Quote-Tweet (for QTing Ashok's Dec 1 Groktimus post)

> Connect three receipts before Dec 3:
> - Oct 16 (`@mntruell`, SpaceXSI): *"in the limit, [Bot] should be able to handle things in the physical world"*
> - Nov 30–Dec 1 (`Grok Bot 1.4.0/1.6.0`): event-triggered HTTP webhooks + cooldown event buffering (no polling burn)
> - Dec 1 (`@aelluswamy` / `@TeslaSI`): Groktimus end-to-end pixels-in -> HID out using FSD/Optimus techniques
>
> Prediction: they're wiring an **async dual-rate handoff** — edge visuomotor loop (`~36 Hz` FSD / est. `~50 Hz` Optimus VLA over `1 kHz` ASIL-D safety MCU; `60 Hz` is desktop capture) fires stall/OOD webhooks up to Grok Bot 1.6.0 so cloud deliberation breaks sparse-reward limit cycles without blocking motor frames. Caveats to keep honest: `~55 ms` is NVIDIA's Dec 1 Groq 3 LPX cognitive gate (not a motor watchdog), Grok Build hooks still fail open (`failClosed: false`), and Dec 1 omitted Groktimus's hardware/FPS/latency. Prediction test: no public Groktimus-to-Bot webhook bridge ships before Dec 8.

---

## Source & Citation Appendix

### Primary SEC Filings & Regulatory Records
1. **Anthropic, PBC — Form 424B4 (2026-11-19):** Accession `0001628280-26-074944` (`anthropicpbc-424b4.htm`) — IPO share counts, Q3 2026 financials, verbatim SpaceX.AI LLC up-to-`$120.5B` / `~$3.1B/mo` / Jan & Mar 2027 + 90-day cancellation clause.
2. **Anthropic, PBC — Form 8-K (2026-11-25):** Accession `0001628280-26-075973` (`ant-20261119.htm`) — full `147,000,000`-share greenshoe exercise (`13,366,642,276` legally outstanding shares).
3. **Anthropic, PBC — Form FWP (2026-11-10):** Accession `0001628280-26-072949` (`anthropicpbc-fwpipowebsi.htm`) — Q3 `$16,956M` rev, `$(567)M` GAAP op loss, `+$2.5B` Adj op income, `$(23,291)M` GAAP net loss (`$21,936M` non-cash FV loss).
4. **Space Exploration Technologies Corp. (`SPCX`) — Form 424B4 (2026-06-12):** Accession `0001628280-26-042639` — IPO terms (`$135`), Dec 8 `797.6M` Class A lockup ceiling & Aug 4 `$175.50` test, June 12, 2027 extended lockup.
5. **SpaceX — Form 10-Q for Q3 2026 (2026-10-22):** Accession `0001628280-26-066880` (`spcx-20260930.htm`) — `13,581,063,709` shs (`8,246.54M` Class A + `5,334.52M` Class B), Q3 `$14,575M` rev, `+$4,404M` GAAP NI (`-$413M` 9M / `-$1,084M` common-attributable / `-$2,760M` TTM), Customer B = `34.5%` Q3 rev (`$5.03B`), `$38.84B` debt/leases.
6. **SpaceX — Form 8-K (event date 2026-10-24):** Accession `0001104659-26-118614` (`tm2628247d1_8k.htm`) — `~$40B` Apollo 5-to-5.25-year GPU master finance lease commencing 1H 2027.
7. **Tesla, Inc. (`TSLA`) — Form 10-Q for Q3 2026 (2026-10-22):** Accession `0001628280-26-066775` (`tsla-20260930.htm`) — `3,952,757,946` shs, Special Committee disclosure, `$2B` SpaceX stake (`$2.865B` carrying), Sept 29 `$30B` credit facilities (Ex. 10.1–10.3, 2-of-3 IG covenant).
8. **Tesla, Inc. — Form DEF 14A & DEFA14A (2026-10-19):** Accessions `0001104659-26-116700` & `0001104659-26-116716` — `3,952,730,153` record shares, Musk `699.58M` (`17.70%`), `423.74M` unearned 2025 Award CIC forfeiture & proportional-voting rules, Dec 3 Annual Meeting, live IVRVP rollout.
9. **Tesla SEC IVRVP No-Action Relief (2026-09-29):** `https://www.sec.gov/files/corpfin/no-action/tesla-inc-092926-incoming-letter.pdf` — Rules 14a-3(a), 14a-4(d)(2)/(3)/(f), 14a-6(o), 14a-10, 14a-12(a); Option 1 ("All Matters") vs. Option 2 (ex-M&A/contested); post-Dec-3 scope.
10. **S&P Dow Jones Indices Methodology (Nov 2026, pp. 217, 256–270) & June 4, 2026 Consultation Decision:** Multi-class eligibility (lifted Apr 2023), 12-month seasoning, 4Q GAAP profitability, discretionary M&A waiver.

### Statutory Tax, Market & Custodial Sources
11. **Korea Securities Depository (KSD / SEIBro, 2026-11-30):** Reported via *Chosun Ilbo* (2026-12-02) — `$23.4B` Korean `TSLA` + `$3.6B` `SPCX`.
12. **Korean Tax Statutes & Binding Rulings:** Income Tax Act Arts. 17(2)(4), 88(1), 94(1)(3)(c), 104(1)(12); Local Tax Act Art. 103-3; MoEF `기획재정부 금융세제과-156` (2024-03-14) & `322` (2025-08-21, Rocket Lab); NTS `법령해석과-2549` (2020-08-07, deemed dividend up to 49.5%).
13. **Dec 1, 2026 Official Closes:** `TSLA` `$424.46`, `SPCX` `$137.50`, `ANT` `$110.76` (Nasdaq / Yahoo Finance / StockAnalysis).

### Vendor, Silicon, Control & X Primary Receipts
14. **Amazon Ergo & Trainium3SR (2026-12-01):** `aboutamazon.com/amazon-ergo`, `aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip`, `docs.sglang.io/cookbook/autoregressive/Amazon/Ergo`, CNBC Peter DeSantis interview (2026-12-01).
15. **NVIDIA + Cerebras Dynamo / KVPortal & Kyber Galaxy (2026-12-01):** `nvidianews.nvidia.com` (two separate releases), `cerebras.ai/press-release/cerebras-and-nvidia-collaborate-to-accelerate-agentic-inference`.
16. **NVIDIA Groq 3 LPX Cognitive Security Benchmark (2026-12-01):** `developer.nvidia.com/blog/reduce-decision-model-latency-for-agent-security-with-nvidia-groq-3-lpx/` (`~54.5 ms` median / `55.5 ms` P95 on Gemma 4 31B).
17. **Grok Bot `1.4.0` / `1.6.0` & Grok Build Docs (2026-11-30 & 2026-12-01):** `grok.com/product/bot/changelog`, `docs.grok.com/grok-bot/routine-triggers`, `docs.grok.com/build/agents-window/hooks` (`failClosed: false`), `grok.com/news/cursor-is-now-grok-build` (`@Cursor -> @Build` Dec 7 cutover); Claroc GhostShares blog (Nov 2026) & Cursor Security Notice (2026-10-29).
18. **Primary X Receipts:** Michael Truell (`x.com/mntruell/status/2111218918362861958`, 2026-10-16 6:13 PM EDT), `@TeslaSI` (`2127839462671720813`, 2026-12-01 1:57 PM EST), Ashok Elluswamy (`x.com/aelluswamy/status/2127840308893532219`, 2026-12-01 2:00 PM EST).
19. **Reported-Only Media Sources (Explicitly Tagged `[REPORTED]`):** *The Information* / Reuters / PYMNTS (2026-12-01 — OpenAI `$45B`/`$40B` cash burn, `$13.5B` Q3 loss, `$35B` FY26 rev); *Financial Times* (OpenAI `$20B @ $1.25T` round); *WSJ* (2026-11-29 — SpaceX–Tesla merger talks); Bloomberg (2026-10-29 — Customer B = Anthropic).
