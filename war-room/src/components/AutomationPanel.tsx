import { Clock, FileCode2, ShieldCheck, Terminal } from 'lucide-react';
import { AUTOMATION_SPEC } from '../data/mission01';

export function AutomationPanel() {
  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Terminal className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold tracking-wider text-white uppercase">
            Automation, EDGAR Watchlist &amp; Fail-Closed Guardrails
          </h2>
        </div>
        <span className="font-mono-num text-xs text-emerald-300">
          Zero Third-Party Python Deps · failClosed: true · Daily 6:30 AM ET
        </span>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* SEC EDGAR Watchlist & Triggers */}
        <div className="space-y-3 rounded-xl border border-slate-800 bg-[#0D131F] p-5 lg:col-span-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <FileCode2 className="h-4 w-4 text-cyan-400" />
              <h3 className="text-xs font-bold tracking-wider text-white uppercase">
                sec_diff.py EDGAR Monitor
              </h3>
            </div>
            <span className="font-mono-num text-[10px] text-slate-400">
              {AUTOMATION_SPEC.monitoredForms.length} forms
            </span>
          </div>

          <div className="flex flex-wrap gap-1">
            {AUTOMATION_SPEC.monitoredForms.map((f) => (
              <span
                key={f}
                className="rounded border border-slate-700 bg-slate-900 px-1.5 py-0.5 font-mono-num text-[10px] text-cyan-300"
              >
                {f}
              </span>
            ))}
          </div>

          <div className="overflow-hidden rounded-lg border border-slate-800/80">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#080C14] text-[10px] text-slate-400 uppercase">
                <tr>
                  <th className="px-2.5 py-1.5">Ticker</th>
                  <th className="px-2.5 py-1.5">CIK</th>
                  <th className="px-2.5 py-1.5">Resolution</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 bg-[#0A101B]">
                {AUTOMATION_SPEC.watchlist.map((w) => (
                  <tr key={w.ticker}>
                    <td className="px-2.5 py-1.5 font-mono-num font-bold text-white">{w.ticker}</td>
                    <td className="px-2.5 py-1.5 font-mono-num text-[11px] text-cyan-300">{w.cik}</td>
                    <td className="px-2.5 py-1.5 text-[11px] text-slate-400">{w.mode}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="space-y-1.5 pt-1">
            <div className="text-[10px] font-semibold tracking-wider text-slate-400 uppercase">
              9 Frontier OS Red-Alert Triggers
            </div>
            <div className="grid grid-cols-1 gap-1.5">
              {AUTOMATION_SPEC.triggerRules.map((r) => (
                <div
                  key={r.id}
                  className="flex items-start justify-between gap-2 rounded border border-slate-800/80 bg-[#080C14] px-2.5 py-1.5 text-[11px]"
                >
                  <div>
                    <span className="font-mono-num font-semibold text-slate-200">{r.id}</span>
                    <span className="ml-2 text-slate-400">{r.scope}</span>
                  </div>
                  <span
                    className={`shrink-0 rounded px-1.5 py-0.5 font-mono-num text-[10px] font-bold ${
                      r.severity === 'CRITICAL'
                        ? 'bg-rose-500/15 text-rose-300'
                        : 'bg-amber-500/15 text-amber-300'
                    }`}
                  >
                    +{r.weight}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Fail-Closed Hooks + Daily Cron */}
        <div className="space-y-4 lg:col-span-7">
          <div className="space-y-3 rounded-xl border border-slate-800 bg-[#0D131F] p-5">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-400" />
                <h3 className="text-xs font-bold tracking-wider text-white uppercase">
                  Fail-Closed Cursor Hooks ({AUTOMATION_SPEC.hooksFile})
                </h3>
              </div>
              <span className="rounded border border-emerald-500/40 bg-emerald-500/10 px-2 py-0.5 font-mono-num text-[10px] font-bold text-emerald-300">
                version: 1 · failClosed: true
              </span>
            </div>

            <div className="space-y-2">
              {AUTOMATION_SPEC.hooks.map((h) => (
                <div
                  key={h.event}
                  className="rounded-lg border border-slate-800/90 bg-[#080C14] p-3"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-mono-num text-xs font-bold text-cyan-300">
                      {h.event}
                    </span>
                    <div className="flex items-center gap-2 font-mono-num text-[10px]">
                      <span className="rounded bg-emerald-500/15 px-1.5 py-0.5 text-emerald-300">
                        failClosed: {String(h.failClosed)}
                      </span>
                      <span className="text-slate-400">timeout: {h.timeout}</span>
                      <span className="text-rose-300">deny =&gt; exit 2</span>
                    </div>
                  </div>
                  <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">{h.blocks}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="space-y-3 rounded-xl border border-slate-800 bg-[#0D131F] p-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Clock className="h-4 w-4 text-amber-400" />
                <h3 className="text-xs font-bold tracking-wider text-white uppercase">
                  Daily /automate Cron Schedule
                </h3>
              </div>
              <span className="rounded border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 font-mono-num text-[10px] font-bold text-amber-300">
                {AUTOMATION_SPEC.cronExpression} · {AUTOMATION_SPEC.timezone}
              </span>
            </div>

            <p className="text-xs leading-relaxed text-slate-300">
              Polls SEC EDGAR via <code className="font-mono-num text-cyan-300">sec_diff.py --json</code> and scans T-48h catalyst windows every morning at 6:30 AM ET. Fires the 6-node <code className="font-mono-num text-cyan-300">frontier-thinking</code> swarm only on HIGH/CRITICAL diffs or T-48h catalysts—emitting a max-3-line brief plus an X alert candidate.
            </p>

            <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
              {AUTOMATION_SPEC.swarmNodes.map((node, i) => (
                <div
                  key={node}
                  className="rounded-lg border border-slate-800/80 bg-[#080C14] px-2.5 py-2 font-mono-num text-[11px] text-slate-200"
                >
                  <span className="mr-1.5 text-cyan-400">0{i + 1}</span>
                  {node}
                </div>
              ))}
            </div>

            <div className="rounded-lg border border-slate-800 bg-[#070B12] px-3 py-2 font-mono-num text-[11px] text-slate-400">
              Config: <span className="text-slate-200">{AUTOMATION_SPEC.configFile}</span> · Guard:{' '}
              <span className="text-slate-200">{AUTOMATION_SPEC.guardScript}</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
