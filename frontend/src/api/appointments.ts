import { apiClient } from "./client";
import type { AppointmentCreate, AppointmentResponse } from "../types";

export const appointmentsApi = {
  list: (babyId?: number) =>
    apiClient.get<AppointmentResponse[]>("/api/appointments", { params: { baby_id: babyId } }).then((r) => r.data),

  create: (data: AppointmentCreate) =>
    apiClient.post<AppointmentResponse>("/api/appointments", data).then((r) => r.data),

  delete: (id: number) => apiClient.delete(`/api/appointments/${id}`),
};
