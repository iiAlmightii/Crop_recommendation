import React, { useState } from "react";
import { predictLive } from "../api";

const DISTRICTS = [
  "Bengaluru Urban","Bengaluru Rural","Mysuru","Tumakuru","Hassan","Mandya","Kolar","Chikkaballapura","Belagavi","Hubballi","Mangaluru","Kalaburagi"
];

export default function PredictForm({ setResult, setLoading }) {
  const [district, setDistrict] = useState(DISTRICTS[0]);
  const [season, setSeason] = useState("Kharif");
  const [error, setError] = useState(null);

  async function onSubmit(e) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const data = await predictLive({ district, season });
      setResult(data);
    } catch (err) {
      console.error(err);
      setError(err?.response?.data?.detail || err.message || "Failed to fetch");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium">District</label>
        <select value={district} onChange={(e)=>setDistrict(e.target.value)} className="mt-1 block w-full p-2 border rounded">
          {DISTRICTS.map(d => <option key={d} value={d}>{d}</option>)}
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium">Season</label>
        <select value={season} onChange={e=>setSeason(e.target.value)} className="mt-1 block w-full p-2 border rounded">
          <option>Kharif</option>
          <option>Rabi</option>
          <option>Summer</option>
        </select>
      </div>

      <div>
        <button type="submit" className="w-full bg-indigo-600 text-white p-2 rounded">
          Predict Live
        </button>
      </div>

      {error && <div className="text-sm text-red-600">{error}</div>}
      <div className="text-xs text-gray-500">Uses live weather + your FastAPI endpoint</div>
    </form>
  );
}
