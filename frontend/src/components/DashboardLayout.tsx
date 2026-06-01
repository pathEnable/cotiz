"use client";

import { useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { useAuthStore } from '@/store/authStore';
import { LayoutDashboard, Users, CreditCard, LogOut, Menu, Wallet, BookOpen, TrendingUp, UserPlus, Receipt } from 'lucide-react';
import Link from 'next/link';

type NavItem = {
  href: string;
  label: string;
  icon: React.ReactNode;
  roles: string[]; // which roles can see this item
};

const allNavItems: NavItem[] = [
  {
    href: '/dashboard',
    label: 'Tableau de bord',
    icon: <LayoutDashboard className="mr-3 h-5 w-5" />,
    roles: ['super_admin', 'admin', 'tresorier', 'membre'],
  },
  {
    href: '/members',
    label: 'Membres',
    icon: <Users className="mr-3 h-5 w-5" />,
    roles: ['super_admin', 'admin'],
  },
  {
    href: '/cotisations',
    label: 'Cotisations',
    icon: <CreditCard className="mr-3 h-5 w-5" />,
    roles: ['super_admin', 'admin', 'tresorier', 'membre'],
  },
  {
    href: '/tontines',
    label: 'Tontines',
    icon: <Wallet className="mr-3 h-5 w-5" />,
    roles: ['super_admin', 'admin', 'tresorier'],
  },
  {
    href: '/comptabilite',
    label: 'Comptabilité',
    icon: <BookOpen className="mr-3 h-5 w-5" />,
    roles: ['super_admin', 'admin', 'tresorier'],
  },
  {
    href: '/analytics',
    label: 'Analytics IA',
    icon: <TrendingUp className="mr-3 h-5 w-5" />,
    roles: ['super_admin', 'admin', 'tresorier'],
  },
  {
    href: '/invitations',
    label: 'Invitations',
    icon: <UserPlus className="mr-3 h-5 w-5" />,
    roles: ['super_admin', 'admin'],
  },
];

const roleLabels: Record<string, string> = {
  super_admin: 'Super Admin',
  admin: 'Administrateur',
  tresorier: 'Trésorier',
  membre: 'Membre',
};

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, logout, role } = useAuthStore();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, router]);

  if (!isAuthenticated) return null;

  const visibleNavItems = allNavItems.filter(item => role && item.roles.includes(role));

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-gray-200 hidden md:flex flex-col">
        <div className="h-16 flex items-center px-6 border-b border-gray-200">
          <h1 className="text-xl font-bold text-blue-600">CotizPro</h1>
        </div>

        {/* Role badge */}
        <div className="px-4 py-3 border-b border-gray-100">
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
            {role ? roleLabels[role] || role : ''}
          </span>
        </div>

        <nav className="flex-1 px-4 py-4 space-y-1">
          {visibleNavItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors ${
                  isActive
                    ? 'text-gray-900 bg-gray-100'
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`}
              >
                <span className={isActive ? 'text-gray-500' : 'text-gray-400'}>{item.icon}</span>
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="p-4 border-t border-gray-200">
          <button onClick={logout} className="flex items-center w-full px-2 py-2 text-sm font-medium text-red-600 hover:bg-red-50 rounded-md">
            <LogOut className="mr-3 h-5 w-5" />
            Déconnexion
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <header className="bg-white border-b border-gray-200 h-16 flex items-center px-4 md:hidden">
          <button className="text-gray-500 hover:text-gray-900">
            <Menu className="h-6 w-6" />
          </button>
          <h1 className="ml-4 text-xl font-bold text-blue-600">CotizPro</h1>
          {role && (
            <span className="ml-auto inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
              {roleLabels[role] || role}
            </span>
          )}
        </header>
        <div className="flex-1 overflow-auto p-4 md:p-8">
          {children}
        </div>
      </main>
    </div>
  );
}
