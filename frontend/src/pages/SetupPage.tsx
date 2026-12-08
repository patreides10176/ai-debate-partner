import { useState } from "react";
import type { FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { api, errorMessage } from "../api";
import { Notice } from "../components/Notice";
import { readStoredUser, writeStoredUser } from "../storage";

export function SetupPage() {
  const navigate = useNavigate();
  const stored = readStoredUser();
  const [name, setName] = useState(stored?.displayName ?? "");
  const [topic, setTopic] = useState("");
  const [stance, setStance] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setPending(true);
    try {
      const displayName = name.trim();
      const userId = await resolveUser(displayName);
      const debate = await api.createDebate({
        user_id: userId,
        topic: topic.trim(),
        user_stance: stance.trim(),
      });
      navigate(`/debates/${debate.id}`);
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setPending(false);
    }
  }

  const stancePreview = stance.trim() || "your position";

  return (
    <section className="split">
      <div className="intro">
        <p className="eyebrow">A personalized opponent</p>
        <h1>Take a side. Hear the other one.</h1>
        <p className="lede">
          You pick the topic and the stance. The partner argues against you, cites its sources,
          and remembers where your arguments usually give way.
        </p>
        <ul className="feature-list">
          <li>Opposing arguments, kept short enough to answer.</li>
          <li>Sources attached to the reply. Mock sources are labeled as such.</li>
          <li>After the debate, a review of strengths, gaps, and fallacies.</li>
        </ul>
      </div>
      <form className="card form" onSubmit={onSubmit}>
        <label>
          Your name
          <input
            value={name}
            onChange={(event) => setName(event.target.value)}
            maxLength={120}
            required
            autoComplete="nickname"
            placeholder="Avery"
          />
        </label>
        <label>
          Topic
          <input
            value={topic}
            onChange={(event) => setTopic(event.target.value)}
            minLength={3}
            maxLength={300}
            required
            placeholder="A four-day work week"
          />
        </label>
        <label>
          Your stance
          <textarea
            value={stance}
            onChange={(event) => setStance(event.target.value)}
            minLength={3}
            maxLength={300}
            required
            rows={4}
            placeholder="Employers should move to a four-day week"
          />
        </label>
        <p className="preview">
          You argue: {stancePreview}. The partner takes the other side.
        </p>
        {error ? <Notice>{error}</Notice> : null}
        <button type="submit" className="button primary" disabled={pending}>
          {pending ? "Opening the floor…" : "Start the debate"}
        </button>
      </form>
    </section>
  );
}

async function resolveUser(displayName: string): Promise<string> {
  const stored = readStoredUser();
  if (stored && stored.displayName === displayName) {
    try {
      const existing = await api.getUser(stored.id);
      return existing.id;
    } catch {
      // The saved id is from another database. Create a new local user.
    }
  }
  const created = await api.createUser(displayName);
  writeStoredUser({ id: created.id, displayName: created.display_name });
  return created.id;
}
