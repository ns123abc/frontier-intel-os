import { Activity, AlertTriangle, ArrowUpRight, Lock, ShieldCheck, Zap } from 'lucide-react';
import { BASELINES } from '../data/mission01';

export function CommandDeck() {
  const cards = [
    {
      label: 'TESLA (TSLA)',
      value: `$${BASELINES.tslaPrice.toFixed(2)}`,
      delta: `+${BASELINES.tslaChangePct.toFixed(2)}%`,
      deltaTone: 'text-emerald-400',
      sub: '$1.678T basic · 3,952.76M shs · $45.4B cash',
      badge: 'S&P 500 PARENT',
      icon: Activity,
    },
    {
      label: 'SPACEX (SPCX)',
      value: `$${BASELINES.spcxPrice.toFixed(2)}`,
      delta: `${BASELINES.spcxChangePct.toFixed(2)}%`,
      deltaTone: 'text-rose-400',
      sub: '$1.867T basic · 13,581.06M shs · $89.86B liq',
      badge: '86.12% MUSK VOTE',
      icon: Zap,
    },
    {
      label: 'LIVE EXCHANGE RATIO',
      value: `${BASELINES.liveRatio.toFixed(4)}x`,
      delta: '$3.545T combined',
      deltaTone: 'text-cyan-400',
      sub: 'Model A 50/50: 3.436x · Model B 50/50: ~3.834x',
      badge: 'BUGBOT VERIFIED',
      icon: ArrowUpRight,
    },
    {
      label: 'ANTHROPIC (ANT)',
      value: `$${BASELINES.antPrice.toFixed(2)}`,
      delta: `+${BASELINES.antChangePct.toFixed(2)}%`,
      deltaTone: 'text-emerald-400',
      sub: `$${BASELINES.antBasicCapT.toFixed(3)}T basic · ~$${BASELINES.antDilutedCapT.toFixed(3)}T diluted (18,253.54M)`,
      badge: 'CORRECTED CAP',
      icon: ShieldCheck,
    },
    {
      label: 'COHORT 1 PAYBACK',
      value: '8.3 mo',
      delta: '94.2% EBITDA',
      deltaTone: 'text-emerald-400',
      sub: '$49.0B/GW/yr @ $52/W · 9.7 mo @ $45/W stress',
      badge: '<12 MO SAFE',
      icon: Activity,
    },
    {
      label: 'DEC 8 SPCX LOCK-UP',
      value: `$${BASELINES.spcxLockupValueB.toFixed(2)}B`,
      delta: '797.6M Class A',
      deltaTone: 'text-amber-400',
      sub: '7.28x 30D ADV · Zero Dec Russell/S&P cushion',
      badge: 'T-7 DAYS CLIFF',
      icon: Lock,
    },
  ];

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="inline-block h-2 w-2 rounded-full bg-cyan-400 shadow-[0_0_8px_#22d3ee]" />
          <h2 className="text-xs font-semibold tracking-[0.18em] text-cyan-300 uppercase">
            Mission #1 Telemetry Strip — Verified Dec 1, 2026 NASDAQ Close
          </h2>
        </div>
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <AlertTriangle className="h-3.5 w-3.5 text-amber-400" />
          <span>Zero 8-K merger filing as of Dec 1 · Bugbot arithmetic &amp; red-team audits applied</span>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {cards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className="group rounded-xl border border-slate-800/90 bg-[#0D131F]/90 p-3.5 transition hover:border-cyan-500/40"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[11px] font-semibold tracking-wider text-slate-400">
                  {card.label}
                </span>
                <Icon className="h-3.5 w-3.5 text-slate-500 transition group-hover:text-cyan-400" />
              </div>

              <div className="mt-2 flex items-baseline justify-between gap-2">
                <span className="font-mono-num text-xl font-bold tracking-tight text-white">
                  {card.value}
                </span>
                <span className={`font-mono-num text-xs font-semibold ${card.deltaTone}`}>
                  {card.delta}
                </span>
              </div>

              <p className="mt-2 line-clamp-2 text-[11px] leading-relaxed text-slate-400">
                {card.sub}
              </p>

              <div className="mt-2.5 inline-flex rounded border border-slate-700/80 bg-slate-900/90 px-1.5 py-0.5 text-[10px] font-medium tracking-wider text-cyan-300">
                {card.badge}
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
