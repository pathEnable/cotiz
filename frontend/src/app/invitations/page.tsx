"use client";

import { useState, useEffect } from 'react';
import DashboardLayout from '@/components/DashboardLayout';
import api from '@/services/api';
import { useAuthStore } from '@/store/authStore';
import { UserPlus, Mail, Shield, Clock, Copy, Check, Loader2 } from 'lucide-react';

type Invitation = {
  message: string;
  invite_token: string;
  expires_at: string;
};

const roleOptions = [
  { value: 'admin', label: 'Administrateur' },
  { value: 'tresorier', label: 'Trésorier' },
  { value: 'membre', label: 'Membre' },
];

export default function InvitationsPage() {
  const [email, setEmail] = useState('');
  const [role, setRole] = useState('membre');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState<Invitation | null>(null);
  const [copied, setCopied] = useState(false);

  const handleInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess(null);

    try {
      const response = await api.post('/api/auth/invite', { email, role });
      setSuccess(response.data);
      setEmail('');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Erreur lors de l\'envoi de l\'invitation');
    } finally {
      setLoading(false);
    }
  };

  const copyLink = () => {
    if (!success) return;
    const link = `${window.location.origin}/accept-invite?token=${success.invite_token}`;
    navigator.clipboard.writeText(link);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <DashboardLayout>
      <div className="max-w-2xl mx-auto">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900">Inviter un utilisateur</h1>
          <p className="text-gray-500 mt-1">Envoyez une invitation par email avec un lien sécurisé valable 48h.</p>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <form onSubmit={handleInvite} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Mail className="h-5 w-5 text-gray-400" />
                </div>
                <input
                  type="email"
                  required
                  className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500"
                  placeholder="nouveau.membre@email.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Rôle</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Shield className="h-5 w-5 text-gray-400" />
                </div>
                <select
                  className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                >
                  {roleOptions.map(opt => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
              </div>
            </div>

            {error && (
              <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm text-center">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full flex justify-center items-center py-2.5 px-4 border border-transparent rounded-lg shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50 transition-colors"
            >
              {loading ? <Loader2 className="animate-spin h-5 w-5" /> : (
                <>
                  <UserPlus className="h-5 w-5 mr-2" />
                  Envoyer l'invitation
                </>
              )}
            </button>
          </form>

          {success && (
            <div className="mt-6 p-4 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-green-700 font-medium mb-2">{success.message}</p>
              <div className="flex items-center text-sm text-gray-600 mb-3">
                <Clock className="h-4 w-4 mr-1" />
                Expire le {new Date(success.expires_at).toLocaleString('fr-FR')}
              </div>
              <div className="flex items-center gap-2">
                <input
                  readOnly
                  className="flex-1 bg-white border border-gray-300 rounded px-3 py-1.5 text-xs font-mono"
                  value={`${typeof window !== 'undefined' ? window.location.origin : ''}/accept-invite?token=${success.invite_token}`}
                />
                <button
                  onClick={copyLink}
                  className="flex items-center px-3 py-1.5 bg-white border border-gray-300 rounded text-sm hover:bg-gray-50 transition-colors"
                >
                  {copied ? <Check className="h-4 w-4 text-green-600" /> : <Copy className="h-4 w-4" />}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
