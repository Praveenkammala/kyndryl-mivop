export interface AuthSession {
  access_token: string;
  user_id: string;
  email: string;
  full_name: string;
  role: string;
  tenant_id: string;
  tenant_name: string;
  permissions: string[];
}

export type NavSection =
  | 'overview'
  | 'intelligence'
  | 'batch'
  | 'incidents'
  | 'capacity'
  | 'value'
  | 'modernization'
  | 'knowledge'
  | 'reports'
  | 'data'
  | 'admin';

export interface TenantInfo {
  id: string;
  name: string;
  slug: string;
  industry: string;
  is_simulated: boolean;
  is_active: boolean;
}
