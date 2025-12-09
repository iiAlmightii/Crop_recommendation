import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 20000,
  headers: { "Content-Type": "application/json" },
});

// POST to /predict-live
export async function predictLive({ district = "Bengaluru Urban", season = "Kharif" } = {}) {
  const resp = await api.post("/predict-live", { district, season });
  return resp.data;
}

export default api;
