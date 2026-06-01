"use client";

import { useEffect, useState } from 'react';
import DashboardLayout from '@/components/DashboardLayout';
import api from '@/services/api';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, RefreshCw } from 'lucide-react';

interface ForecastData {
  month: string;
  amount: number;
}

interface ForecastResponse {
  historical: ForecastData[];
  forecast: ForecastData[];
  trend: string;
}

export default function Analytics() {
  const [data, setData] = useState<ForecastResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [recalcLoading, setRecalcLoading] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await api.get('/api/ai/forecast');
      setData(response.data);
    } catch (error) {
      console.error('Failed to fetch forecast data', error);
    } finally {
      setLoading(false);
    }
  };

  const handleRecalculate = async () => {
    setRecalcLoading(true);
    try {
      await api.post('/api/ai/recalculate-scores');
      alert("Recalculation démarrée en arrière-plan.");
    } catch (error) {
      console.error('Failed to start recalculation', error);
    } finally {
      setRecalcLoading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex justify-center items-center h-full">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </DashboardLayout>
    );
  }

  // Combine historical and forecast for the chart
  const chartData: any[] = [];
  if (data) {
    data.historical.forEach(item => {
      chartData.push({ month: item.month, Historique: item.amount });
    });
    data.forecast.forEach(item => {
      chartData.push({ month: item.month, Prevision: item.amount });
    });
  }

  return (
    <DashboardLayout>
      <div className="mb-8 flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Analytics & Intelligence Artificielle</h2>
          <p className="mt-1 text-sm text-gray-500">Prévisions de trésorerie et scores de fiabilité</p>
        </div>
        <button
          onClick={handleRecalculate}
          disabled={recalcLoading}
          className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-purple-600 hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500 disabled:opacity-50"
        >
          <RefreshCw className={`mr-2 h-4 w-4 ${recalcLoading ? 'animate-spin' : ''}`} />
          Recalculer les Scores
        </button>
      </div>

      <div className="bg-white shadow rounded-lg p-6 mb-8">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">Prévision de Trésorerie (3 prochains mois)</h3>
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${data?.trend === 'up' ? 'bg-green-100 text-green-800' : data?.trend === 'down' ? 'bg-red-100 text-red-800' : 'bg-gray-100 text-gray-800'}`}>
            Tendance: {data?.trend === 'up' ? 'Hausse' : data?.trend === 'down' ? 'Baisse' : 'Stable'}
          </span>
        </div>
        
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              data={chartData}
              margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip formatter={(value) => `${value} FCFA`} />
              <Legend />
              <Line type="monotone" dataKey="Historique" stroke="#3b82f6" activeDot={{ r: 8 }} />
              <Line type="monotone" dataKey="Prevision" stroke="#8b5cf6" strokeDasharray="5 5" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </DashboardLayout>
  );
}
