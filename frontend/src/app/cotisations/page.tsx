"use client";

import DashboardLayout from '@/components/DashboardLayout';
import { PlusCircle } from 'lucide-react';

export default function CotisationsPage() {
  return (
    <DashboardLayout>
      <div className="sm:flex sm:items-center">
        <div className="sm:flex-auto">
          <h2 className="text-2xl font-bold text-gray-900">Cotisations</h2>
          <p className="mt-2 text-sm text-gray-700">Gérez les cotisations et suivez les paiements.</p>
        </div>
        <div className="mt-4 sm:ml-16 sm:mt-0 sm:flex-none">
          <button type="button" className="inline-flex items-center gap-x-2 rounded-md bg-blue-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-blue-500">
            <PlusCircle className="-ml-0.5 h-5 w-5" aria-hidden="true" />
            Nouvelle cotisation
          </button>
        </div>
      </div>
      <div className="mt-8">
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold mb-4">Cotisation Mensuelle - Juin 2026</h3>
          <div className="flex justify-between items-center border-b pb-4 mb-4">
            <div>
              <p className="font-medium">Montant à payer</p>
              <p className="text-gray-500 text-sm">5000 FCFA</p>
            </div>
            <button 
              onClick={async () => {
                try {
                  const res = await import("@/services/api").then(m => m.default.post("/payments/initiate", {
                    member_id: 1, // Mock member ID
                    cotisation_id: 1, // Mock cotisation ID
                    amount: 5000,
                    phone: "+22900000000"
                  }));
                  alert(`Paiement initié! Lien: ${res.data.payment_url}`);
                } catch(e) {
                  alert("Erreur initiation paiement");
                }
              }}
              className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
            >
              Payer via Mobile Money
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
