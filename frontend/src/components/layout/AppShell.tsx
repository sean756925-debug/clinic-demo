import { type ReactNode } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { Baby, CalendarDays, LogOut, Home } from "lucide-react";
import { useAuthStore } from "../../store/authStore";

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const logout = useAuthStore((s) => s.logout);
  const user = useAuthStore((s) => s.user);
  const navigate = useNavigate();
  const location = useLocation();

  const navItems = [
    { to: "/np/dashboard", label: "患者清單", icon: Home },
    { to: "/np/schedule", label: "門診時段", icon: CalendarDays },
  ];

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-svh flex flex-col bg-gray-50">
      {/* Top navbar */}
      <header className="sticky top-0 z-40 bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Baby className="h-6 w-6 text-blue-600" />
          <span className="font-semibold text-gray-900 text-sm">兒超預約系統</span>
        </div>
        <div className="flex items-center gap-3">
          {user && <span className="text-xs text-gray-500 hidden sm:block">{user.display_name}</span>}
          <button onClick={handleLogout} className="p-1.5 rounded-lg hover:bg-gray-100" title="登出">
            <LogOut className="h-4 w-4 text-gray-500" />
          </button>
        </div>
      </header>

      <div className="flex flex-1">
        {/* Sidebar (desktop) */}
        <nav className="hidden sm:flex flex-col w-48 bg-white border-r border-gray-200 py-4 px-3 gap-1">
          {navItems.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                location.pathname.startsWith(to)
                  ? "bg-blue-50 text-blue-700"
                  : "text-gray-700 hover:bg-gray-100"
              }`}
            >
              <Icon className="h-4 w-4" />
              {label}
            </Link>
          ))}
        </nav>

        {/* Main content */}
        <main className="flex-1 p-4 sm:p-6 max-w-5xl mx-auto w-full">{children}</main>
      </div>

      {/* Bottom nav (mobile) */}
      <nav className="sm:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 flex">
        {navItems.map(({ to, label, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className={`flex-1 flex flex-col items-center py-2 text-xs gap-0.5 ${
              location.pathname.startsWith(to) ? "text-blue-600" : "text-gray-500"
            }`}
          >
            <Icon className="h-5 w-5" />
            {label}
          </Link>
        ))}
      </nav>
    </div>
  );
}
