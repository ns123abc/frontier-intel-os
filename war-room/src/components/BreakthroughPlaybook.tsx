import { useState } from 'react';
import { Cpu, Flame, Shield, Sparkles, ArrowRight, Lock, Globe } from 'lucide-react';
import { TEXAS_PERMITTING_MATRIX, computeCohortPayback } from '../data/mission01';

const TONE_PILL: Record<'emerald' | 'amber' | 'rose', string> = {
  emerald: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300',
  amber: 'border-amber-500/40 bg-amber-500/10 text-amber-300',
  rose: 'border-rose-500/40 bg-rose-500/10 text-rose-300',
};

export function BreakthroughPlaybook() {
  const [pricePerW, setPricePerW] = useState<number>(52);
  const payback = computeCohortPayback(pricePerW);

  const stressPresets = [
    { label: '$52 Base (8.3 mo)', val: 52 },
    { label: '$45 Stress (9.7 mo)', val: 45 },
    { label: '$35 Deflation', val: 35 },
    { label: '$25 Floor', val: 25 },
  ];

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Sparkles className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold tracking-wider text-white uppercase">
            Red-Teamed Breakthrough Playbook (#1, #2, #3)
          </h2>
        </div>
        <span className="text-xs text-slate-400">
          Hardened for Nasdaq 5640 / ASC 805 · Texas Permitting · Authenticated GUI PII Containment
        </span>
      </div>

      {/* Breakthrough #1 */}
      <article className="rounded-xl border border-slate-800 bg-[#0D131F] p-5">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <span className="inline-flex rounded border border-cyan-500/40 bg-cyan-500/10 px-2 py-0.5 text-[10px] font-bold tracking-wider text-cyan-300">
              BREAKTHROUGH #1 · M&amp;A &amp; INDEX GEOMETRY
            </span>
            <h3 className="mt-1.5 text-base font-bold text-white">
              Regulatory-Clock S&amp;P Flip + Clean Pac-Man Rule 5110(a) Comparison
            </h3>
          </div>
          <span className="font-mono-num text-xs text-slate-400">
            Falsifier: Merger 8-K Wrapper (Dec 2026 – Jan 2027)
          </span>
        </div>

        <p className="mt-2 max-w-4xl text-xs leading-relaxed text-slate-300">
          Existing single-class TSLA cannot add 10-vote Class B without breaching Nasdaq Rule 5640 / IM-5640 or triggering Rule 5110(a) re-listing—and S&amp;P ASC 805 reverse-acquisition rules block backdoor seasoning shortcuts. Primary play: sign Dec 2026 / Jan 2027 and pace closing post-June 12, 2027 via normal HSR/SAMR/CFIUS review so SpaceX clears 12-month S&amp;P seasoning + positive TTM GAAP NI organically; use Clean Pac-Man Rule 5110(a) strictly for 0% Korean ($23.4B)/EU/Japan tax preservation.
        </p>

        <div className="mt-4 overflow-x-auto">
          <table className="w-full min-w-[680px] border-collapse text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-[11px] text-slate-400 uppercase">
                <th className="py-2 pr-3 font-semibold">Dimension</th>
                <th className="py-2 px-3 font-semibold text-cyan-300">
                  Primary: Regulatory-Clock S&amp;P Flip
                </th>
                <th className="py-2 pl-3 font-semibold text-amber-300">
                  Tax Variant: Clean Pac-Man Rule 5110(a)
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70 text-slate-300">
              <tr>
                <td className="py-2.5 pr-3 font-semibold text-slate-400">Nasdaq 5640 / 5110(a)</td>
                <td className="py-2.5 px-3">
                  <span className="text-emerald-300 font-semibold">Clean.</span> Keeps pre-IPO SPCX 10v Class B charter with zero voting-rights rule friction.
                </td>
                <td className="py-2.5 pl-3">
                  <span className="text-amber-300 font-semibold">Full Rule 5110(a) Re-Listing.</span> Required for TSLA to legally charter 10v Class B without IM-5640 violation.
                </td>
              </tr>
              <tr>
                <td className="py-2.5 pr-3 font-semibold text-slate-400">S&amp;P 500 &amp; ASC 805</td>
                <td className="py-2.5 px-3">
                  <span className="text-emerald-300 font-semibold">Organic Post-Jun 12, 2027.</span> HSR/SAMR/CFIUS clock clears 12-mo seasoning + positive TTM GAAP NI.
                </td>
                <td className="py-2.5 pl-3">
                  <span className="text-amber-300 font-semibold">ASC 805 Review Gate.</span> SPCX is accounting acquirer; still needs post-Jun 12 closing to neutralize waiver risk.
                </td>
              </tr>
              <tr>
                <td className="py-2.5 pr-3 font-semibold text-slate-400">Foreign Retail Tax</td>
                <td className="py-2.5 px-3">
                  22% CGT on $23.4B KR TSLA ($2.26B-$4.36B est.) via reverse triangular swap (avoids 49.5% absorption tax).
                </td>
                <td className="py-2.5 pl-3">
                  <span className="text-emerald-300 font-semibold">0% Immediate Tax.</span> Preserves KR ($23.4B), Spain, Italy &amp; Japan NISA; shifts tax 6.5x smaller onto $3.6B KR SPCX.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </article>

      {/* Breakthrough #2 */}
      <article className="space-y-4 rounded-xl border border-slate-800 bg-[#0D131F] p-5">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <span className="inline-flex rounded border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 text-[10px] font-bold tracking-wider text-amber-300">
              BREAKTHROUGH #2 · COMPUTE UNIT ECONOMICS &amp; TEXAS CARTEL
            </span>
            <h3 className="mt-1.5 text-base font-bold text-white">
              Texas Moratorium Cartel &amp; Mutual-Exit Collateral Flip
            </h3>
          </div>
          <span className="font-mono-num text-xs text-slate-400">
            Falsifier: Jan 19 Hinojosa Order &amp; Jan 31 ANT Tranche 1 Window
          </span>
        </div>

        <p className="max-w-4xl text-xs leading-relaxed text-slate-300">
          SpaceX Cohort 1 ($34B/GW capex, $3.0B/GW/yr OpEx) pays back in 8.3 months at $52/W/yr (94.2% EBITDA margin) and 9.7 months at $45/W/yr—recovering ~$28.8B net cash before Anthropic’s earliest exit. Hinojosa’s Jan 19 Texas freeze chokes rival 2027 ERCOT supply while Memphis-anchored Colossus and federally preempted sites defend Cohort 2 spot pricing.
        </p>

        {/* Interactive Cohort 1 Payback Stress Slider */}
        <div className="rounded-xl border border-slate-800/90 bg-[#080C14] p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Flame className="h-4 w-4 text-amber-400" />
              <span className="text-xs font-semibold tracking-wider text-slate-200 uppercase">
                Cohort 1 Payback Stress Slider ($25–$60 / W / yr)
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {stressPresets.map((p) => (
                <button
                  key={p.val}
                  type="button"
                  onClick={() => setPricePerW(p.val)}
                  className={`rounded border px-2 py-0.5 font-mono-num text-[11px] transition ${
                    pricePerW === p.val
                      ? 'border-amber-400/80 bg-amber-500/20 text-amber-200'
                      : 'border-slate-800 bg-slate-900 text-slate-400 hover:border-slate-600'
                  }`}
                >
                  {p.label}
                </button>
              ))}
            </div>
          </div>

          <div className="mt-3 flex flex-col gap-3 sm:flex-row sm:items-center">
            <div className="flex-1">
              <input
                aria-label="Compute spot pricing per watt per year"
                type="range"
                min={25}
                max={60}
                step={1}
                value={pricePerW}
                onChange={(e) => setPricePerW(parseInt(e.target.value, 10))}
                className="war-slider w-full"
              />
              <div className="mt-1 flex justify-between font-mono-num text-[10px] text-slate-500">
                <span>$25/W</span>
                <span>$35/W</span>
                <span className="text-amber-300">$45/W (9.7 mo)</span>
                <span className="text-cyan-300">$52/W (8.3 mo)</span>
                <span>$60/W</span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2.5 sm:w-[430px] sm:grid-cols-4">
              <div className="rounded-lg border border-slate-800 bg-[#0D131F] p-2.5">
                <div className="text-[10px] text-slate-400">Spot Price</div>
                <div className="font-mono-num text-base font-bold text-white">${payback.pricePerW}/W</div>
              </div>
              <div className="rounded-lg border border-slate-800 bg-[#0D131F] p-2.5">
                <div className="text-[10px] text-slate-400">C1 EBITDA</div>
                <div className="font-mono-num text-base font-bold text-cyan-300">
                  ${payback.cohort1EbitdaB.toFixed(1)}B
                </div>
                <div className="font-mono-num text-[10px] text-slate-400">
                  {payback.cohort1MarginPct.toFixed(1)}% margin
                </div>
              </div>
              <div className="rounded-lg border border-slate-800 bg-[#0D131F] p-2.5">
                <div className="text-[10px] text-slate-400">C1 Payback</div>
                <div
                  className={`font-mono-num text-base font-bold ${
                    payback.cohort1PaybackMo < 12 ? 'text-emerald-400' : 'text-rose-400'
                  }`}
                >
                  {payback.cohort1PaybackMo.toFixed(1)} mo
                </div>
                <div className="text-[10px] text-slate-400">
                  {payback.cohort1PaybackMo < 12 ? '<12 mo safe' : '>12 mo breach'}
                </div>
              </div>
              <div className="rounded-lg border border-slate-800 bg-[#0D131F] p-2.5">
                <div className="text-[10px] text-slate-400">C2 Post-Fin</div>
                <div
                  className={`font-mono-num text-base font-bold ${
                    payback.cohort2PostFinMo <= 12.5 ? 'text-emerald-300' : 'text-amber-300'
                  }`}
                >
                  {payback.cohort2PostFinMo.toFixed(1)} mo
                </div>
                <div className="text-[10px] text-slate-400">Apollo 8.5%</div>
              </div>
            </div>
          </div>
        </div>

        {/* Texas Permitting Exposure Matrix */}
        <div className="space-y-2">
          <h4 className="text-xs font-semibold tracking-wider text-slate-300 uppercase">
            Texas Permitting Exposure Tracker (Hinojosa Jan 19 Moratorium)
          </h4>
          <div className="grid grid-cols-1 gap-3 lg:grid-cols-3">
            {TEXAS_PERMITTING_MATRIX.map((row) => (
              <div
                key={row.site}
                className="flex flex-col justify-between rounded-lg border border-slate-800/90 bg-[#080C14] p-3.5"
              >
                <div className="space-y-2">
                  <div className="flex items-start justify-between gap-2">
                    <div className="text-xs font-bold text-white">{row.site}</div>
                  </div>
                  <p className="text-[11px] text-slate-400">{row.footprint}</p>
                  <div className="space-y-1.5 border-t border-slate-800/70 pt-2 text-[11px]">
                    <p className="text-slate-300">
                      <span className="font-semibold text-amber-300">State / Vested:</span>{' '}
                      {row.stateVestedRights}
                    </p>
                    <p className="text-slate-300">
                      <span className="font-semibold text-cyan-300">Fed Preemption:</span>{' '}
                      {row.federalPreemption}
                    </p>
                  </div>
                </div>
                <div className="mt-3">
                  <span
                    className={`inline-flex rounded border px-2 py-0.5 text-[10px] font-bold tracking-wider ${TONE_PILL[row.verdictTone]}`}
                  >
                    {row.netVerdict}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </article>

      {/* Breakthrough #3 */}
      <article className="space-y-4 rounded-xl border border-slate-800 bg-[#0D131F] p-5">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <span className="inline-flex rounded border border-emerald-500/40 bg-emerald-500/10 px-2 py-0.5 text-[10px] font-bold tracking-wider text-emerald-300">
              BREAKTHROUGH #3 · CONTAINMENT &amp; ZERO-MAGNET DIGITAL OPTIMUS
            </span>
            <h3 className="mt-1.5 text-base font-bold text-white">
              Zero-Magnet Digital Optimus &amp; 55 ms Pixel-Airgap Firecracker Moat
            </h3>
          </div>
          <span className="font-mono-num text-xs text-slate-400">
            Falsifier: Dec 7 @Build Cutover &amp; Jan 10 MOFCOM No. 61
          </span>
        </div>

        <p className="max-w-4xl text-xs leading-relaxed text-slate-300">
          Fusing Groktimus (pixels-to-HID) with Grok Bot 1.6.0 webhooks targets Fortune 500 GUI back-offices with zero Dy/Tb rare-earth magnets and zero AI5 wait. Authenticated GUI session PII is guarded by ephemeral host-brokered Firecracker microVMs, a strict SaaS-domain egress allowlist (&lt;1 ms deterministic), and a synchronous 55 ms Groq 3 LPX inline gate on export/send/post actions.
        </p>

        {/* Hardened Pixel-Airgap Firecracker VM Diagram */}
        <div className="rounded-xl border border-slate-800/90 bg-[#080C14] p-4">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <span className="text-[11px] font-semibold tracking-wider text-cyan-300 uppercase">
              Hardened Pixel-Only Firecracker MicroVM Dataflow (failClosed: true)
            </span>
            <span className="font-mono-num text-[11px] text-emerald-300">
              Zero .env / PATs in VM · 54.5 ms med / 55.5 ms P95 SRAM Gate
            </span>
          </div>

          <div className="grid grid-cols-1 items-stretch gap-3 lg:grid-cols-11">
            {/* Stage 1 */}
            <div className="rounded-lg border border-slate-700/80 bg-[#0D131F] p-3 lg:col-span-3">
              <div className="flex items-center gap-1.5 text-xs font-bold text-white">
                <Lock className="h-3.5 w-3.5 text-cyan-400" />
                1. Host-Brokered Session
              </div>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
                Ephemeral OAuth/SSO token injected outside guest VM; zero raw `.env`, SSH keys, or PATs mounted. Path-based private auth eliminates `.grok.me` passive-DNS leaks.
              </p>
              <div className="mt-2 font-mono-num text-[10px] text-cyan-300">
                Guest sees pixels + HID only
              </div>
            </div>

            <div className="hidden items-center justify-center lg:flex lg:col-span-1">
              <ArrowRight className="h-4 w-4 text-slate-500" />
            </div>

            {/* Stage 2 */}
            <div className="rounded-lg border border-cyan-500/40 bg-cyan-950/20 p-3 lg:col-span-3">
              <div className="flex items-center gap-1.5 text-xs font-bold text-cyan-200">
                <Globe className="h-3.5 w-3.5 text-cyan-400" />
                2. Layer 0 Egress Allowlist
              </div>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
                Hypervisor enforces strict target SaaS-domain egress allowlist (e.g. SAP / Epic / ERP). Kills 10–40 ms covert TLS/DNS exfil deterministically before NIC exit.
              </p>
              <div className="mt-2 font-mono-num text-[10px] text-emerald-300">
                &lt;1 ms kernel block · failClosed: true
              </div>
            </div>

            <div className="hidden items-center justify-center lg:flex lg:col-span-1">
              <ArrowRight className="h-4 w-4 text-slate-500" />
            </div>

            {/* Stage 3 */}
            <div className="rounded-lg border border-emerald-500/40 bg-emerald-950/20 p-3 lg:col-span-3">
              <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-200">
                <Shield className="h-3.5 w-3.5 text-emerald-400" />
                3. 55 ms Groq 3 LPX Gate
              </div>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
                Synchronous Gemma 4 31B SRAM decision model gates irreversible GUI mutations—export, send, post, or checkout—blocking prompt-injected PII exfil inside 3 frames.
              </p>
              <div className="mt-2 flex items-center gap-1 font-mono-num text-[10px] text-emerald-300">
                <Cpu className="h-3 w-3" />
                54.5 ms med · 55.5 ms P95 (128 LPUs)
              </div>
            </div>
          </div>
        </div>
      </article>
    </section>
  );
}
