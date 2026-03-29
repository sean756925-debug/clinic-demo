// --- Auth ---
export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface UserResponse {
  id: number;
  username: string;
  display_name: string;
}

// --- Baby ---
export type Gender = "male" | "female" | "unknown";

export interface BabySummary {
  id: number;
  name: string;
  birth_date: string;
  full_moon_date: string;
  gender: Gender;
  parent_name: string;
  parent_email: string;
  appointment_count: number;
  created_at: string;
}

export interface BabyDetail extends BabySummary {
  parent_phone: string;
  view_token: string;
  notes: string;
}

export interface BabyCreate {
  name: string;
  birth_date: string;
  gender: Gender;
  parent_name: string;
  parent_email: string;
  parent_phone: string;
  notes: string;
}

// --- Appointment ---
export interface AppointmentResponse {
  id: number;
  baby_id: number;
  baby_name: string;
  appointment_date: string;
  day_of_week: string;
  week_number: number;
  session_id: string;
  doctor: string;
  exam_type: string;
  time_slot: string;
  slot_type: "fixed" | "walk_in";
  notes: string;
  reminder_sent: boolean;
  created_at: string;
}

export interface AppointmentCreate {
  baby_id: number;
  appointment_date: string;
  session_id: string;
  time_slot: string;
  notes: string;
}

// --- Calendar ---
export interface SlotInfo {
  time: string;
  is_booked: boolean;
  booked_by_baby_id: number | null;
  booked_by_baby_name: string | null;
}

export interface SessionAvailability {
  session_id: string;
  doctor: string;
  exam_type: string;
  exam_type_label: string;
  exam_type_color: string;
  location: string;
  time_range: [string, string];
  slot_type: "fixed" | "walk_in";
  slots: SlotInfo[];
  max_walk_in: number | null;
  booked_walk_in_count: number;
  notes: string;
  is_available: boolean;
}

export interface DayCalendar {
  date: string;
  day_of_week: string;
  day_of_week_zh: string;
  has_clinic: boolean;
  sessions: SessionAvailability[];
  existing_appointments: AppointmentResponse[];
}

export interface WeekCalendar {
  week_number: number;
  week_label: string;
  days: DayCalendar[];
}

export interface BabyCalendar {
  baby_id: number;
  baby_name: string;
  birth_date: string;
  full_moon_date: string;
  full_moon_label: string;
  weeks: WeekCalendar[];
}

// --- Parent View ---
export interface ParentAppointment {
  id: number;
  appointment_date: string;
  day_of_week: string;
  day_of_week_zh: string;
  week_number: number;
  doctor: string;
  exam_type: string;
  time_slot: string;
  slot_type: string;
  notes: string;
}

export interface ParentView {
  baby_name: string;
  birth_date: string;
  full_moon_date: string;
  full_moon_label: string;
  parent_name: string;
  appointments: ParentAppointment[];
}
