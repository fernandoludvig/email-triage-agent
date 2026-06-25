"use client";

import { useCallback, useEffect, useState } from "react";
import {
  getStats,
  getAgentStatus,
  getReviewQueue,
  getEmails,
  resolveReview,
} from "@/lib/api";
import StatsCards from "@/components/StatsCards";
import AgentStatus from "@/components/AgentStatus";
import EmailTable from "@/components/EmailTable";
import ReviewQueue from "@/components/ReviewQueue";
import ThemeToggle from "@/components/ThemeToggle";

const REFRESH_MS = 30000;

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [agent, setAgent] = useState(null);
  const [emails, setEmails] = useState([]);
  const [review, setReview] = useState([]);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  const load = useCallback(async () => {
    try {
      const [s, a, em, rv] = await Promise.all([
        getStats(),
        getAgentStatus(),
        getEmails(),
        getReviewQueue(),
      ]);
      setStats(s);
      setAgent(a);
      setEmails(em.emails || []);
      setReview(rv.emails || []);
      setError(null);
      setLastUpdated(new Date());
    } catch (err) {
      setError("Não foi possível conectar ao backend (http://localhost:8000).");
    }
  }, []);

  useEffect(() => {
    load();
    const id = setInterval(load, REFRESH_MS);
    return () => clearInterval(id);
  }, [load]);

  const handleResolve = useCallback(
    async (id) => {
      await resolveReview(id);
      await load();
    },
    [load]
  );

  return (
    <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <header className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Email Triage Agent
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Triagem de e-mails com IA — classificação, resposta automática e fila de revisão.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <p className="hidden text-xs text-slate-400 sm:block dark:text-slate-500">
            {lastUpdated
              ? `Atualizado ${lastUpdated.toLocaleTimeString("pt-BR")} · auto 30s`
              : "Carregando…"}
          </p>
          <ThemeToggle />
        </div>
      </header>

      {error && (
        <div className="mb-6 rounded-xl bg-red-50 px-4 py-3 text-sm text-red-700 ring-1 ring-red-100 dark:bg-red-500/10 dark:text-red-300 dark:ring-red-500/20">
          {error}
        </div>
      )}

      <div className="mb-6">
        <AgentStatus status={agent} />
      </div>

      <div className="mb-8">
        <StatsCards stats={stats} />
      </div>

      <div className="mb-8">
        <ReviewQueue items={review} onResolve={handleResolve} />
      </div>

      <EmailTable emails={emails} />

      <footer className="mt-10 text-center text-xs text-slate-400 dark:text-slate-600">
        Email Triage Agent · FastAPI + GPT-4o · Next.js
      </footer>
    </main>
  );
}
