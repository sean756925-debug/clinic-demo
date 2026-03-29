import { apiClient } from "./client";
import type { ParentView } from "../types";

export const parentApi = {
  getView: (token: string) => apiClient.get<ParentView>(`/api/parent/${token}`).then((r) => r.data),
  getIcalUrl: (token: string) => `${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"}/api/parent/${token}/ical`,
};
