import React from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, BarChart, Bar } from "recharts";

export default function Dashboard({ result, loading }) {
  if (loading) {
    return <div className="bg-white p-4 rounded shadow">Loading…</div>;
  }
  if (!result) {
    return <div className="bg-white p-4 rounded shadow">No prediction yet — choose a district & season.</div>;
  }

  const inputs = result.inputs || {};
  const econ = result.economic || {};
  const risk = result.risk || {};

  // Small synthetic chart data: show predicted yield and a small historical mock.
  const chartData = [
    { name: "2019", yield: 10 },
    { name: "2020", yield: 12 },
    { name: "2021", yield: 11.5 },
    { name: "2022", yield: 13 },
    { name: "Predicted", yield: result?.agronomic?.predicted_yield_kg_per_ha || (result.inputs?.predicted_yield_kg_per_ha ?? 14) }
  ];

  return (
    <div className="bg-white p-4 rounded shadow space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="p-3 border rounded">
          <div className="text-xs text-gray-500">District</div>
          <div className="text-lg font-medium">{inputs.district}</div>
          <div className="text-sm text-gray-600 mt-1">{inputs.variety || "GPU-28 (default)"}</div>
        </div>

        <div className="p-3 border rounded">
          <div className="text-xs text-gray-500">Predicted (from twin)</div>
          <div className="text-lg font-medium">
            {result?.agr?.predicted_yield_kg_per_ha ?? result?.inputs?.predicted_yield_kg_per_ha ?? "—"} kg/ha
          </div>
          <div className="text-sm text-gray-600 mt-1">
            CI ± {result?.agr?.confidence_interval ?? "3.0"} kg/ha
          </div>
        </div>

        <div className="p-3 border rounded">
          <div className="text-xs text-gray-500">Economic</div>
          <div className="text-lg font-medium">Net: {econ?.net_income ?? econ?.net ?? "—"}</div>
          <div className="text-sm text-gray-600 mt-1">MSP used: INR {econ?.msp || "3846"}</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="h-56 p-2">
          <h3 className="text-sm font-medium mb-2">Yield trend</h3>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="yield" stroke="#4f46e5" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="h-56 p-2">
          <h3 className="text-sm font-medium mb-2">Risk breakdown</h3>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={[
              { name: "blast", value: risk?.blast_risk === "low" ? 10 : risk?.blast_risk === "moderate" ? 50 : 90 },
              { name: "water", value: risk?.water_stress === "low" ? 10 : risk?.water_stress === "moderate" ? 50 : 90 }
            ]}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div>
        <h4 className="text-sm font-medium">Recommendations</h4>
        <ul className="list-disc pl-5 text-sm text-gray-700 mt-1">
          { (result?.agr?.recommendations?.actions || result?.recommendations || ["No recommendations"]).map((r, i) => <li key={i}>{r}</li>)}
        </ul>
      </div>
    </div>
  );
}
