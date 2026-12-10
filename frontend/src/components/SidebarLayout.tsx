import React from 'react';
import {
  LayoutDashboard,
  BrainCircuit,
  Layers,
  AlertTriangle,
  Gauge,
  DollarSign,
  Compass,
  BookOpen,
  FileText,
  Database,
  Settings,
  Sun,
  Moon,
  LogOut,
  Server,
} from 'lucide-react';
import { AuthSession, NavSection, TenantInfo } from '../types';

interface Props {
  session: AuthSession;
  activeNav: NavSection;
  onSelectNav: (nav: NavSection) => void;
  tenants: TenantInfo[];
  selectedTenantId: string;
  onSelectTenant: (id: string) => void;
  darkMode: boolean;
  onToggleTheme: () => void;
  onLogout: () => void;
  aiDemoMode: boolean;
  children: React.ReactNode;
}

const NAV_ITEMS: { id: NavSection; label: string; icon: React.FC<any>; perm: string }[] = [
  { id: 'overview', label: 'Executive Overview', icon: LayoutDashboard, perm: 'read:dashboard' },
  { id: 'intelligence', label: 'Operational Intelligence', icon: BrainCircuit, perm: 'read:intelligence' },
  { id: 'batch', label: 'Batch Workload Analysis', icon: Layers, perm: 'read:batch' },
  { id: 'incidents', label: 'Incident Intelligence', icon: AlertTriangle, perm: 'read:incidents' },
  { id: 'capacity', label: 'Capacity Intelligence', icon: Gauge, perm: 'read:capacity' },
  { id: 'value', label: 'Business Value Discovery', icon: DollarSign, perm: 'read:value' },
  { id: 'modernization', label: 'Modernization Assessment', icon: Compass, perm: 'read:modernization' },
  { id: 'knowledge', label: 'AI Knowledge Assistant', icon: BookOpen, perm: 'read:knowledge' },
  { id: 'reports', label: 'Customer Reports', icon: FileText, perm: 'read:reports' },
  { id: 'data', label: 'Data Management', icon: Database, perm: 'read:dashboard' },
  { id: 'admin', label: 'Administration', icon: Settings, perm: 'read:dashboard' },
];

export const SidebarLayout: React.FC<Props> = ({
  session,
  activeNav,
  onSelectNav,
  tenants,
  selectedTenantId,
  onSelectTenant,
  darkMode,
  onToggleTheme,
  onLogout,
  aiDemoMode,
  children,
}) => {
  const hasPerm = (p: string) => session.permissions.includes('*') || session.permissions.includes(p);

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Sidebar */}
      <aside className="w-64 shrink-0 border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 flex flex-col">
        <div className="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-brand-600 text-white">
            <Server className="w-5 h-5" />
          </div>
          <div>
            <div className="font-bold text-sm tracking-tight">Kyndryl MIVOP</div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400">Mainframe Intelligence</div>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.filter((item) => hasPerm(item.perm)).map((item) => {
            const Icon = item.icon;
            const active = activeNav === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onSelectNav(item.id)}
                className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium transition ${
                  active
                    ? 'bg-brand-600 text-white shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="p-3 border-t border-slate-200 dark:border-slate-800 space-y-2 text-xs">
          <div className="px-2 py-1.5 rounded-md bg-slate-100 dark:bg-slate-800">
            <div className="font-semibold truncate">{session.full_name}</div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 uppercase">{session.role.replace(/_/g, ' ')}</div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={onToggleTheme}
              className="flex-1 flex items-center justify-center gap-1.5 px-2.5 py-1.5 rounded-md border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800"
            >
              {darkMode ? <Sun className="w-3.5 h-3.5" /> : <Moon className="w-3.5 h-3.5" />}
              <span>{darkMode ? 'Light' : 'Dark'}</span>
            </button>
            <button
              onClick={onLogout}
              className="flex items-center justify-center gap-1.5 px-2.5 py-1.5 rounded-md border border-red-200 dark:border-red-900/60 text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/40"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-amber-500/15 text-amber-600 dark:text-amber-300 border border-amber-500/30">
              SIMULATED TELEMETRY
            </span>
            {aiDemoMode && (
              <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-sky-500/15 text-sky-600 dark:text-sky-300 border border-sky-500/30">
                AI: DETERMINISTIC DEMO MODE
              </span>
            )}
          </div>

          <div className="flex items-center gap-3">
            <label className="text-xs text-slate-500 dark:text-slate-400">Customer Tenant:</label>
            <select
              aria-label="Customer Tenant Selector"
              value={selectedTenantId}
              disabled={session.role !== 'platform_admin'}
              onChange={(e) => onSelectTenant(e.target.value)}
              className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-2.5 py-1.5 disabled:opacity-70"
            >
              {tenants.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                </option>
              ))}
            </select>
          </div>
        </header>

        <main className="flex-1 p-6 overflow-y-auto">{children}</main>
      </div>
    </div>
  );
};
