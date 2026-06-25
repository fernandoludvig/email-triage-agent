// Cliente HTTP simples para o backend FastAPI (sem bibliotecas extras).
export const API_BASE = "http://localhost:8000";

async function getJSON(path) {
  const res = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`GET ${path} -> ${res.status}`);
  return res.json();
}

export const getStats = () => getJSON("/stats");
export const getAgentStatus = () => getJSON("/agent/status");
export const getReviewQueue = () => getJSON("/review");

export const getEmails = (categoria) =>
  getJSON(categoria && categoria !== "todos" ? `/emails?categoria=${categoria}` : "/emails");

export async function resolveReview(id) {
  const res = await fetch(`${API_BASE}/review/${id}`, { method: "PATCH" });
  if (!res.ok) throw new Error(`PATCH /review/${id} -> ${res.status}`);
  return res.json();
}
