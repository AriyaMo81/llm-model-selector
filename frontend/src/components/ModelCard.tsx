import type { Recommendation } from "../types";

const LABELS: Record<string, string> = {
  quality: "کیفیت", privacy: "حریم خصوصی", ram: "RAM",
  context: "Context", cost: "هزینه",
};

interface Props {
  rec: Recommendation;
  rank: number;
  installed?: boolean;
}

export default function ModelCard({ rec, rank, installed }: Props) {
  const { model, score, monthly_cost, pros, limits, breakdown } = rec;

  return (
    <div className="model-card">
      <div className="header">
        <h3>
          #{rank} {model.name}
          {installed && <span className="badge">نصب‌شده</span>}
        </h3>
        <div className="kind">{model.kind === "local" ? "محلی" : "ابری"}</div>
      </div>

      <div className="score-label">
        <span>امتیاز</span>
        <strong>{score}/100</strong>
      </div>
      <div className="bar"><div className="fill" style={{ width: `${score}%` }} /></div>

      <div className="cost">هزینهٔ ماهانه: <strong>${monthly_cost.toFixed(2)}</strong></div>

      <h4>تفکیک امتیاز</h4>
      <div className="grid-small">
        {Object.entries(breakdown).map(([key, value]) => (
          <div key={key} className={`criterion ${value < 0 ? "negative" : ""}`}>
            <span>{LABELS[key] ?? key}</span>
            <strong>{value > 0 ? `+${value}` : value}</strong>
          </div>
        ))}
      </div>

      {pros.length > 0 && (
        <>
          <h4>نقاط قوت</h4>
          <ul className="pros">{pros.map((p, i) => <li key={i}>✅ {p}</li>)}</ul>
        </>
      )}

      {limits.length > 0 && (
        <>
          <h4>محدودیت‌ها</h4>
          <ul className="limits">{limits.map((l, i) => <li key={i}>⚠️ {l}</li>)}</ul>
        </>
      )}
    </div>
  );
}