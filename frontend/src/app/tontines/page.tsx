"use client";
import { useState, useEffect } from "react";
import api from "@/services/api";
import DashboardLayout from "@/components/DashboardLayout";

export default function TontinesPage() {
  const [tontines, setTontines] = useState([]);

  useEffect(() => {
    async function fetchTontines() {
      try {
        const res = await api.get("/tontines");
        setTontines(res.data);
      } catch (err) {
        console.error("Erreur chargement tontines", err);
      }
    }
    fetchTontines();
  }, []);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-900">Gestion des Tontines</h1>
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-lg font-semibold">Vos Groupes</h2>
            <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
              Nouveau Groupe
            </button>
          </div>
          {tontines.length === 0 ? (
            <p className="text-gray-500">Aucune tontine configurée.</p>
          ) : (
            <ul className="space-y-4">
              {tontines.map((t: any) => (
                <li key={t.id} className="border p-4 rounded flex justify-between items-center">
                  <div>
                    <h3 className="font-semibold">{t.name}</h3>
                    <p className="text-sm text-gray-600">Montant : {t.amount} FCFA - Fréquence : {t.frequency}</p>
                  </div>
                  <button className="px-4 py-2 text-blue-600 border border-blue-600 rounded hover:bg-blue-50">
                    Voir détails
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
