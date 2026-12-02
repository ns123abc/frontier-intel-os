// Verified Mission #1 primary data, Bugbot arithmetic corrections, and Red-Team models.
// As-of: 2026-12-01 NASDAQ Regular Close (EST UTC-5).

export const BASELINES = {
  asOfDate: '2026-12-01',
  tslaPrice: 424.46,
  tslaChangePct: 2.59,
  tslaBasicSharesM: 3952.757946, // Oct 15, 2026 10-Q cover
  tslaUnearned2025AwardM: 423.743904,
  tslaMuskSharesM: 699.580882, // 413.15M Trust + 286.43M votable 2018 Award
  tslaCrossHeldSpcxM: 19.0,
  tslaCashB: 45.4,
  tslaCreditFacilityB: 30.0,

  spcxPrice: 137.5,
  spcxChangePct: -0.3,
  spcxClassAM: 8246.541218,
  spcxClassBM: 5334.522491,
  spcxTotalSharesM: 13581.063709,
  spcxMuskClassAM: 849.49,
  spcxMuskClassBM: 5219.05,
  spcxLiquidityB: 89.86,
  spcxDebtLeasesB: 38.84,
  spcxLockupSharesM: 797.6,
  spcxLockupValueB: 109.67,

  liveRatio: 424.46 / 137.5, // 3.0870x
  combinedBasicCapT: 3.5452,

  // Bugbot-corrected ANT fully diluted share count & cap:
  // 13,366,642,276 basic + listed dilutive securities = 18,253,542,276 (18,253.54M) -> ~$2.022T
  antPrice: 110.76,
  antChangePct: 4.05,
  antBasicSharesM: 13366.642276,
  antBasicCapT: 1.48,
  antDilutedSharesExact: 18253542276,
  antDilutedSharesM: 18253.54,
  antDilutedCapT: 2.022,

  // Bugbot-corrected Cohort 1 unit economics:
  // $34B/GW capex, $52/W/yr rev, $3.0B/GW/yr OpEx -> $49.0B/GW/yr EBITDA (94.2%), 8.3 mo payback
  cohort1CapexPerGwB: 34.0,
  cohort1OpexPerGwB: 3.0,
  cohort1BasePricePerW: 52.0,
  cohort1StressPricePerW: 45.0,

  // Model A & Bugbot-corrected Model B 50/50 economic crossings
  modelACrossing: 3.436,
  modelBCrossing: 3.834, // Includes Tranche 1 net vesting above $2.0T

  // Tranche 1 CIC cliff (DEF 14A pp. 44-45)
  tranche1CapThresholdB: 2000.0, // $2.0T
  tranche1GrossSharesM: 35.311992,
  tranche1OffsetPrice: 334.09,
} as const;

export type ShareModel = 'modelA' | 'modelB';
export type DealStructureId = 'reg-clock' | 'pacman-5110a' | 'naive-spcx';

export interface DealStructureSpec {
  id: DealStructureId;
  shortName: string;
  label: string;
  tag: string;
  legalSurvivor: string;
  closingWindow: string;
  nasdaq5640Status: { label: string; tone: 'emerald' | 'amber' | 'rose'; detail: string };
  spAsc805Status: { label: string; tone: 'emerald' | 'amber' | 'rose'; detail: string };
  koreanTaxImpact: { label: string; tone: 'emerald' | 'amber' | 'rose'; detail: string };
  passiveFlowLabel: string;
  passiveFlowTone: 'emerald' | 'amber' | 'rose';
  passiveFlowDetail: string;
  summary: string;
}

export const DEAL_STRUCTURES: Record<DealStructureId, DealStructureSpec> = {
  'reg-clock': {
    id: 'reg-clock',
    shortName: 'Regulatory-Clock S&P Flip',
    label: 'Primary: Regulatory-Clock S&P Flip (Close Post-Jun 12, 2027)',
    tag: 'PRIMARY PLAY',
    legalSurvivor: 'SPCX survives (existing 10v Class B charter)',
    closingWindow: 'Sign Dec 2026 / Jan 2027 -> Close post-Jun 12, 2027 via HSR/SAMR/CFIUS',
    nasdaq5640Status: {
      label: 'CLEAN (NO NEW CLASS B)',
      tone: 'emerald',
      detail: 'Preserves SpaceX pre-IPO 10-vote Class B; zero Nasdaq Rule 5640 / IM-5640 trigger.',
    },
    spAsc805Status: {
      label: 'ORGANIC PASS (POST-JUN 12)',
      tone: 'emerald',
      detail: 'Normal HSR/SAMR/CFIUS review clears 12-mo seasoning + positive TTM GAAP NI organically.',
    },
    koreanTaxImpact: {
      label: '22% CGT ($2.26B-$4.36B)',
      tone: 'amber',
      detail: 'Reverse triangular swap triggers 22% CGT on $23.4B KR TSLA (avoids 49.5% deemed dividend).',
    },
    passiveFlowLabel: '+$45B to +$110B Net Buy',
    passiveFlowTone: 'emerald',
    passiveFlowDetail: 'Organic S&P 500 entry post-Jun 12, 2027 (net of -$10B to -$14B NDX cap rebalance).',
    summary:
      'Signs Dec 2026 / Jan 2027 and uses normal HSR, SAMR, and CFIUS review to close post-June 12, 2027—clearing S&P 500 seasoning and avoiding Nasdaq 5640 + ASC 805 traps cleanly.',
  },
  'pacman-5110a': {
    id: 'pacman-5110a',
    shortName: 'Clean Pac-Man Rule 5110(a)',
    label: 'Tax Play: Clean Pac-Man Nasdaq Rule 5110(a) Re-Listing',
    tag: '0% KR/EU/JP TAX',
    legalSurvivor: 'TSLA legal survivor + Rule 5110(a) re-listing for 10v Class B',
    closingWindow: 'Re-list under Nasdaq Rule 5110(a); pair with post-Jun 12 close for S&P safety',
    nasdaq5640Status: {
      label: 'RULE 5110(a) RE-LISTING',
      tone: 'amber',
      detail: 'Single-class TSLA cannot add 10v Class B under Rule 5640/IM-5640; requires full 5110(a) initial listing.',
    },
    spAsc805Status: {
      label: 'ASC 805 REVERSE-ACQ REVIEW',
      tone: 'amber',
      detail: 'SPCX is accounting acquirer under ASC 805; S&P seasoning test still applies if closed pre-Jun 12.',
    },
    koreanTaxImpact: {
      label: '0% IMMEDIATE TAX ($23.4B SAVED)',
      tone: 'emerald',
      detail: 'Existing TSLA shares untouched: 0% immediate tax for Korea ($23.4B), Spain, Italy & Japan NISA.',
    },
    passiveFlowLabel: '+$45B to +$110B Float Squeeze',
    passiveFlowTone: 'emerald',
    passiveFlowDetail: 'TSLA stays S&P 500 parent if post-Jun 12 close clears ASC 805; tax shifts 6.5x smaller onto $3.6B KR SPCX.',
    summary:
      'Strictly chosen to preserve 0% immediate tax on $23.4B Korean + EU/Japan TSLA retail via full Nasdaq Rule 5110(a) re-listing; still requires post-June 12 pacing for ASC 805 S&P certainty.',
  },
  'naive-spcx': {
    id: 'naive-spcx',
    shortName: 'Naive SPCX-Surviving (Pre-Jun 12)',
    label: 'Consensus Trap: Naive SPCX-Surviving Fast Close (< Jun 12, 2027)',
    tag: 'DELETION TRAP',
    legalSurvivor: 'SPCX acquires TSLA pre-seasoning',
    closingWindow: 'Attempted close prior to June 12, 2027 without S&P waiver',
    nasdaq5640Status: {
      label: '5640 CLEAN',
      tone: 'emerald',
      detail: 'Uses existing SPCX Class B charter without re-listing.',
    },
    spAsc805Status: {
      label: 'WAIVER FAIL (JUN 4 RULING)',
      tone: 'rose',
      detail: 'Collides with S&P DJI Jun 4, 2026 anti-waiver ruling; SPCX fails 12-mo seasoning before Jun 12.',
    },
    koreanTaxImpact: {
      label: '22% CGT / 49.5% ABSORPTION',
      tone: 'rose',
      detail: 'Triggers $2.26B-$4.36B CGT on $23.4B KR TSLA—or up to 49.5% deemed dividend if TSLA extinguished.',
    },
    passiveFlowLabel: '-$114.8B to -$136.5B Forced Sell',
    passiveFlowTone: 'rose',
    passiveFlowDetail: 'TSLA deleted from S&P 500 (7.3x-9.6x ADV); -$133B to -$167B including benchmarked active funds.',
    summary:
      'Closing an SPCX-surviving acquisition before June 12, 2027 forces an S&P waiver showdown after S&P’s June 4 anti-waiver ruling while detonating Korean/EU/Japan retail tax.',
  },
};

export interface MergerCalcResult {
  ratio: number;
  impliedTslaPrice: number;
  staticPremiumDec1Pct: number;
  impliedTslaCapT: number;
  tranche1Triggered: boolean;
  tranche1NetSharesM: number;
  forfeitedSharesM: number;
  tslaExchangedM: number;
  newSpcxIssuedNetM: number;
  pfTotalSharesM: number;
  spcxEconPct: number;
  tslaEconPct: number;
  muskVotingPct: number;
  tslaPublicVotingPct: number;
  blendedSpcxPrice: number;
  zeroSynergyTslaValue: number;
  muskCicPayoutB: number;
}

export function computeMergerMetrics(ratio: number, model: ShareModel): MergerCalcResult {
  const impliedTslaPrice = ratio * BASELINES.spcxPrice;
  const staticPremiumDec1Pct = ((impliedTslaPrice / BASELINES.tslaPrice) - 1) * 100;
  const impliedTslaCapB = (BASELINES.tslaBasicSharesM * impliedTslaPrice) / 1000;
  const impliedTslaCapT = impliedTslaCapB / 1000;

  const tranche1Triggered = impliedTslaCapB >= BASELINES.tranche1CapThresholdB;
  const tranche1NetSharesM =
    model === 'modelB' && tranche1Triggered
      ? BASELINES.tranche1GrossSharesM * (1 - BASELINES.tranche1OffsetPrice / impliedTslaPrice)
      : 0;

  const forfeitedSharesM =
    model === 'modelB' ? BASELINES.tslaUnearned2025AwardM - tranche1NetSharesM : 0;

  const tslaExchangedM =
    model === 'modelA'
      ? BASELINES.tslaBasicSharesM
      : BASELINES.tslaBasicSharesM - BASELINES.tslaUnearned2025AwardM + tranche1NetSharesM;

  // Gross new Class A issued to TSLA holders; TSLA's 19.0M cross-held SPCX shares are treasury-cancelled
  const grossNewSpcxM = tslaExchangedM * ratio;
  const spcxNetLegacyM = BASELINES.spcxTotalSharesM - BASELINES.tslaCrossHeldSpcxM;
  const newSpcxIssuedNetM = grossNewSpcxM - BASELINES.tslaCrossHeldSpcxM;
  const pfTotalSharesM = spcxNetLegacyM + grossNewSpcxM;

  const spcxEconPct = (spcxNetLegacyM / pfTotalSharesM) * 100;
  const tslaEconPct = (grossNewSpcxM / pfTotalSharesM) * 100;

  const spcxStandaloneVotesM =
    BASELINES.spcxClassAM - BASELINES.tslaCrossHeldSpcxM + BASELINES.spcxClassBM * 10;
  const pfTotalVotesM = spcxStandaloneVotesM + grossNewSpcxM;

  const muskSpcxVotesM = BASELINES.spcxMuskClassAM + BASELINES.spcxMuskClassBM * 10;
  const muskTslaSharesVotedM = BASELINES.tslaMuskSharesM + tranche1NetSharesM;
  const muskPfVotesM = muskSpcxVotesM + muskTslaSharesVotedM * ratio;

  const muskVotingPct = (muskPfVotesM / pfTotalVotesM) * 100;
  const tslaPublicSharesM = Math.max(0, tslaExchangedM - muskTslaSharesVotedM);
  const tslaPublicVotingPct = ((tslaPublicSharesM * ratio) / pfTotalVotesM) * 100;

  const blendedSpcxPrice = (BASELINES.combinedBasicCapT * 1_000_000) / pfTotalSharesM;
  const zeroSynergyTslaValue = blendedSpcxPrice * ratio;

  // Musk accelerated CIC value (286.43M 2018 restricted + net Tranche 1)
  const muskCicPayoutB = ((286.43 + tranche1NetSharesM) * impliedTslaPrice) / 1000;

  return {
    ratio,
    impliedTslaPrice,
    staticPremiumDec1Pct,
    impliedTslaCapT,
    tranche1Triggered,
    tranche1NetSharesM,
    forfeitedSharesM,
    tslaExchangedM,
    newSpcxIssuedNetM,
    pfTotalSharesM,
    spcxEconPct,
    tslaEconPct,
    muskVotingPct,
    tslaPublicVotingPct,
    blendedSpcxPrice,
    zeroSynergyTslaValue,
    muskCicPayoutB,
  };
}

export interface CohortPaybackMetrics {
  pricePerW: number;
  cohort1EbitdaB: number;
  cohort1MarginPct: number;
  cohort1PaybackMo: number;
  cohort2PreFinMo: number;
  cohort2PostFinMo: number;
}

export function computeCohortPayback(pricePerW: number): CohortPaybackMetrics {
  // Bugbot-verified Cohort 1: $34B/GW capex, $3.0B/GW/yr OpEx -> $49.0B EBITDA (94.2%), 8.3 mo @ $52; 9.7 mo @ $45
  const cohort1EbitdaB = Math.max(1, pricePerW - BASELINES.cohort1OpexPerGwB);
  const cohort1MarginPct = (cohort1EbitdaB / pricePerW) * 100;
  const cohort1PaybackMo = (BASELINES.cohort1CapexPerGwB / cohort1EbitdaB) * 12;

  // Cohort 2 Vera Rubin Apollo lease stress: $36B/GW, 90% utilization, $3.0B OpEx, 8.5% financing
  const c2RevB = pricePerW * 0.9;
  const c2EbitdaB = Math.max(1, c2RevB - 3.0);
  const cohort2PreFinMo = (36.0 / c2EbitdaB) * 12;
  const c2PostFinEbitdaB = Math.max(1, c2EbitdaB - 36.0 * 0.085);
  const cohort2PostFinMo = (36.0 / c2PostFinEbitdaB) * 12;

  return {
    pricePerW,
    cohort1EbitdaB,
    cohort1MarginPct,
    cohort1PaybackMo,
    cohort2PreFinMo,
    cohort2PostFinMo,
  };
}

export interface TexasExposureRow {
  site: string;
  footprint: string;
  moratoriumExposure: string;
  stateVestedRights: string;
  federalPreemption: string;
  netVerdict: string;
  verdictTone: 'emerald' | 'amber' | 'rose';
}

export const TEXAS_PERMITTING_MATRIX: TexasExposureRow[] = [
  {
    site: 'Starbase / Colossal 3 (Cameron County, TX)',
    footprint: '444-acre tract; 16 temp gas turbines (232 MW) rolling off Dec 31, 2026',
    moratoriumExposure: 'HIGH — Pending TCEQ permanent turbine permits collide with ERCOT Dec 10 audit & Hinojosa Jan 19 moratorium.',
    stateVestedRights: 'Tex. Loc. Gov. Code Ch. 245 vested-rights & pending TCEQ filings contested if executive pause halts new grid ties.',
    federalPreemption: 'STRONG — FAA Part 450 launch licensing + DoD/Starshield national defense contracts + DPA Title I/III preemption.',
    netVerdict: 'PREEMPTION SHIELD + MEMPHIS PIVOT',
    verdictTone: 'amber',
  },
  {
    site: 'Grimes County Terafab (Grimes County, TX)',
    footprint: '$55B init / $119B multi-phase capex ceiling (tax abatement approved 4-1 Jun 4, 2026); ~0.9-1.3 GW ERCOT load',
    moratoriumExposure: 'MEDIUM-HIGH — Requires new ERCOT baseload & 15-25M gal/day UPW approvals inside Jan 19 moratorium window.',
    stateVestedRights: 'May 6 / Jun 4 executed county abatement strengthens grandfathering argument, but ERCOT interconnection stays exposed.',
    federalPreemption: 'MODERATE — Semicon / DPA defense-industrial base nexus if Intel 14A defense allocation executes; weaker than FAA launch site.',
    netVerdict: 'EUV WALL > TX MORATORIUM',
    verdictTone: 'rose',
  },
  {
    site: 'Colossus 1 & 2 (Memphis, TN) + Orbital Kyber',
    footprint: '2.5-3.0 GW energized exiting Q4 2026; derated 35-55 kW Starlink V3 Kyber nodes',
    moratoriumExposure: 'ZERO — Memphis sits outside ERCOT/Texas jurisdiction; orbital Starmind sits under FCC (Nov 25 1M-sat order).',
    stateVestedRights: 'N/A — Completely insulated from Hinojosa executive moratorium and TX AG Nathan Johnson Ch. 15/17 venue.',
    federalPreemption: 'ABSOLUTE — FCC orbital licensing + DoD/Starshield ISR (GeoNeMo/cuGeo) immune to state grid freezes.',
    netVerdict: 'CARTEL WINNER (RIVALS FROZEN)',
    verdictTone: 'emerald',
  },
];

export type CatalystSeverity = 'CRITICAL' | 'HIGH' | 'WATCH';
export type CatalystDomain = 'M&A / Tax' | 'Compute / Silicon' | 'Regulatory / TX / PRC' | 'Security / Enterprise';

export interface CatalystItem {
  id: string;
  date: string;
  entity: string;
  domain: CatalystDomain;
  severity: CatalystSeverity;
  title: string;
  trigger: string;
  bullPass: string;
  bearFalsify: string;
  source: string;
}

export const CATALYSTS: CatalystItem[] = [
  {
    id: 'dec-03-tsla-agm',
    date: '2026-12-03',
    entity: 'TSLA / AWS / NVDA',
    domain: 'M&A / Tax',
    severity: 'HIGH',
    title: 'Tesla AGM + IVRVP Launch & re:Invent / GTC Day 4',
    trigger: 'TSLA AGM launches post-ballot IVRVP enrollment (Option 1 vs Option 2); AWS details Trainium3SR SRAM; NVIDIA closes Kyber Galaxy track.',
    bullPass: 'AGM turnout >75% with high Option 1 M&A opt-in; Trainium3SR requires multi-die sharding + DSpark.',
    bearFalsify: 'Turnout <73.6% or Option 2 dominates; Kyber proves >=156 kW in <=2,000 kg.',
    source: 'TSLA DEF 14A / AWS re:Invent / NVIDIA GTC',
  },
  {
    id: 'dec-07-build-cutover',
    date: '2026-12-07',
    entity: 'SpaceXSI / Grok Build',
    domain: 'Security / Enterprise',
    severity: 'CRITICAL',
    title: 'Mandatory @Cursor -> @Build Enterprise Cutover',
    trigger: 'Slack, GitHub, Linear, and Jira workflows re-audit SpaceXSI 39 days post-Oct 29 SSH backdoor and Claroc 35,578-app leak.',
    bullPass: 'Zero-downtime cutover, failClosed: true hooks, private .grok.me default, and Digital Optimus GUI pivot.',
    bearFalsify: 'Fortune 500 churn to Claude Code (>65% share) or second SpaceXSI security incident.',
    source: 'Grok News (2026-11-30) / Claroc / ETR Pulse',
  },
  {
    id: 'dec-08-spcx-lockup',
    date: '2026-12-08',
    entity: 'SPCX',
    domain: 'M&A / Tax',
    severity: 'CRITICAL',
    title: '180-Day IPO Lock-Up Expiry (797.6M / $109.67B)',
    trigger: 'Failed Aug 4 $175.50 test locks in 797.6M Class A (7.28x 30D ADV) with zero December Russell/S&P TMI index cushion.',
    bullPass: 'SPCX holds >=$128-$130 through Dec 18 Russell rebalance ($14B-$15B bid) on >150M/day absorption.',
    bearFalsify: 'SPCX breaks <$123.75 (-10%+) pushing live ratio >3.45x and forcing VWAP collar or signing delay.',
    source: 'SPCX 424B4 pp. 259-260 / MajorHolders',
  },
  {
    id: 'dec-10-ercot-audit',
    date: '2026-12-10',
    entity: 'ERCOT / Texas',
    domain: 'Regulatory / TX / PRC',
    severity: 'HIGH',
    title: 'ERCOT Texas Datacenter Audit Report',
    trigger: 'Grid-interconnection audit sets baseline for Gov.-elect Hinojosa Jan 19 moratorium and Starbase / Grimes Terafab load approvals.',
    bullPass: 'Audit clears Starbase interconnection while freezing competing 2027 Texas hyperscaler supply.',
    bearFalsify: 'Audit mandates curtailment or blocks Starbase permanent turbine replacement.',
    source: 'Texas Regulatory Docket / Occam Edge',
  },
  {
    id: 'dec-15-31-merger-8k',
    date: '2026-12-15 to 12-31',
    entity: 'SPCX / TSLA',
    domain: 'M&A / Tax',
    severity: 'CRITICAL',
    title: 'Definitive Merger 8-K Window & Starbase 16-Turbine Roll-Off',
    trigger: 'Post-lockup signing window for 3.5x-3.7x deal, Model B CIC forfeiture (~412M-424M shares), and Dec 31 232 MW Starbase permit expiry.',
    bullPass: '8-K locks 3.5x-3.7x Model B + Regulatory-Clock post-Jun 12 close (or Rule 5110(a) Pac-Man); S&P/Fitch hold BBB.',
    bearFalsify: 'No 8-K by Dec 31, >=4.0x uncollared rollover, or TCEQ rejects Starbase turbines.',
    source: 'WSJ (2026-11-29) / TSLA Q3 10-Q Ex. 10.1-10.3',
  },
  {
    id: 'jan-03-120th-congress',
    date: '2027-01-03',
    entity: '120th Congress',
    domain: 'Security / Enterprise',
    severity: 'HIGH',
    title: '120th Congress Convenes (259D House / 56D Senate)',
    trigger: 'H.R. 11157 expires unless reintroduced; Democratic subpoena gavels open on SpaceXSI breaches and Amodei 60-90d RSI speed limits.',
    bullPass: 'SpaceXSI pre-empts with failClosed Firecracker + 55 ms SRAM runtime audit standard; zero subpoenas.',
    bearFalsify: 'Bipartisan H.R. 11157 pause rider (>=10 GOP co-sponsors) or House/Senate SpaceXSI subpoenas.',
    source: 'Congress.gov H.R. 11157 / AP News',
  },
  {
    id: 'jan-10-mofcom-61',
    date: '2027-01-10',
    entity: 'China MOFCOM / Optimus',
    domain: 'Regulatory / TX / PRC',
    severity: 'CRITICAL',
    title: 'MOFCOM No. 58 Rare-Earth Pause Expires (No. 61 Snapback)',
    trigger: 'Snaps back 0.1% extraterritorial Dy/Tb magnet license rule + 50% defense-subsidiary rule targeting SpaceX-linked Optimus actuators.',
    bullPass: 'MOFCOM extends pause OR Digital Optimus (zero magnets) monetizes Q1 while Dy/Tb-free motors qualify.',
    bearFalsify: 'Snapback chokes Fremont/Mexico/Thailand Optimus actuators with no Digital Optimus offset.',
    source: 'MOFCOM No. 58 (2026-11-09) / 91 FR 70789',
  },
  {
    id: 'jan-19-hinojosa-q4',
    date: '2027-01-19',
    entity: 'Texas Gov / SPCX Q4',
    domain: 'Compute / Silicon',
    severity: 'CRITICAL',
    title: 'Gov. Hinojosa Inauguration + SpaceX Q4 FY26 10-K GAAP Flip',
    trigger: 'Hinojosa moratorium + AG Johnson Ch. 15/17 enforcement start same day SpaceX Q4 NI >$413M/$1,084M flips TTM GAAP NI positive.',
    bullPass: 'Q4 GAAP NI clears $1.08B (Base $3.62B), Dec ARR hits $100B, and TX moratorium tightens spot >=$45/W/yr.',
    bearFalsify: 'Q4 GAAP NI <$413M on $2.09B Cursor SBC, or AG Johnson files Clayton Act § 16 injunction.',
    source: 'TX SOS / SPCX Q3 10-Q / Bloomberg Law',
  },
  {
    id: 'jan-31-ant-t1',
    date: '2027-01-31',
    entity: 'ANT / SpaceX.AI',
    domain: 'Compute / Silicon',
    severity: 'CRITICAL',
    title: 'Anthropic Tranche 1 Mutual 90-Day Opt-Out Opens',
    trigger: 'Up to $120.5B (~$3.1B/mo) SpaceX.AI deal exits non-cancelable period; SpaceX can counter-serve mutual notice to force 3-5 yr lock.',
    bullPass: 'Zero exit notice or conversion into multi-year take-or-pay backstopping $40B Apollo Vera Rubin lease.',
    bearFalsify: 'Anthropic files 90-day exit locking Apr 30 cliff while terrestrial spot drops <=$35/W/yr.',
    source: 'ANT 424B4 (2026-11-19) / SPCX Jun 1 CORRESP',
  },
  {
    id: 'feb-17-kr-petition',
    date: '2027-02-17',
    entity: 'Korea Nat. Assembly / S-4',
    domain: 'M&A / Tax',
    severity: 'HIGH',
    title: 'Korea Tax Petition Deadline (50,674 Sigs) & S-4 / TBOC § 21.4161',
    trigger: '90-day Finance Committee review on $23.4B retail swap tax; Tesla petitions Texas Business Court so Musk can vote 699.58M shares.',
    bullPass: 'TBOC § 21.4161 pre-clears Musk vote; Korea passes deferral OR Clean Pac-Man Rule 5110(a) zeroes tax.',
    bearFalsify: 'Court forces Musk recusal (deal mathematically fails 40.6%-47.2%) or SAMR Art. 26 call-in stalls.',
    source: 'KSD SEIBro / Chosun Ilbo / TBOC § 21.4161',
  },
  {
    id: 'mar-31-apr-30-ai5',
    date: '2027-03-31 / 04-30',
    entity: 'ANT / TSLA AI5',
    domain: 'Compute / Silicon',
    severity: 'HIGH',
    title: 'Anthropic Tranche 2 Window & Tesla AI5 Volume Ramp',
    trigger: 'Full $3.1B/mo SpaceX.AI becomes 90-day terminable (Mar 31); AI5 ramps for Optimus/datacenters; earliest T1 exit Apr 30.',
    bullPass: 'Both tranches roll cleanly past Mar 31; AI5 hits volume relieving INT8-saturated AI4.',
    bearFalsify: 'T2 exit notice locks Jun 30 cliff right into 1H 2027 Apollo lease commencement; AI5 slips past Q2.',
    source: 'ANT 424B4 / TrendForce AI5 Disclosures',
  },
  {
    id: 'jun-12-sp500-seasoning',
    date: '2027-06-12',
    entity: 'SPCX / S&P DJI',
    domain: 'M&A / Tax',
    severity: 'CRITICAL',
    title: 'S&P 500 12-Month Seasoning Gate & Extended Lock-Up (~7.8B)',
    trigger: 'SpaceX clears 12-mo IPO seasoning with +$13.6B-$19.1B TTM GAAP NI as Musk/extended ~7.8B share lock-up expires.',
    bullPass: 'Regulatory-Clock merger closes post-Jun 12 -> automatic +$45B-$110B passive S&P bid absorbs unlock.',
    bearFalsify: 'S&P Committee defers inclusion on governance/volatility into ~7.8B unlock overhang.',
    source: 'SPCX 424B4 / S&P DJI Nov 2026 Methodology',
  },
  {
    id: 'jun-30-cohort1-payback',
    date: '2027-06-30',
    entity: 'SpaceX.AI / Terafab',
    domain: 'Compute / Silicon',
    severity: 'WATCH',
    title: 'Cohort 1 Full Amortization & Terafab Austin Pilot Gate',
    trigger: 'Earliest full Anthropic T2 exit hits $30.55B gross / ~$28.8B net cash (fully paying off Cohort 1); Austin pilot tape-out test.',
    bullPass: 'Cohort 1 0.7 GW GPUs debt-free ($3.5B-$5.8B surplus) flipping 90-day clause into SpaceX call option.',
    bearFalsify: 'Full exit collides with Cohort 2 $40B Apollo lease at <=$35/W/yr; Austin pilot misses with zero HBM4 partner.',
    source: 'SPCX Q3 10-Q / 8-K (2026-10-24) / SemiAnalysis',
  },
];

export const AUTOMATION_SPEC = {
  cronExpression: '30 6 * * *',
  timezone: 'America/New_York (6:30 AM ET)',
  configFile: '.cursor/automations/daily-frontier-brief.yml',
  scriptPath: '.cursor/skills/frontier-thinking/scripts/sec_diff.py',
  hooksFile: '.cursor/hooks.json',
  guardScript: '.cursor/hooks/frontier_guard.py',
  watchlist: [
    { ticker: 'TSLA', cik: '0001318605', mode: 'Built-in Verified' },
    { ticker: 'NVDA', cik: '0001045810', mode: 'Built-in Verified' },
    { ticker: 'AMZN', cik: '0001018724', mode: 'Built-in Verified' },
    { ticker: 'MSFT', cik: '0000789019', mode: 'Built-in Verified' },
    { ticker: 'GOOGL', cik: '0001652044', mode: 'Built-in Verified' },
    { ticker: 'SPCX', cik: 'Dynamic / --cik', mode: 'SEC Live Lookup (No Fabrication)' },
    { ticker: 'ANT', cik: 'Dynamic / --cik', mode: 'SEC Live Lookup (No Fabrication)' },
  ],
  monitoredForms: ['8-K', '10-Q', '10-K', 'S-4', 'DEFM14A', '424B4', 'SC 13D', 'CORRESP', 'SC TO-T'],
  triggerRules: [
    { id: 'merger_ratio', severity: 'CRITICAL', weight: 30, scope: 'Exchange ratio, Special Committee, 2025 Award CIC forfeiture' },
    { id: 'nasdaq_5640_5110', severity: 'CRITICAL', weight: 28, scope: 'Nasdaq Rule 5640 / IM-5640, Rule 5110(a) re-listing, 10v Class B' },
    { id: 'asc_805', severity: 'CRITICAL', weight: 25, scope: 'ASC 805 reverse acquisition, S&P 500 12-mo seasoning, waiver' },
    { id: 'hsr_cfius_samr', severity: 'CRITICAL', weight: 25, scope: 'HSR, CFIUS, SAMR Art. 26, MOFCOM No. 58/61, TX Ch. 15' },
    { id: 'ninety_day_clause', severity: 'CRITICAL', weight: 24, scope: 'Mutual 90-day termination, non-cancelable term, SpaceX.AI / Customer B' },
    { id: 'ig_covenant', severity: 'HIGH', weight: 22, scope: '2-of-3 IG rating trigger, Moody’s Baa3, $30B credit facility, Apollo' },
    { id: 'lock_up', severity: 'HIGH', weight: 20, scope: '180-day lock-up, 797.6M Additional Release Shares, VWAP collar' },
    { id: 'starbase_terafab', severity: 'HIGH', weight: 18, scope: 'Starbase, Grimes Terafab, TCEQ, ERCOT, Hinojosa moratorium, FAA 450' },
    { id: 'firecracker_rubin', severity: 'HIGH', weight: 18, scope: 'Firecracker, Vera Rubin, Kyber Galaxy, Groq 3 LPX 55 ms, failClosed' },
  ],
  hooks: [
    {
      event: 'beforeShellExecution',
      failClosed: true,
      timeout: '10s',
      blocks: 'rm -rf /, disk wipes, git push --force to main/master, curl|sh remote exec, .env/.ssh exfiltration.',
    },
    {
      event: 'beforeMCPExecution',
      failClosed: true,
      timeout: '10s',
      blocks: 'Private key material, AWS AKIA keys, and .env/.ssh/shadow credential paths inside MCP payloads.',
    },
    {
      event: 'beforeReadFile',
      failClosed: true,
      timeout: '10s',
      blocks: '.env*, ~/.ssh/*, AWS/GCP/kube credentials, .pem/.key private keys, /etc/shadow (permits .env.example & repo).',
    },
  ],
  swarmNodes: [
    'primary-source-verifier',
    'physics-silicon-architect',
    'capital-structure-strategist',
    'adversarial-red-team',
    'breakthrough-inventor',
    'x-signal-packager',
  ],
};
