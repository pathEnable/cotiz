import { create } from 'zustand';

type RoleType = 'super_admin' | 'admin' | 'tresorier' | 'membre';

interface AuthState {
  token: string | null;
  role: RoleType | null;
  tenantId: number | null;
  isAuthenticated: boolean;
  setAuth: (token: string, role: RoleType, tenantId: number) => void;
  logout: () => void;
  isAdmin: () => boolean;
  isTresorier: () => boolean;
  isMembre: () => boolean;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  token: typeof window !== 'undefined' ? localStorage.getItem('token') : null,
  role: typeof window !== 'undefined' ? localStorage.getItem('role') as RoleType | null : null,
  tenantId: typeof window !== 'undefined' ? Number(localStorage.getItem('tenantId')) || null : null,
  isAuthenticated: typeof window !== 'undefined' ? !!localStorage.getItem('token') : false,
  
  setAuth: (token, role, tenantId) => {
    localStorage.setItem('token', token);
    localStorage.setItem('role', role);
    localStorage.setItem('tenantId', String(tenantId));
    set({ token, role, tenantId, isAuthenticated: true });
  },
  
  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    localStorage.removeItem('tenantId');
    set({ token: null, role: null, tenantId: null, isAuthenticated: false });
  },

  isAdmin: () => {
    const role = get().role;
    return role === 'super_admin' || role === 'admin';
  },

  isTresorier: () => {
    const role = get().role;
    return role === 'tresorier';
  },

  isMembre: () => {
    const role = get().role;
    return role === 'membre';
  },
}));
