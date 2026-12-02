import { useMemo, useState } from 'react';
import { CalendarClock, Filter } from 'lucide-react';
import {
  CATALYSTS,
  type CatalystDomain,
  type CatalystSeverity,
} from '../data/mission01';

const SEV_STYLE: Record<CatalystSeverity, string> = {
  CRITICAL: 'border-rose-500/50 bg-rose-500/15 text-rose-300',
  HIGH: 'border-amber-500/50 bg-amber-500/15 text-amber-300',
  WATCH: 'border-cyan-500/40 bg-cyan-500/10 text-cyan-300',
};

const DOMAINS: ('ALL' | CatalystDomain)[] = [
  'ALL',
  'M&A / Tax',
  'Compute / Silicon',
  'Regulatory / TX / PRC',
  'Security / Enterprise',
];

const SEVERITIES: ('ALL' | CatalystSeverity)[] = ['ALL', 'CRITICAL', 'HIGH', 'WATCH'];

export function CatalystRadar() {
  const [selectedSev, setSelectedSev] = useState<'ALL' | CatalystSeverity>('ALL');
  const [selectedDomain, setSelectedDomain] = useState<'ALL' | CatalystDomain>('ALL');

  const filtered = useMemo(() => {
    return CATALYSTS.filter((c) => {
      if (selectedSev !== 'ALL' && c.severity !== selectedSev) return false;
      if (selectedDomain !== 'ALL' && c.domain !== selectedDomain) return false;
      return true;
    });
  }, [selectedSev, selectedDomain]);

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <CalendarClock className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold tracking-wider text-white uppercase">
            Catalyst &amp; Tripwire Radar (Dec 2026 – Jun 2027)
          </h2>
          <span className="rounded-full border border-slate-700 bg-slate-900 px-2 py-0.5 font-mono-num text-[11px] text-slate-300">
            {filtered.length} / {CATALYSTS.length}
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Filter className="h-3.5 w-3.5 text-slate-500" />
          <div className="flex flex-wrap gap-1">
            {SEVERITIES.map((sev) => (
              <button
                key={sev}
                type="button"
                onClick={() => setSelectedSev(sev)}
                className={`rounded border px-2 py-1 text-[11px] font-semibold transition ${
                  selectedSev === sev
                    ? 'border-cyan-400 bg-cyan-500/15 text-cyan-200'
                    : 'border-slate-800 bg-slate-900/70 text-slate-400 hover:border-slate-700'
                }`}
              >
                {sev}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap gap-1">
            {DOMAINS.map((dom) => (
              <button
                key={dom}
                type="button"
                onClick={() => setSelectedDomain(dom)}
                className={`rounded border px-2 py-1 text-[11px] font-medium transition ${
                  selectedDomain === dom
                    ? 'border-indigo-400 bg-indigo-500/15 text-indigo-200'
                    : 'border-slate-800 bg-slate-900/70 text-slate-400 hover:border-slate-700'
                }`}
              >
                {dom}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {filtered.map((item) => (
          <div
            key={item.id}
            className="flex flex-col justify-between rounded-xl border border-slate-800 bg-[#0D131F] p-4 transition hover:border-slate-700"
          >
            <div className="space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono-num text-xs font-bold text-cyan-300">
                    {item.date}
                  </span>
                  <span className="rounded border border-slate-700 bg-slate-900 px-1.5 py-0.5 text-[10px] font-medium text-slate-300">
                    {item.domain}
                  </span>
                </div>
                <span
                  className={`rounded border px-2 py-0.5 text-[10px] font-bold tracking-wider ${SEV_STYLE[item.severity]}`}
                >
                  {item.severity}
                </span>
              </div>

              <div>
                <h3 className="text-sm font-bold text-white">{item.title}</h3>
                <p className="mt-1 text-xs leading-relaxed text-slate-300">{item.trigger}</p>
              </div>
            </div>

            <div className="mt-3 space-y-1.5 border-t border-slate-800/80 pt-2.5 text-[11px]">
              <p className="text-slate-300">
                <span className="font-semibold text-emerald-400">BULL PASS:</span> {item.bullPass}
              </p>
              <p className="text-slate-300">
                <span className="font-semibold text-rose-400">FALSIFY:</span> {item.bearFalsify}
              </p>
              <div className="pt-0.5 font-mono-num text-[10px] text-slate-500">
                {item.entity} · Source: {item.source}
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
