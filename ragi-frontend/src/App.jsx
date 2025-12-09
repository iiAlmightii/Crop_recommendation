import React, { useState } from "react";
import PredictForm from "./components/PredictForm";
import Dashboard from "./components/Dashboard";
import DistrictMap from "./components/DistrictMap";

export default function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <header className="max-w-6xl mx-auto mb-6">
        <h1 className="text-3xl font-semibold">Ragi Decision Dashboard — Karnataka</h1>
        <p className="text-sm text-gray-600">Predict yields and explore environmental & economic indicators</p>
      </header>

      <main className="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
        <section className="lg:col-span-1 bg-white p-4 rounded shadow">
          <PredictForm setResult={setResult} setLoading={setLoading} />
        </section>

        <section className="lg:col-span-2 space-y-6">
          <Dashboard result={result} loading={loading} />
          <div className="bg-white p-4 rounded shadow">
            <DistrictMap highlight={(result && result.inputs?.district) || null} />
          </div>
        </section>
      </main>
    </div>
  );
}
