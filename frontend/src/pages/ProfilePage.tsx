import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { api, errorMessage } from "../api";
import { Notice } from "../components/Notice";
import { readStoredUser } from "../storage";
import type { CountedLabel, DebateSummary, Profile } from "../types";

export function ProfilePage() {
  const stored = readStoredUser();
  const userId = stored?.id ?? "";
  const [profile, setProfile] = useState<Profile | null>(null);
  const [debates, setDebates] = useState<DebateSummary[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!userId) {
      return;
    }
    let cancelled = false;
    Promise.all([api.getProfile(userId), api.listDebates(userId)])
      .then(([loadedProfile, loadedDebates]) => {
        if (!cancelled) {
          setProfile(loadedProfile);
          setDebates(loadedDebates);
        }
      })
      .catch((caught: unknown) => {
        if (!cancelled) {
          setError(errorMessage(caught));
        }
      });
    return () => {
      cancelled = true;
    };
  }, [userId]);

  if (!stored) {
    return (
      <section className="card">
        <h1>No profile yet</h1>
        <p className="lede">Start a debate in this browser. The profile is kept for that name.</p>
        <Link className="button primary" to="/">
          New debate
        </Link>
      </section>
    );
  }
  if (error) {
    return <Notice>{error}</Notice>;
  }
  if (!profile) {
    return <p className="muted">Loading your profile…</p>;
  }

  return (
    <section className="stack">
      <header className="card">
        <p className="eyebrow">{stored.displayName}</p>
        <h1>Rhetorical profile</h1>
        <p className="lede">
          {profile.session_count === 0
            ? "Finish a debate to record strengths, weak spots, and recurring fallacies."
            : `Built from ${profile.session_count} finished debate${profile.session_count === 1 ? "" : "s"}.`}
        </p>
      </header>
      <div className="grid-2">
        <CountList title="Strengths" items={profile.strengths} />
        <CountList title="Weak spots" items={profile.weaknesses} />
        <CountList title="Recurring fallacies" items={profile.recurring_fallacies} />
        <CountList title="Style" items={profile.style_traits} />
      </div>
      <section className="card">
        <h2>Past debates</h2>
        {debates.length === 0 ? (
          <p className="muted">None yet.</p>
        ) : (
          <ul className="session-list">
            {debates.map((debate) => (
              <li key={debate.id}>
                <div>
                  <p className="session-topic">{debate.topic}</p>
                  <p className="muted">
                    {debate.status === "completed" ? "Analyzed" : "In progress"} ·{" "}
                    {new Date(debate.created_at).toLocaleString()}
                  </p>
                  {debate.summary ? <p>{debate.summary}</p> : null}
                </div>
                <Link
                  className="button"
                  to={
                    debate.status === "completed"
                      ? `/debates/${debate.id}/analysis`
                      : `/debates/${debate.id}`
                  }
                >
                  Open
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </section>
  );
}

function CountList({ title, items }: { title: string; items: CountedLabel[] }) {
  return (
    <section className="card">
      <h2>{title}</h2>
      {items.length === 0 ? (
        <p className="muted">Nothing recorded.</p>
      ) : (
        <ul className="counts">
          {items.map((item) => (
            <li key={item.label}>
              <span>{item.label}</span>
              <strong>{item.count}</strong>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
