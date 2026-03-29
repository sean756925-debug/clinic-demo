import { useState } from "react";
import { Modal } from "../ui/Modal";
import { Button } from "../ui/Button";
import type { DayCalendar, SessionAvailability } from "../../types";

interface SlotPickerProps {
  day: DayCalendar | null;
  babyId?: number;
  onConfirm: (sessionId: string, timeSlot: string, date: string) => Promise<void>;
  onClose: () => void;
}

const DAY_ZH: Record<string, string> = {
  Monday: "週一", Tuesday: "週二", Wednesday: "週三",
  Thursday: "週四", Friday: "週五", Saturday: "週六", Sunday: "週日",
};

export function SlotPicker({ day, onConfirm, onClose }: SlotPickerProps) {
  const [selected, setSelected] = useState<{ sessionId: string; time: string } | null>(null);
  const [loading, setLoading] = useState(false);

  if (!day) return null;

  const activeSessions = day.sessions.filter((s) => s.is_available);

  const handleConfirm = async () => {
    if (!selected) return;
    setLoading(true);
    try {
      await onConfirm(selected.sessionId, selected.time, day.date);
      setSelected(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={!!day}
      onClose={onClose}
      title={`${day.date} (${DAY_ZH[day.day_of_week] ?? day.day_of_week}) 選擇時段`}
      size="lg"
    >
      {activeSessions.length === 0 ? (
        <p className="text-center text-gray-500 py-8">此日無可用門診</p>
      ) : (
        <div className="flex flex-col gap-5">
          {activeSessions.map((sess) => (
            <SessionBlock
              key={sess.session_id}
              session={sess}
              selected={selected?.sessionId === sess.session_id ? selected.time : null}
              onSelect={(time) => setSelected({ sessionId: sess.session_id, time })}
            />
          ))}

          <div className="flex gap-2 pt-2">
            <Button variant="secondary" onClick={onClose} className="flex-1">
              取消
            </Button>
            <Button
              onClick={handleConfirm}
              disabled={!selected}
              loading={loading}
              className="flex-1"
            >
              確認預約
            </Button>
          </div>
        </div>
      )}
    </Modal>
  );
}

function SessionBlock({
  session,
  selected,
  onSelect,
}: {
  session: SessionAvailability;
  selected: string | null;
  onSelect: (time: string) => void;
}) {
  return (
    <div className="border border-gray-200 rounded-xl p-4">
      <div className="flex items-start justify-between mb-3">
        <div>
          <div className="flex items-center gap-2">
            <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${session.exam_type_color}`}>
              {session.exam_type}
            </span>
            <span className="font-semibold text-gray-900">{session.doctor}</span>
          </div>
          <p className="text-xs text-gray-500 mt-0.5">
            {session.location} · {session.time_range[0]}–{session.time_range[1]}
          </p>
          {session.notes && <p className="text-xs text-gray-400 mt-0.5">{session.notes}</p>}
        </div>
      </div>

      {session.slot_type === "fixed" ? (
        <div className="grid grid-cols-5 sm:grid-cols-8 gap-1.5">
          {session.slots.map((slot) => (
            <button
              key={slot.time}
              disabled={slot.is_booked}
              onClick={() => !slot.is_booked && onSelect(slot.time)}
              title={slot.is_booked ? `已被 ${slot.booked_by_baby_name ?? "其他寶寶"} 預約` : ""}
              className={`py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                slot.is_booked
                  ? "bg-gray-100 text-gray-400 border-gray-200 cursor-not-allowed line-through"
                  : selected === slot.time
                  ? "bg-blue-600 text-white border-blue-600"
                  : "bg-white text-gray-700 border-gray-300 hover:border-blue-400 hover:bg-blue-50"
              }`}
            >
              {slot.time}
            </button>
          ))}
        </div>
      ) : (
        <button
          onClick={() => onSelect("walk-in")}
          className={`w-full py-3 rounded-lg border text-sm font-medium transition-colors ${
            selected === "walk-in"
              ? "bg-blue-600 text-white border-blue-600"
              : "bg-white text-gray-700 border-gray-300 hover:border-blue-400 hover:bg-blue-50"
          }`}
        >
          現場掛號（Walk-in）
          {session.max_walk_in && (
            <span className="ml-2 text-xs opacity-75">
              已掛 {session.booked_walk_in_count}/{session.max_walk_in}
            </span>
          )}
        </button>
      )}
    </div>
  );
}
