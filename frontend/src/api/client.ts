import axios from "axios";
import type { OllamaStatus, Recommendation, UserNeeds } from "../types";

const api = axios.create({
  baseURL: "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

export const getOllamaStatus = () => api.get<OllamaStatus>("/api/ollama");

export const rankModels = (needs: UserNeeds, top = 3) =>
  api.post<Recommendation[]>(`/api/rank?top=${top}`, needs);