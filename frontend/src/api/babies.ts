import { apiClient } from "./client";
import type { BabyCreate, BabyDetail, BabySummary, BabyCalendar } from "../types";

export const babiesApi = {
  list: () => apiClient.get<BabySummary[]>("/api/babies").then((r) => r.data),

  create: (data: BabyCreate) => apiClient.post<BabyDetail>("/api/babies", data).then((r) => r.data),

  get: (id: number) => apiClient.get<BabyDetail>(`/api/babies/${id}`).then((r) => r.data),

  update: (id: number, data: Partial<BabyCreate>) =>
    apiClient.put<BabyDetail>(`/api/babies/${id}`, data).then((r) => r.data),

  delete: (id: number) => apiClient.delete(`/api/babies/${id}`),

  getCalendar: (id: number) => apiClient.get<BabyCalendar>(`/api/babies/${id}/calendar`).then((r) => r.data),

  sendReminder: (id: number) =>
    apiClient.post<{ sent: boolean; to: string }>(`/api/babies/${id}/send-reminder`).then((r) => r.data),
};
