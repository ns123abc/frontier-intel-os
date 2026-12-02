import { useState } from 'react';
import { Scale, ShieldAlert, ShieldCheck, Sliders } from 'lucide-react';
import {
  BASELINES,
  DEAL_STRUCTURES,
  type DealStructureId,
  type ShareModel,
  computeMergerMetrics,
} from '../data/mission01';

const TONE_BADGE: Record<'emerald' | 'amber' | 'rose', string> = {
  emerald: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300',
  amber: 'border-amber-500/40 bg-amber-500/10 text-amber-300',
  rose: 'border-rose-500/40 bg-rose-500/10 text-rose-300',
};

export function MergerLab() {
  const [ratio, setRatio] = useState<number>(3.7);
  const [model, setModel] = useState<ShareModel>('modelB');
  const [structureId, setStructureId] = useState<DealStructureId>('reg-clock');

  const m = computeMergerMetrics(ratio, model);
  const struct = DEAL_STRUCTURES[structureId];
  const crossing = model === 'modelA' ? BASELINES.modelACrossing : BASELINES.modelBCrossing;
  const crossesReverseTakeover = ratio > crossing;

  const presets = [
    { label: 'Live 3.09x', value: 3.09 },
    { label: 'Mid 3.50x', value: 3.5 },
    { label: 'Base 3.70x', value: 3.7 },
    { label: 'Model B 50/50 (3.834x)', value: 3.834 },
    { label: 'CLSA 4.00x', value: 4.0 },
  ];

  // Slider marker positions across 3.0x to 4.2x
  const pctFor = (val: number) => ((val - 3.0) / (4.2 - 3.0)) * 100;

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Scale className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold tracking-wider text-white uppercase">
            Merger &amp; Capital Structure Lab
          </h2>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setModel('modelA')}
            className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition ${
              model === 'modelA'
                ? 'border-cyan-400 bg-cyan-500/15 text-cyan-200'
                : 'border-slate-700 bg-slate-900/70 text-slate-400 hover:border-slate-600'
            }`}
          >
            Model A · Full Rollover (50/50: 3.436x)
          </button>
          <button
            type="button"
            onClick={() => setModel('modelB')}
            className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition ${
              model === 'modelB'
                ? 'border-cyan-400 bg-cyan-500/15 text-cyan-200'
                : 'border-slate-700 bg-slate-900/70 text-slate-400 hover:border-slate-600'
            }`}
          >
            Model B · CIC Forfeiture (50/50: ~3.834x)
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Left: Controls & Live Ownership Math */}
        <div className="space-y-4 rounded-xl border border-slate-800 bg-[#0D131F] p-5 lg:col-span-7">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <div className="flex items-center gap-2">
              <Sliders className="h-4 w-4 text-cyan-400" />
              <span className="text-xs font-semibold tracking-wider text-slate-300 uppercase">
                Exchange Ratio (SPCX per TSLA)
              </span>
            </div>
            <div className="flex items-baseline gap-3">
              <span className="font-mono-num text-2xl font-bold text-cyan-300">
                {ratio.toFixed(3)}x
              </span>
              <span className="font-mono-num text-sm font-semibold text-white">
                ${m.impliedTslaPrice.toFixed(2)}/sh
              </span>
              <span
                className={`font-mono-num text-xs font-semibold ${
                  m.staticPremiumDec1Pct >= 0 ? 'text-emerald-400' : 'text-rose-400'
                }`}
              >
                {m.staticPremiumDec1Pct >= 0 ? '+' : ''}
                {m.staticPremiumDec1Pct.toFixed(1)}% vs Dec 1
              </span>
            </div>
          </div>

          {/* Slider + Crossing Markers */}
          <div className="space-y-2 pt-1">
            <div className="relative pb-5">
              <input
                aria-label="Exchange ratio slider"
                type="range"
                min={3.0}
                max={4.2}
                step={0.002}
                value={ratio}
                onChange={(e) => setRatio(parseFloat(e.target.value))}
                className="war-slider w-full"
              />
              {/* 3.436x Model A marker */}
              <div
                style={{ left: `${pctFor(BASELINES.modelACrossing)}%` }}
                className="pointer-events-none absolute top-4 -translate-x-1/2 text-center"
              >
                <div className="mx-auto h-2 w-0.5 bg-slate-500" />
                <span className="font-mono-num text-[10px] text-slate-400">3.436x A</span>
              </div>
              {/* 3.834x Model B marker */}
              <div
                style={{ left: `${pctFor(BASELINES.modelBCrossing)}%` }}
                className="pointer-events-none absolute top-4 -translate-x-1/2 text-center"
              >
                <div className="mx-auto h-2 w-0.5 bg-amber-400" />
                <span className="font-mono-num text-[10px] font-semibold text-amber-300">
                  ~3.834x B
                </span>
              </div>
            </div>

            <div className="flex flex-wrap gap-1.5">
              {presets.map((p) => (
                <button
                  key={p.label}
                  type="button"
                  onClick={() => setRatio(p.value)}
                  className={`rounded border px-2 py-1 font-mono-num text-[11px] transition ${
                    Math.abs(ratio - p.value) < 0.005
                      ? 'border-cyan-400/70 bg-cyan-500/20 text-cyan-200'
                      : 'border-slate-800 bg-slate-900/70 text-slate-400 hover:border-slate-600'
                  }`}
                >
                  {p.label}
                </button>
              ))}
            </div>
          </div>

          {/* Economic Split Visual Bar */}
          <div className="space-y-1.5 rounded-lg border border-slate-800/80 bg-[#080C14] p-3.5">
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-cyan-300">
                Legacy SPCX Econ: <strong className="font-mono-num">{m.spcxEconPct.toFixed(2)}%</strong>
              </span>
              <span
                className={`rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase ${
                  crossesReverseTakeover
                    ? 'bg-amber-500/15 text-amber-300'
                    : 'bg-emerald-500/15 text-emerald-300'
                }`}
              >
                {crossesReverseTakeover
                  ? `TSLA >50% Econ (> ${crossing.toFixed(3)}x)`
                  : `SPCX >=50% Econ (<= ${crossing.toFixed(3)}x)`}
              </span>
              <span className="font-medium text-indigo-300">
                Legacy TSLA Econ: <strong className="font-mono-num">{m.tslaEconPct.toFixed(2)}%</strong>
              </span>
            </div>
            <div className="flex h-3 overflow-hidden rounded-full bg-slate-800">
              <div
                style={{ width: `${m.spcxEconPct}%` }}
                className="bg-gradient-to-r from-cyan-500 to-sky-400 transition-all duration-150"
              />
              <div
                style={{ width: `${m.tslaEconPct}%` }}
                className="bg-gradient-to-r from-indigo-500 to-violet-400 transition-all duration-150"
              />
            </div>
          </div>

          {/* Live Metrics Grid */}
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="rounded-lg border border-slate-800/80 bg-[#090E17] p-3">
              <div className="text-[10px] font-semibold tracking-wider text-slate-400 uppercase">
                Musk Voting %
              </div>
              <div className="mt-1 font-mono-num text-lg font-bold text-white">
                {m.muskVotingPct.toFixed(2)}%
              </div>
              <div className="text-[10px] text-slate-400">
                TSLA public: {m.tslaPublicVotingPct.toFixed(2)}%
              </div>
            </div>

            <div className="rounded-lg border border-slate-800/80 bg-[#090E17] p-3">
              <div className="text-[10px] font-semibold tracking-wider text-slate-400 uppercase">
                Implied TSLA Cap
              </div>
              <div className="mt-1 font-mono-num text-lg font-bold text-white">
                ${m.impliedTslaCapT.toFixed(3)}T
              </div>
              <div
                className={`text-[10px] font-medium ${
                  m.tranche1Triggered ? 'text-amber-300' : 'text-slate-400'
                }`}
              >
                {m.tranche1Triggered ? '>=$2.0T Tranche 1 Live' : 'Below $2.0T Cliff'}
              </div>
            </div>

            <div className="rounded-lg border border-slate-800/80 bg-[#090E17] p-3">
              <div className="text-[10px] font-semibold tracking-wider text-slate-400 uppercase">
                2025 Award Delta
              </div>
              <div className="mt-1 font-mono-num text-lg font-bold text-white">
                {model === 'modelB' ? `${m.tranche1NetSharesM.toFixed(2)}M` : '423.74M'}
              </div>
              <div className="text-[10px] text-slate-400">
                {model === 'modelB'
                  ? `Forfeited: ${m.forfeitedSharesM.toFixed(1)}M`
                  : 'Rolled over (Model A)'}
              </div>
            </div>

            <div className="rounded-lg border border-slate-800/80 bg-[#090E17] p-3">
              <div className="text-[10px] font-semibold tracking-wider text-slate-400 uppercase">
                Zero-Synergy TSLA
              </div>
              <div className="mt-1 font-mono-num text-lg font-bold text-cyan-300">
                ${m.zeroSynergyTslaValue.toFixed(2)}
              </div>
              <div className="text-[10px] text-slate-400">
                Blended SPCX: ${m.blendedSpcxPrice.toFixed(2)}
              </div>
            </div>
          </div>

          <p className="text-xs leading-relaxed text-slate-400">
            At <strong className="font-mono-num text-slate-200">{ratio.toFixed(3)}x</strong> under{' '}
            <strong className="text-slate-200">
              {model === 'modelB' ? 'Model B (CIC Forfeiture)' : 'Model A (Full Rollover)'}
            </strong>
            , pro forma shares total{' '}
            <span className="font-mono-num text-slate-200">{(m.pfTotalSharesM / 1000).toFixed(3)}B</span>{' '}
            and Musk’s accelerated CIC package equals{' '}
            <span className="font-mono-num text-slate-200">${m.muskCicPayoutB.toFixed(2)}B</span>{' '}
            (286.43M 2018 shares{m.tranche1NetSharesM > 0 ? ` + ${m.tranche1NetSharesM.toFixed(2)}M net T1` : ''}).
          </p>
        </div>

        {/* Right: Deal Structure Switcher */}
        <div className="flex flex-col justify-between space-y-4 rounded-xl border border-slate-800 bg-[#0D131F] p-5 lg:col-span-5">
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold tracking-wider text-slate-300 uppercase">
                Deal Wrapper &amp; Regulatory Path
              </span>
              <span className="rounded border border-cyan-500/40 bg-cyan-500/10 px-2 py-0.5 text-[10px] font-semibold text-cyan-300">
                {struct.tag}
              </span>
            </div>

            <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-3">
              {(Object.keys(DEAL_STRUCTURES) as DealStructureId[]).map((id) => {
                const item = DEAL_STRUCTURES[id];
                const active = id === structureId;
                return (
                  <button
                    key={id}
                    type="button"
                    onClick={() => setStructureId(id)}
                    className={`rounded-lg border px-2.5 py-2 text-left text-[11px] font-semibold transition ${
                      active
                        ? 'border-cyan-400 bg-cyan-500/15 text-white'
                        : 'border-slate-800 bg-slate-900/70 text-slate-400 hover:border-slate-700'
                    }`}
                  >
                    {item.shortName}
                  </button>
                );
              })}
            </div>

            <p className="text-xs leading-relaxed text-slate-300">{struct.summary}</p>
          </div>

          <div className="space-y-2.5">
            <div className="rounded-lg border border-slate-800/80 bg-[#080C14] p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="text-[11px] font-semibold text-slate-400">
                  Nasdaq 5640 / Rule 5110(a)
                </span>
                <span
                  className={`rounded border px-2 py-0.5 text-[10px] font-semibold ${TONE_BADGE[struct.nasdaq5640Status.tone]}`}
                >
                  {struct.nasdaq5640Status.label}
                </span>
              </div>
              <p className="mt-1 text-[11px] text-slate-400">{struct.nasdaq5640Status.detail}</p>
            </div>

            <div className="rounded-lg border border-slate-800/80 bg-[#080C14] p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="text-[11px] font-semibold text-slate-400">
                  S&amp;P 500 &amp; ASC 805 Status
                </span>
                <span
                  className={`rounded border px-2 py-0.5 text-[10px] font-semibold ${TONE_BADGE[struct.spAsc805Status.tone]}`}
                >
                  {struct.spAsc805Status.label}
                </span>
              </div>
              <p className="mt-1 text-[11px] text-slate-400">{struct.spAsc805Status.detail}</p>
            </div>

            <div className="rounded-lg border border-slate-800/80 bg-[#080C14] p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="text-[11px] font-semibold text-slate-400">
                  Korean $23.4B / EU / JP Tax
                </span>
                <span
                  className={`rounded border px-2 py-0.5 text-[10px] font-semibold ${TONE_BADGE[struct.koreanTaxImpact.tone]}`}
                >
                  {struct.koreanTaxImpact.label}
                </span>
              </div>
              <p className="mt-1 text-[11px] text-slate-400">{struct.koreanTaxImpact.detail}</p>
            </div>

            <div className="rounded-lg border border-slate-800/80 bg-[#080C14] p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-400">
                  {struct.passiveFlowTone === 'rose' ? (
                    <ShieldAlert className="h-3.5 w-3.5 text-rose-400" />
                  ) : (
                    <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
                  )}
                  Passive Index Flows
                </span>
                <span
                  className={`rounded border px-2 py-0.5 font-mono-num text-[10px] font-semibold ${TONE_BADGE[struct.passiveFlowTone]}`}
                >
                  {struct.passiveFlowLabel}
                </span>
              </div>
              <p className="mt-1 text-[11px] text-slate-400">{struct.passiveFlowDetail}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
