import React, { useEffect, useState } from 'react';
import { apiFetch, getStoredToken } from './api/client';
import { AuthSession, NavSection, TenantInfo } from './types';
import { LoginView } from './components/LoginView';
import { SidebarLayout } from './components/SidebarLayout';
import { OverviewView } from './components/OverviewView';
import { IntelligenceView } from './components/IntelligenceView';
import { BatchView } from './components/BatchView';
import { IncidentsView } from './components/IncidentsView';
import { CapacityView } from './components/CapacityView';
import { BusinessValueView } from './components/BusinessValueView';
import { ModernizationView } from './components/ModernizationView';
import { KnowledgeView } from './components/KnowledgeView';
import { ReportsView } from './components/ReportsView';
import { DataManagementView } from './components/DataManagementView';
import { AdminView } from './components/AdminView';

export function App() {
  const [session, setSession] = useState<AuthSession | null>(null);
  const [activeNav, setActiveNav] = useState<NavSection>('overview');
  const [tenants, setTenants] = useState<TenantInfo[]>([]);
  const [selectedTenantId, setSelectedTenantId] = useState<string>('');
  const [darkMode, setDarkMode] = useState<boolean>(true);
  const [aiDemoMode, setAiDemoMode] = useState<boolean>(true);
  const [booting, setBooting] = useState<boolean>(true);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode);
  }, [darkMode]);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setBooting(false);
      return;
    }
    apiFetch('/auth/me')
      .then((me) => {
        setSession({
          access_token: token,
          user_id: me.id,
          email: me.email,
          full_name: me.full_name,
          role: me.role,
          tenant_id: me.tenant_id,
          tenant_name: 'Loaded Tenant',
          permissions: me.permissions,
        });
        setSelectedTenantId(me.tenant_id);
      })
      .catch(() => {
        localStorage.removeItem('mivop_token');
      })
      .finally(() => setBooting(false));
  }, []);

  useEffect(() => {
    if (!session) return;
    setSelectedTenantId(session.tenant_id);
    apiFetch<TenantInfo[]>('/admin/tenants').then(setTenants).catch(() => {});
    apiFetch('/admin/ai-config').then((c) => setAiDemoMode(Boolean(c.demo_mode))).catch(() => {});
  }, [session]);

  const handleLogout = () => {
    localStorage.removeItem('mivop_token');
    setSession(null);
    setActiveNav('overview');
  };

  if (booting) {
    return <div className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-400 text-sm">Initializing MIVOP...</div>;
  }

  if (!session) {
    return <LoginView onLogin={setSession} />;
  }

  const tid = selectedTenantId || session.tenant_id;

  return (
    <SidebarLayout
      session={session}
      activeNav={activeNav}
      onSelectNav={setActiveNav}
      tenants={tenants}
      selectedTenantId={tid}
      onSelectTenant={setSelectedTenantId}
      darkMode={darkMode}
      onToggleTheme={() => setDarkMode(!darkMode)}
      onLogout={handleLogout}
      aiDemoMode={aiDemoMode}
    >
      {activeNav === 'overview' && <OverviewView tenantId={tid} />}
      {activeNav === 'intelligence' && <IntelligenceView tenantId={tid} permissions={session.permissions} />}
      {activeNav === 'batch' && <BatchView tenantId={tid} />}
      {activeNav === 'incidents' && <IncidentsView tenantId={tid} />}
      {activeNav === 'capacity' && <CapacityView tenantId={tid} />}
      {activeNav === 'value' && <BusinessValueView tenantId={tid} permissions={session.permissions} />}
      {activeNav === 'modernization' && <ModernizationView tenantId={tid} />}
      {activeNav === 'knowledge' && <KnowledgeView tenantId={tid} />}
      {activeNav === 'reports' && <ReportsView tenantId={tid} permissions={session.permissions} />}
      {activeNav === 'data' && <DataManagementView tenantId={tid} permissions={session.permissions} />}
      {activeNav === 'admin' && <AdminView tenantId={tid} />}
    </SidebarLayout>
  );
}

export default App;
