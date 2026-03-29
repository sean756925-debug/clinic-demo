import { apiClient } from "./client";
import type { TokenResponse, UserResponse } from "../types";

export const authApi = {
  login: (username: string, password: string) =>
    apiClient.post<TokenResponse>("/api/auth/login", { username, password }).then((r) => r.data),

  me: () => apiClient.get<UserResponse>("/api/auth/me").then((r) => r.data),
};
