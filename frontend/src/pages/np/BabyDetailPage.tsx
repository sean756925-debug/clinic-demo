import { useParams, Link } from "react-router-dom";
import { useQuery, useMutation } from "@tanstack/react-query";
import { ChevronLeft, Mail, ExternalLink, Copy } from "lucide-react";
import toast from "react-hot-toast";
import { babiesApi } from "../../api/babies";
import { EightWeekCalendar } from "../../components/calendar/EightWeekCalendar";
import { Button } from "../../components/ui/Button";

const GENDER_LABEL: Record<string, string> = { male: "男", female: "女", unknown: "未知" };

export function BabyDetailPage() {
  const { id } = useParams<{ id: string }>();
  const babyId = Number(id);

  const { data: baby } = useQuery({
    queryKey: ["baby", babyId],
    queryFn: () => babiesApi.get(babyId),
  });

  const { data: calendar, isLoading: calendarLoading } = useQuery({
    queryKey: ["calendar", babyId],
    queryFn: () => babiesApi.getCalendar(babyId),
    enabled: !!babyId,
  });

  const reminderMutation = useMutation({
    mutationFn: () => babiesApi.sendReminder(babyId),
    onSuccess: (data) => {
      if (data.sent) toast.success(`提醒信已寄至 ${data.to}`);
      else toast("Email 未設定，跳過寄送（開發模式）", { icon: "ℹ️" });
    },
  });

  const parentUrl = baby
    ? `${window.location.origin}/view/${baby.view_token}`
    : "";

  const copyParentLink = () => {
    navigator.clipboard.writeText(parentUrl);
    toast.success("連結已複製");
  };

  if (!baby) return <div className="p-8 text-center text-gray-400">載入中...</div>;

  return (
    <div>
      {/* Back */}
      <Link to="/np/dashboard" className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-900 mb-4">
        <ChevronLeft className="h-4 w-4" />
        返回清單
      </Link>

      {/* Baby info card */}
      <div className="bg-white border border-gray-200 rounded-xl p-5 mb-5">
        <div className="flex items-start justify-between flex-wrap gap-3">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <h1 className="text-xl font-bold text-gray-900">{baby.name}</h1>
              <span className="text-sm bg-gray-100 text-gray-600 px-2 py-0.5 rounded">
                {GENDER_LABEL[baby.gender]}
              </span>
            </div>
            <div className="text-sm text-gray-500 flex gap-4 flex-wrap">
              <span>出生：{baby.birth_date}</span>
              <span className="text-yellow-700 font-semibold bg-yellow-50 px-2 py-0.5 rounded">
                滿月：{baby.full_moon_date}
              </span>
            </div>
            <div className="text-sm text-gray-500 mt-1">
              家長：{baby.parent_name} · {baby.parent_email}
              {baby.parent_phone && ` · ${baby.parent_phone}`}
            </div>
            {baby.notes && <div className="text-sm text-gray-400 mt-1">備註：{baby.notes}</div>}
          </div>
          <div className="flex gap-2 flex-wrap">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => reminderMutation.mutate()}
              loading={reminderMutation.isPending}
            >
              <Mail className="h-3.5 w-3.5" />
              寄提醒信
            </Button>
          </div>
        </div>

        {/* Parent view link */}
        <div className="mt-4 flex items-center gap-2 bg-gray-50 rounded-lg px-3 py-2">
          <span className="text-xs text-gray-500 flex-1 truncate">家長連結：{parentUrl}</span>
          <button onClick={copyParentLink} className="text-gray-400 hover:text-gray-600 flex-shrink-0">
            <Copy className="h-3.5 w-3.5" />
          </button>
          <a href={parentUrl} target="_blank" rel="noopener noreferrer" className="text-gray-400 hover:text-blue-600 flex-shrink-0">
            <ExternalLink className="h-3.5 w-3.5" />
          </a>
        </div>
      </div>

      {/* Calendar */}
      <h2 className="text-base font-semibold text-gray-900 mb-3">預約排程（8 週）</h2>
      {calendarLoading ? (
        <div className="text-center py-12 text-gray-400">載入日曆中...</div>
      ) : calendar ? (
        <EightWeekCalendar calendar={calendar} />
      ) : null}
    </div>
  );
}
