import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";

const DAY_ZH: Record<string, string> = {
  Tuesday: "星期二",
  Wednesday: "星期三",
  Thursday: "星期四",
  Friday: "星期五",
  Saturday: "星期六",
};

const SLOT_TYPE_LABEL: Record<string, string> = {
  fixed: "固定號次",
  walk_in: "直接掛號",
};

export function SchedulePage() {
  const { data, isLoading } = useQuery({
    queryKey: ["schedule-reference"],
    queryFn: () => apiClient.get("/api/schedule/reference").then((r) => r.data),
  });

  if (isLoading) return <div className="text-center py-12 text-gray-400">載入中...</div>;
  if (!data) return null;

  const schedule = data.schedule as Record<string, any[]>;

  return (
    <div>
      <h1 className="text-xl font-bold text-gray-900 mb-2">門診時段總覽</h1>
      <p className="text-sm text-gray-500 mb-6">民權院區 2025 年兒超固定時段</p>

      <div className="flex flex-col gap-4">
        {Object.entries(schedule).map(([day, sessions]) => (
          <div key={day} className="bg-white border border-gray-200 rounded-xl overflow-hidden">
            <div className="bg-blue-50 border-b border-blue-100 px-4 py-3">
              <h2 className="font-semibold text-blue-900">{DAY_ZH[day] ?? day}</h2>
            </div>
            <div className="divide-y divide-gray-100">
              {sessions.map((sess: any) => (
                <div key={sess.session_id} className="px-4 py-3 flex flex-col sm:flex-row sm:items-center gap-2">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span
                        className={`text-xs px-2 py-0.5 rounded-full border font-medium ${
                          data.exam_type_colors?.[sess.exam_type] ?? "bg-gray-100 text-gray-700"
                        }`}
                      >
                        {sess.exam_type}
                      </span>
                      <span className="font-semibold text-sm text-gray-900">{sess.doctor}</span>
                      <span className="text-xs text-gray-500">{sess.location}</span>
                    </div>
                    <div className="text-xs text-gray-500 mt-0.5">
                      {sess.time_range[0]}–{sess.time_range[1]} ·{" "}
                      {SLOT_TYPE_LABEL[sess.slot_type] ?? sess.slot_type}
                      {sess.max_walk_in && ` · 上限 ${sess.max_walk_in} 人`}
                      {sess.week_restriction === "1st_3rd" && " · 每月第1、3週"}
                      {sess.week_restriction === "even_week" && " · 雙週"}
                    </div>
                    {sess.notes && <div className="text-xs text-gray-400 mt-0.5">{sess.notes}</div>}
                  </div>
                  {sess.slot_type === "fixed" && (
                    <div className="flex flex-wrap gap-1">
                      {(sess.slots as string[]).slice(0, 6).map((t) => (
                        <span key={t} className="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded">
                          {t}
                        </span>
                      ))}
                      {sess.slots.length > 6 && (
                        <span className="text-xs text-gray-400">+{sess.slots.length - 6} 個</span>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
