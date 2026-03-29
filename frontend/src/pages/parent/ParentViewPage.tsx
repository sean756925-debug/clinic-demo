import { useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Baby, Calendar, Download } from "lucide-react";
import { parentApi } from "../../api/parent";
import type { ParentAppointment } from "../../types";

const EXAM_COLORS: Record<string, string> = {
  "心超": "bg-red-100 text-red-800 border-red-200",
  "心超追蹤": "bg-orange-100 text-orange-800 border-orange-200",
  "腹腎骨": "bg-blue-100 text-blue-800 border-blue-200",
  "腹腎": "bg-cyan-100 text-cyan-800 border-cyan-200",
  "腎超": "bg-purple-100 text-purple-800 border-purple-200",
  "斜頸": "bg-green-100 text-green-800 border-green-200",
  "腸子心超": "bg-pink-100 text-pink-800 border-pink-200",
};

export function ParentViewPage() {
  const { token } = useParams<{ token: string }>();

  const { data, isLoading, isError } = useQuery({
    queryKey: ["parent", token],
    queryFn: () => parentApi.getView(token!),
    enabled: !!token,
  });

  if (isLoading) {
    return (
      <div className="min-h-svh flex items-center justify-center">
        <div className="text-center text-gray-400">
          <Baby className="h-10 w-10 mx-auto mb-2 animate-pulse" />
          <p>載入中...</p>
        </div>
      </div>
    );
  }

  if (isError || !data) {
    return (
      <div className="min-h-svh flex items-center justify-center p-4">
        <div className="text-center text-gray-500">
          <p className="text-lg font-medium">連結無效或已失效</p>
          <p className="text-sm mt-1">請聯繫診所護理師取得新連結</p>
        </div>
      </div>
    );
  }

  const icalUrl = parentApi.getIcalUrl(token!);

  // Group appointments by week
  const byWeek: Record<number, ParentAppointment[]> = {};
  for (const a of data.appointments) {
    if (!byWeek[a.week_number]) byWeek[a.week_number] = [];
    byWeek[a.week_number].push(a);
  }

  return (
    <div className="min-h-svh bg-gradient-to-b from-blue-50 to-white">
      <div className="max-w-lg mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-center gap-3 mb-6">
          <div className="bg-blue-100 rounded-full p-2.5">
            <Baby className="h-6 w-6 text-blue-600" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900">{data.baby_name} 的看診時間</h1>
            <p className="text-sm text-gray-500">{data.parent_name} 您好</p>
          </div>
        </div>

        {/* Full moon notice */}
        <div className="bg-yellow-50 border border-yellow-300 rounded-xl px-4 py-3 mb-6 text-sm text-yellow-800">
          <div className="font-semibold mb-0.5">📅 出生日期：{data.birth_date}</div>
          <div>{data.full_moon_label}</div>
        </div>

        {/* Appointments */}
        {data.appointments.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <Calendar className="h-10 w-10 mx-auto mb-2 opacity-30" />
            <p>尚未有預約記錄</p>
          </div>
        ) : (
          <div className="flex flex-col gap-4">
            {Object.entries(byWeek)
              .sort(([a], [b]) => Number(a) - Number(b))
              .map(([week, appts]) => (
                <div key={week} className="bg-white border border-gray-200 rounded-xl overflow-hidden">
                  <div className="bg-gray-50 border-b border-gray-100 px-4 py-2">
                    <span className="text-xs font-semibold text-gray-600">第 {week} 週</span>
                  </div>
                  <div className="divide-y divide-gray-100">
                    {appts
                      .sort((a, b) => a.appointment_date.localeCompare(b.appointment_date))
                      .map((appt) => (
                        <AppointmentRow key={appt.id} appt={appt} />
                      ))}
                  </div>
                </div>
              ))}
          </div>
        )}

        {/* Add to calendar */}
        {data.appointments.length > 0 && (
          <a
            href={icalUrl}
            download
            className="mt-6 flex items-center justify-center gap-2 w-full py-3 bg-blue-600 text-white rounded-xl text-sm font-medium hover:bg-blue-700 transition-colors"
          >
            <Download className="h-4 w-4" />
            下載到行事曆 (.ics)
          </a>
        )}

        <p className="text-center text-xs text-gray-400 mt-6">
          如有疑問請聯繫診所護理師
        </p>
      </div>
    </div>
  );
}

function AppointmentRow({ appt }: { appt: ParentAppointment }) {
  const colorClass = EXAM_COLORS[appt.exam_type] ?? "bg-gray-100 text-gray-700 border-gray-200";
  const timeLabel = appt.time_slot === "walk-in" ? "現場掛號" : appt.time_slot;

  return (
    <div className="px-4 py-3 flex items-center gap-3">
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${colorClass}`}>
            {appt.exam_type}
          </span>
          <span className="text-sm font-medium text-gray-900">{appt.doctor} 醫師</span>
        </div>
        <div className="text-xs text-gray-500 mt-0.5">
          {appt.appointment_date} {appt.day_of_week_zh}
          {" · "}
          {timeLabel}
        </div>
        {appt.notes && <div className="text-xs text-gray-400 mt-0.5">{appt.notes}</div>}
      </div>
    </div>
  );
}
