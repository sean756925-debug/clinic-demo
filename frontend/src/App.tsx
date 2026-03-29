import { useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "react-hot-toast";
import { authApi } from "./api/auth";
import { useAuthStore } from "./store/authStore";
import { AppShell } from "./components/layout/AppShell";
import { LoginPage } from "./pages/np/LoginPage";
import { DashboardPage } from "./pages/np/DashboardPage";
import { BabyDetailPage } from "./pages/np/BabyDetailPage";
import { SchedulePage } from "./pages/np/SchedulePage";
import { ParentViewPage } from "./pages/parent/ParentViewPage";

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, staleTime: 30_000 } },
});

function RequireAuth({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated());
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function AppInit({ children }: { children: React.ReactNode }) {
  const { token, setUser } = useAuthStore();
  useEffect(() => {
    if (token) {
      authApi.me().then(setUser).catch(() => {});
    }
  }, []);
  return <>{children}</>;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AppInit>
          <Routes>
            {/* Public */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/view/:token" element={<ParentViewPage />} />

            {/* NP protected */}
            <Route
              path="/np/*"
              element={
                <RequireAuth>
                  <AppShell>
                    <Routes>
                      <Route path="dashboard" element={<DashboardPage />} />
                      <Route path="baby/:id" element={<BabyDetailPage />} />
                      <Route path="schedule" element={<SchedulePage />} />
                      <Route path="*" element={<Navigate to="dashboard" replace />} />
                    </Routes>
                  </AppShell>
                </RequireAuth>
              }
            />

            {/* Default redirect */}
            <Route path="/" element={<Navigate to="/np/dashboard" replace />} />
            <Route path="*" element={<Navigate to="/np/dashboard" replace />} />
          </Routes>
        </AppInit>
      </BrowserRouter>
      <Toaster position="top-center" toastOptions={{ duration: 3000 }} />
    </QueryClientProvider>
  );
}
