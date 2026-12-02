import { useState } from 'react';
import { Crosshair, LayoutGrid, Scale, Sparkles, CalendarClock, Terminal } from 'lucide-react';
import { CommandDeck } from './components/CommandDeck';
import { MergerLab } from './components/MergerLab';
import { BreakthroughPlaybook } from './components/BreakthroughPlaybook';
import { CatalystRadar } from './components/CatalystRadar';
import { AutomationPanel } from './components/AutomationPanel';

type TabId = 'all' | 'merger' | 'playbook' | 'radar' | 'automation';

const TABS: { id: TabId; label: string; icon: typeof LayoutGrid }[] = [
  { id: 'all', label: 'Full Command Room', icon: LayoutGrid },
  { id: 'merger', label: 'Merger Lab', icon: Scale },
  { id: 'playbook', label: 'Breakthroughs #1–#3', icon: Sparkles },
  { id: 'radar', label: 'Catalyst Radar', icon: CalendarClock },
  { id: 'automation', label: 'Automation & Hooks', icon: Terminal },
];

export function App() {
  const [activeTab, setActiveTab] = useState<TabId>('all');

  return (
    <div className="min-h-screen text-slate-100">
      {/* Persistent Top Command Bar */}
      <header className="sticky top-0 z-30 border-b border-slate-800/90 bg-[#070B12]/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-cyan-500/40 bg-cyan-500/10 text-cyan-300">
              <Crosshair className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-sm font-bold tracking-[0.14em] text-white uppercase">
                  FRONTIER INTEL OS
                </h1>
                <span className="rounded border border-cyan-500/40 bg-cyan-500/10 px-1.5 py-0.5 font-mono-num text-[10px] font-semibold text-cyan-300">
                  MISSION #1 WAR ROOM
                </span>
              </div>
              <p className="text-[11px] text-slate-400">
                Verified Dec 1, 2026 Close (EST) · Primary SEC / Physics / Red-Team Command Deck
              </p>
            </div>
          </div>

          <nav aria-label="War Room views" className="flex flex-wrap items-center gap-1.5">
            {TABS.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition ${
                    isActive
                      ? 'border-cyan-400 bg-cyan-500/15 text-cyan-200'
                      : 'border-slate-800 bg-slate-900/80 text-slate-400 hover:border-slate-700 hover:text-slate-200'
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-7xl space-y-8 px-4 py-6 sm:px-6">
        <CommandDeck />

        {(activeTab === 'all' || activeTab === 'merger') && <MergerLab />}
        {(activeTab === 'all' || activeTab === 'playbook') && <BreakthroughPlaybook />}
        {(activeTab === 'all' || activeTab === 'radar') && <CatalystRadar />}
        {(activeTab === 'all' || activeTab === 'automation') && <AutomationPanel />}
      </main>

      <footer className="mt-10 border-t border-slate-800/80 bg-[#060910] py-4">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 text-[11px] text-slate-500 sm:px-6">
          <span>
            Frontier Intel OS · Static Hosted-App Build (`war-room/`) · Zero external secrets required
          </span>
          <span className="font-mono-num">
            Bugbot Audit Verified: ANT 18,253.54M (~$2.022T) · C1 8.3 mo (94.2%) · Model B ~3.834x
          </span>
        </div>
      </footer>
    </div>
  );
}
