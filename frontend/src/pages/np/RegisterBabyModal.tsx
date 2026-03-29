import { useState, type FormEvent } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { babiesApi } from "../../api/babies";
import { Modal } from "../../components/ui/Modal";
import { Input } from "../../components/ui/Input";
import { Button } from "../../components/ui/Button";
import type { BabyCreate } from "../../types";

interface Props {
  open: boolean;
  onClose: () => void;
}

export function RegisterBabyModal({ open, onClose }: Props) {
  const queryClient = useQueryClient();
  const [form, setForm] = useState<BabyCreate>({
    name: "",
    birth_date: "",
    gender: "unknown",
    parent_name: "",
    parent_email: "",
    parent_phone: "",
    notes: "",
  });

  const mutation = useMutation({
    mutationFn: babiesApi.create,
    onSuccess: (baby) => {
      queryClient.invalidateQueries({ queryKey: ["babies"] });
      toast.success(`已新增「${baby.name}」，滿月日：${baby.full_moon_date}`);
      setForm({ name: "", birth_date: "", gender: "unknown", parent_name: "", parent_email: "", parent_phone: "", notes: "" });
      onClose();
    },
    onError: (err: any) => {
      toast.error(err.response?.data?.detail ?? "新增失敗");
    },
  });

  const set = (key: keyof BabyCreate) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
    setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    mutation.mutate(form);
  };

  return (
    <Modal open={open} onClose={onClose} title="新增寶寶">
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <div className="grid grid-cols-2 gap-3">
          <Input label="寶寶姓名 *" value={form.name} onChange={set("name")} required placeholder="例：王小明" />
          <div className="flex flex-col gap-1">
            <label className="text-sm font-medium text-gray-700">性別</label>
            <select
              value={form.gender}
              onChange={set("gender")}
              className="rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
            >
              <option value="unknown">未知</option>
              <option value="male">男</option>
              <option value="female">女</option>
            </select>
          </div>
        </div>

        <Input
          label="出生日期 *"
          type="date"
          value={form.birth_date}
          onChange={set("birth_date")}
          required
        />

        <Input label="家長姓名 *" value={form.parent_name} onChange={set("parent_name")} required placeholder="例：王大明" />
        <Input label="家長 Email *" type="email" value={form.parent_email} onChange={set("parent_email")} required placeholder="parent@example.com" />
        <Input label="家長電話" type="tel" value={form.parent_phone} onChange={set("parent_phone")} placeholder="0912-345-678" />

        <div className="flex flex-col gap-1">
          <label className="text-sm font-medium text-gray-700">備註</label>
          <textarea
            value={form.notes}
            onChange={set("notes")}
            rows={2}
            className="rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:border-blue-500 resize-none"
            placeholder="特殊狀況或備注..."
          />
        </div>

        <div className="flex gap-2 pt-1">
          <Button variant="secondary" type="button" onClick={onClose} className="flex-1">取消</Button>
          <Button type="submit" loading={mutation.isPending} className="flex-1">新增</Button>
        </div>
      </form>
    </Modal>
  );
}
