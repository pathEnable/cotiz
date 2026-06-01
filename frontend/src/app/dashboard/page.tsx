"use client";

import { useEffect, useState } from 'react';
import DashboardLayout from '@/components/DashboardLayout';
import api from '@/services/api';
import { Users, AlertCircle, Wallet, TrendingUp } from 'lucide-react';

interface MemberAtRisk {
  id: number;
  name: string;
  score: number;
}

interface Summary {
  total_collected_this_month: number;
  active_members: number;
  late_payments: number;
  total_treasury: number;
  forecast_trend?: string;
  members_at_risk?: MemberAtRisk[];
}

export default function Dashboard() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await api.get('/api/dashboard/summary/extended');
        setSummary(response.data);
      } catch (error) {
        console.error('Failed to fetch dashboard summary', error);
      } finally {
        setLoading(false);
      }
    };
    fetchSummary();
  }, []);

  if (loading || !summary) {
    return (
      <DashboardLayout>
        <div className="animate-pulse flex space-x-4">
          <div className="flex-1 space-y-4 py-1">
            <div className="h-4 bg-gray-200 rounded w-3/4"></div>
            <div className="space-y-2">
              <div className="h-4 bg-gray-200 rounded"></div>
              <div className="h-4 bg-gray-200 rounded w-5/6"></div>
            </div>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  const stats = [
    { name: 'Trésorerie Globale', value: `${summary.total_treasury} FCFA`, icon: Wallet, color: 'text-blue-600', bg: 'bg-blue-100' },
    { name: 'Collecté ce mois', value: `${summary.total_collected_this_month} FCFA`, icon: TrendingUp, color: 'text-green-600', bg: 'bg-green-100' },
    { name: 'Membres Actifs', value: summary.active_members, icon: Users, color: 'text-purple-600', bg: 'bg-purple-100' },
    { name: 'Paiements en retard', value: summary.late_payments, icon: AlertCircle, color: 'text-red-600', bg: 'bg-red-100' },
  ];

  return (
    <DashboardLayout>
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-gray-900">Tableau de bord</h2>
        <p className="mt-1 text-sm text-gray-500">Aperçu général de votre association</p>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((item) => (
          <div key={item.name} className="bg-white overflow-hidden shadow rounded-lg">
            <div className="p-5">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <div className={`p-3 rounded-md ${item.bg}`}>
                    <item.icon className={`h-6 w-6 ${item.color}`} aria-hidden="true" />
                  </div>
                </div>
                <div className="ml-5 w-0 flex-1">
                  <dl>
                    <dt className="text-sm font-medium text-gray-500 truncate">{item.name}</dt>
                    <dd className="flex items-baseline">
                      <div className="text-2xl font-semibold text-gray-900">{item.value}</div>
                    </dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {summary.members_at_risk && summary.members_at_risk.length > 0 && (
        <div className="mt-8 bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Membres à risque (IA)</h3>
          <ul className="divide-y divide-gray-200">
            {summary.members_at_risk.map((member) => (
              <li key={member.id} className="py-3 flex justify-between items-center">
                <span className="text-sm font-medium text-gray-900">{member.name}</span>
                <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${member.score < 30 ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'}`}>
                  Score: {member.score}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </DashboardLayout>
  );
}
