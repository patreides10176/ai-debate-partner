import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { ApiError, api, errorMessage } from "../api";
import { Notice } from "../components/Notice";
import type { Analysis, Debate } from "../types";

export function AnalysisPage() {
  const { debateId = "" } = useParams();
  const [debate, setDebate] = useState<Debate | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const loaded = await api.getDebate(debateId);
        if (cancelled) {
          return;
        }
        setDebate(loaded);
        if (loaded.analysis) {
          setAnalysis(loaded.analysis);
          return;
        }
        if (!loaded.messages.some((message) => message.role === "user")) {
          setError("Add at least one argument before requesting analysis.");
          return;
        }
        try {
          const created = await api.analyze(debateId);
          if (!cancelled) {
            setAnalysis(created);
          }
        } catch (caught) {
          if (caught instanceof ApiError && caught.message.includes("already has an analysis")) {
            const again = await api.getDebate(debateId);
            if (!cancelled) {
              setAnalysis(again.analysis);
            }
            return;
          }
          throw caught;
        }
      } catch (caught) {
        if (!cancelled) {
          setError(errorMessage(caught));
        }
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, [debateId]);

  if (error) {
    return (
      <section className="stack">
        <Notice>{error}</Notice>
        <Link className="button" to={`/debates/${debateId}`}>
          Back to the debate
        </Link>
      </section>
    );
  }
  if (!analysis || !debate) {
    return <p className="muted">Reviewing the transcript…</p>;
  }

  return (
    <section className="stack">
      <header className="card">
        <p className="eyebrow">Analysis</p>
        <h1>{debate.topic}</h1>
        <p className="lede">{analysis.session_summary}</p>
        <div className="row-actions">
          <Link className="button" to={`/debates/${debate.id}`}>
            Transcript
          </Link>
          <Link className="button primary" to="/profile">
            Rhetorical profile
          </Link>
        </div>
      </header>

      <div className="grid-2">
        <PointList title="Strongest points" items={analysis.strongest_points} tone="good" />
        <PointList title="Weakest points" items={analysis.weakest_points} tone="warn" />
      </div>

      <section className="card">
        <h2>Logical fallacies</h2>
        {analysis.fallacies.length === 0 ? (
          <p className="muted">None called in this transcript.</p>
        ) : (
          <ul className="fallacies">
            {analysis.fallacies.map((fallacy) => (
              <li key={`${fallacy.name}-${fallacy.excerpt}`}>
                <p className="fallacy-name">{fallacy.name}</p>
                <blockquote>{fallacy.excerpt}</blockquote>
                <p>{fallacy.explanation}</p>
              </li>
            ))}
          </ul>
        )}
      </section>

      <div className="grid-2">
        <PointList title="Try next time" items={analysis.suggested_improvements} />
        <PointList title="How you argued" items={analysis.style_observations} />
      </div>
    </section>
  );
}

function PointList({
  title,
  items,
  tone,
}: {
  title: string;
  items: string[];
  tone?: "good" | "warn";
}) {
  return (
    <section className={`card ${tone ?? ""}`}>
      <h2>{title}</h2>
      <ul className="points">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </section>
  );
}
