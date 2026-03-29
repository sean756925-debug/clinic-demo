import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus, Baby, Trash2, Mail, ChevronRight, Search } from "lucide-react";
import toast from "react-hot-toast";
import { babiesApi } from "../../api/babies";
import { Button } from "../../components/ui/Button";
import type { BabySummary } from "../../types";
import { RegisterBabyModal } from "./RegisterBabyModal";

const GENDER_LABEL: Record<string, string> = { male: "男", female: "女", unknown: "未知" };

export function DashboardPage() {
  const [showRegister, setShowRegister] = useState(false);
  const [search, setSearch] = useState("");
  const queryClient = useQueryClient();

  const { data: babies = [], isLoading } = useQuery({
    queryKey: ["babies"],
    queryFn: babiesApi.list,
  });

  const deleteMutation = useMutation({
    mutationFn: babiesApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["babies"] });
      toast.success("已刪除");
    },
  });

  const reminderMutation = useMutation({
    mutationFn: babiesApi.sendReminder,
    onSuccess: (data) => {
      if (data.sent) toast.success(`提醒信已寄至 ${data.to}`);
      else toast("Email 未設定，跳過寄送", { icon: "ℹ️" });
    },
  });

  const filtered = babies.filter(
    (b) =>
      b.name.includes(search) ||
      b.parent_name.includes(search) ||
      b.parent_email.includes(search)
  );

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold text-gray-900">患者清單</h1>
        <Button onClick={() => setShowRegister(true)}>
          <Plus className="h-4 w-4" />
          新增寶寶
        </Button>
      </div>

      {/* Search */}
      <div className="relative mb-4">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
        <input
          className="w-full pl-9 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:border-blue-500"
          placeholder="搜尋寶寶姓名、家長..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {isLoading ? (
        <div className="text-center py-12 text-gray-400">載入中...</div>
      ) : filtered.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <Baby className="h-12 w-12 mx-auto mb-3 opacity-30" />
          <p>尚無患者資料</p>
          <Button onClick={() => setShowRegister(true)} variant="secondary" className="mt-4">
            新增第一位寶寶
          </Button>
        </div>
      ) : (
        <div className="flex flex-col gap-3">
          {filtered.map((baby) => (
            <BabyCard
              key={baby.id}
              baby={baby}
              onDelete={() => {
                if (confirm(`確認刪除「${baby.name}」的所有資料？`)) {
                  deleteMutation.mutate(baby.id);
                }
              }}
              onSendReminder={() => reminderMutation.mutate(baby.id)}
            />
          ))}
        </div>
      )}

      <RegisterBabyModal open={showRegister} onClose={() => setShowRegister(false)} />
    </div>
  );
}

function BabyCard({
  baby,
  onDelete,
  onSendReminder,
}: {
  baby: BabySummary;
  onDelete: () => void;
  onSendReminder: () => void;
}) {
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-4">
      <div className="flex items-center gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <Link
              to={`/np/baby/${baby.id}`}
              className="font-semibold text-gray-900 hover:text-blue-600 transition-colors"
            >
              {baby.name}
            </Link>
            <span className="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded">
              {GENDER_LABEL[baby.gender]}
            </span>
            <span className="text-xs bg-blue-50 text-blue-700 px-1.5 py-0.5 rounded">
              {baby.appointment_count} 筆預約
            </span>
          </div>
          <div className="text-xs text-gray-500 mt-1 flex gap-3 flex-wrap">
            <span>出生：{baby.birth_date}</span>
            <span className="text-yellow-700 font-medium">滿月：{baby.full_moon_date}</span>
            <span>家長：{baby.parent_name}</span>
          </div>
        </div>
        <div className="flex items-center gap-1 flex-shrink-0">
          <button
            onClick={onSendReminder}
            className="p-2 rounded-lg hover:bg-blue-50 text-gray-400 hover:text-blue-600"
            title="寄送提醒信"
          >
            <Mail className="h-4 w-4" />
          </button>
          <button
            onClick={onDelete}
            className="p-2 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500"
            title="刪除"
          >
            <Trash2 className="h-4 w-4" />
          </button>
          <Link
            to={`/np/baby/${baby.id}`}
            className="p-2 rounded-lg hover:bg-gray-100 text-gray-400"
          >
            <ChevronRight className="h-4 w-4" />
          </Link>
        </div>
      </div>
    </div>
  );
}
