import { useState } from "react";
import type { UserNeeds } from "../types";

interface Props {
  onSubmit: (needs: UserNeeds) => void;
  ollamaStatus: { available: boolean; models: string[]; message: string } | null;
}

const TASKS = [
  { value: "summarization", label: "خلاصه‌سازی" },
  { value: "qa", label: "پرسش‌وپاسخ" },
  { value: "content", label: "تولید محتوا" },
  { value: "coding", label: "کدنویسی" },
];

const PRIVACY = ["low", "medium", "high"];

export default function NeedsForm({ onSubmit, ollamaStatus }: Props) {
  const [needs, setNeeds] = useState<UserNeeds>({
    task: "summarization",
    privacy: "medium",
    ram_gb: 16,
    requests: 5000,
    input_tokens: 1500,
    output_tokens: 300,
    budget: 100,
  });

  const set = (field: keyof UserNeeds, value: string | number) =>
    setNeeds((prev) => ({ ...prev, [field]: value }));

  return (
    <form className="form" onSubmit={(e) => { e.preventDefault(); onSubmit(needs); }}>
      <h2>نیازهای شما</h2>

      {ollamaStatus && (
        <div className={`ollama-status ${ollamaStatus.available ? "ok" : "warn"}`}>
          {ollamaStatus.message}
          {ollamaStatus.models.length > 0 && (
            <div>مدل‌های نصب‌شده: {ollamaStatus.models.join(", ")}</div>
          )}
        </div>
      )}

      <div className="grid">
        <div>
          <label>نوع کار</label>
          <select value={needs.task} onChange={(e) => set("task", e.target.value)}>
            {TASKS.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
        </div>

        <div>
          <label>حریم خصوصی</label>
          <select value={needs.privacy} onChange={(e) => set("privacy", e.target.value)}>
            {PRIVACY.map((p) => <option key={p} value={p}>{p}</option>)}
          </select>
        </div>

        <div>
          <label>RAM (GB)</label>
          <input type="number" min={1} value={needs.ram_gb}
            onChange={(e) => set("ram_gb", Number(e.target.value))} />
        </div>

        <div>
          <label>درخواست ماهانه</label>
          <input type="number" min={1} value={needs.requests}
            onChange={(e) => set("requests", Number(e.target.value))} />
        </div>

        <div>
          <label>توکن ورودی</label>
          <input type="number" min={1} value={needs.input_tokens}
            onChange={(e) => set("input_tokens", Number(e.target.value))} />
        </div>

        <div>
          <label>توکن خروجی</label>
          <input type="number" min={1} value={needs.output_tokens}
            onChange={(e) => set("output_tokens", Number(e.target.value))} />
        </div>

        <div>
          <label>بودجه ($)</label>
          <input type="number" min={0} value={needs.budget}
            onChange={(e) => set("budget", Number(e.target.value))} />
        </div>
      </div>

      <button type="submit">پیشنهاد بده</button>
    </form>
  );
}