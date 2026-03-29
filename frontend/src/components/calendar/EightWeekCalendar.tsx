import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { appointmentsApi } from "../../api/appointments";
import { SlotPicker } from "./SlotPicker";
import type { BabyCalendar, DayCalendar, AppointmentResponse } from "../../types";

interface Props {
  calendar: BabyCalendar;
}

const DAY_ZH: Record<string, string> = {
  Monday: "一", Tuesday: "二", Wednesday: "三",
  Thursday: "四", Friday: "五", Saturday: "六", Sunday: "日",
};

const EXAM_COLORS: Record<string, string> = {
  "心超": "bg-red-100 text-red-700",
  "心超追蹤": "bg-orange-100 text-orange-700",
  "腹腎骨": "bg-blue-100 text-blue-700",
  "腹腎": "bg-cyan-100 text-cyan-700",
  "腎超": "bg-purple-100 text-purple-700",
  "斜頸": "bg-green-100 text-green-700",
  "腸子心超": "bg-pink-100 text-pink-700",
};

export function EightWeekCalendar({ calendar }: Props) {
  const [selectedDay, setSelectedDay] = useState<DayCalendar | null>(null);
  const queryClient = useQueryClient();

  const createMutation = useMutation({
    mutationFn: appointmentsApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["calendar", calendar.baby_id] });
      queryClient.invalidateQueries({ queryKey: ["babies"] });
      toast.success("預約成功！");
      setSelectedDay(null);
    },
    onError: (err: any) => {
      toast.error(err.response?.data?.detail ?? "預約失敗，請重試");
    },
  });

  const deleteMutation = useMutation({
    mutationFn: appointmentsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["calendar", calendar.baby_id] });
      queryClient.invalidateQueries({ queryKey: ["babies"] });
      toast.success("已取消預約");
    },
  });

  const handleSlotConfirm = async (sessionId: string, timeSlot: string, date: string) => {
    await createMutation.mutateAsync({
      baby_id: calendar.baby_id,
      appointment_date: date,
      session_id: sessionId,
      time_slot: timeSlot,
      notes: "",
    });
  };

  return (
    <div>
      {/* Full moon notice */}
      <div className="mb-4 bg-yellow-50 border border-yellow-300 rounded-xl px-4 py-3 text-sm text-yellow-800 font-medium">
        📅 {calendar.full_moon_label}
      </div>

      {/* Weeks */}
      <div className="flex flex-col gap-4">
        {calendar.weeks.map((week) => (
          <div key={week.week_number} className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            <div className="bg-gray-50 border-b border-gray-200 px-4 py-2">
              <span className="text-xs font-semibold text-gray-600">{week.week_label}</span>
            </div>
            <div className="grid grid-cols-7 divide-x divide-gray-100">
              {week.days.map((day) => (
                <DayCell
                  key={day.date}
                  day={day}
                  onClick={day.has_clinic && day.sessions.some((s) => s.is_available) ? () => setSelectedDay(day) : undefined}
                  onDeleteAppointment={(id) => deleteMutation.mutate(id)}
                />
              ))}
            </div>
          </div>
        ))}
      </div>

      <SlotPicker
        day={selectedDay}
        babyId={calendar.baby_id}
        onConfirm={handleSlotConfirm}
        onClose={() => setSelectedDay(null)}
      />
    </div>
  );
}

function DayCell({
  day,
  onClick,
  onDeleteAppointment,
}: {
  day: DayCalendar;
  onClick?: () => void;
  onDeleteAppointment: (id: number) => void;
}) {
  const isToday = day.date === new Date().toISOString().split("T")[0];
  const hasAppointments = day.existing_appointments.length > 0;
  const hasAvailable = day.has_clinic && day.sessions.some((s) => s.is_available);

  const dateObj = new Date(day.date + "T00:00:00");
  const dateLabel = `${dateObj.getMonth() + 1}/${dateObj.getDate()}`;

  return (
    <div
      className={`min-h-[72px] p-1.5 flex flex-col gap-1 transition-colors ${
        onClick ? "cursor-pointer hover:bg-blue-50" : ""
      } ${isToday ? "bg-yellow-50" : ""}`}
      onClick={onClick}
    >
      {/* Date header */}
      <div className="flex flex-col items-center">
        <span className={`text-[10px] ${day.day_of_week === "Saturday" || day.day_of_week === "Sunday" ? "text-red-400" : "text-gray-400"}`}>
          {DAY_ZH[day.day_of_week]}
        </span>
        <span className={`text-xs font-semibold leading-none ${isToday ? "text-yellow-700" : "text-gray-700"}`}>
          {dateLabel}
        </span>
      </div>

      {/* Existing appointments */}
      {day.existing_appointments.map((appt) => (
        <AppointmentBadge key={appt.id} appt={appt} onDelete={() => onDeleteAppointment(appt.id)} />
      ))}

      {/* Available indicator */}
      {!hasAppointments && hasAvailable && (
        <div className="flex-1 flex items-center justify-center">
          <span className="text-[9px] text-blue-400">+預約</span>
        </div>
      )}
    </div>
  );
}

function AppointmentBadge({
  appt,
  onDelete,
}: {
  appt: AppointmentResponse;
  onDelete: () => void;
}) {
  const colorClass = EXAM_COLORS[appt.exam_type] ?? "bg-gray-100 text-gray-700";

  return (
    <div
      className={`rounded px-1 py-0.5 text-[9px] font-medium leading-tight ${colorClass} group relative`}
      onClick={(e) => e.stopPropagation()}
    >
      <div className="truncate">{appt.exam_type}</div>
      <div className="truncate text-[8px] opacity-75">{appt.doctor}</div>
      <div className="truncate text-[8px] opacity-75">
        {appt.time_slot === "walk-in" ? "現場" : appt.time_slot}
      </div>
      <button
        onClick={onDelete}
        className="hidden group-hover:flex absolute -top-1 -right-1 bg-red-500 text-white rounded-full w-3.5 h-3.5 items-center justify-center text-[8px] leading-none"
        title="取消預約"
      >
        ×
      </button>
    </div>
  );
}
