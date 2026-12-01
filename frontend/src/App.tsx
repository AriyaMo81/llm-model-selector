import { useState } from "react";
import NeedsForm from "./components/NeedsForm";
import ModelCard from "./components/ModelCard";
import { getOllamaStatus, rankModels } from "./api/client";
import type { OllamaStatus, Recommendation, UserNeeds } from "./types";

export default function App() {
  const [recs, setRecs] = useState<Recommendation[]>([]);
  const [ollama, setOllama] = useState<OllamaStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (needs: UserNeeds) => {
    setLoading(true);
    setError(null);
    try {
      const [o, r] = await Promise.all([getOllamaStatus(), rankModels(needs)]);
      setOllama(o.data);
      setRecs(r.data);
    } catch (err) {
      setError("خطا در ارتباط با سرور — مطمئن شو backend روی پورت 8000 اجراست.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header>
        <h1>🧭 مدل‌یار</h1>
        <p>انتخاب مدل زبانی محلی/ابری بر اساس نیاز شما</p>
      </header>

      <main>
        <NeedsForm onSubmit={handleSubmit} ollamaStatus={ollama} />
        {loading && <div className="loading">در حال محاسبه...</div>}
        {error && <div className="error">{error}</div>}

        {recs.length > 0 && (
          <section className="results">
            <h2>سه مدل برتر</h2>
            <div className="cards">
              {recs.map((rec, i) => (
                <ModelCard
                  key={rec.model.name}
                  rec={rec}
                  rank={i + 1}
                  installed={ollama?.models.includes(rec.model.name)}
                />
              ))}
            </div>
          </section>
        )}
      </main>

      <footer>⚠️ قیمت‌ها و امتیازهای کاتالوگ نمونه‌اند.</footer>
    </div>
  );
}