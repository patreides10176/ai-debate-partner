import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { Link, useParams } from "react-router-dom";

import { api, errorMessage } from "../api";
import { Citations } from "../components/Citations";
import { Notice } from "../components/Notice";
import type { Debate } from "../types";

export function DebatePage() {
  const { debateId = "" } = useParams();
  const [debate, setDebate] = useState<Debate | null>(null);
  const [draft, setDraft] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const transcript = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .getDebate(debateId)
      .then((loaded) => {
        if (!cancelled) {
          setDebate(loaded);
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
  }, [debateId]);

  useEffect(() => {
    const node = transcript.current;
    const latest = node?.querySelector("article:last-of-type");
    if (!node || !(latest instanceof HTMLElement)) {
      return;
    }
    node.scrollTop = latest.offsetTop - node.offsetTop;
  }, [debate?.messages.length]);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const content = draft.trim();
    if (!content || !debate || debate.status !== "active") {
      return;
    }
    setPending(true);
    setError("");
    try {
      const result = await api.postTurn(debate.id, content);
      setDebate(result.debate);
      setDraft("");
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setPending(false);
    }
  }

  if (error && !debate) {
    return <Notice>{error}</Notice>;
  }
  if (!debate) {
    return <p className="muted">Loading the debate…</p>;
  }

  const closed = debate.status !== "active";

  return (
    <section className="debate">
      <header className="card debate-head">
        <p className="eyebrow">{closed ? "Closed" : "Live"}</p>
        <h1>{debate.topic}</h1>
        <div className="stances">
          <p>
            <span>You</span>
            {debate.user_stance}
          </p>
          <p>
            <span>Partner</span>
            {debate.opponent_stance}
          </p>
        </div>
      </header>

      <div className="transcript" aria-live="polite" ref={transcript}>
        {debate.messages.length === 0 ? (
          <p className="empty">
            Make the opening argument. The partner answers on the other side and attaches its
            sources.
          </p>
        ) : (
          debate.messages.map((message) => (
            <article key={message.id} className={`bubble ${message.role}`}>
              <p className="speaker">{message.role === "user" ? "You" : "Partner"}</p>
              <p className="bubble-body">{message.content}</p>
              {message.role === "assistant" ? <Citations sources={message.citations} /> : null}
            </article>
          ))
        )}
      </div>

      {error ? <Notice>{error}</Notice> : null}

      {closed ? (
        <div className="composer closed">
          <p>This debate is closed.</p>
          <Link className="button primary" to={`/debates/${debate.id}/analysis`}>
            Read the analysis
          </Link>
        </div>
      ) : (
        <form className="composer" onSubmit={onSubmit}>
          <label className="sr-only" htmlFor="turn">
            Your argument
          </label>
          <textarea
            id="turn"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            maxLength={8000}
            rows={4}
            placeholder="State the claim, then the reason."
            disabled={pending}
          />
          <div className="composer-actions">
            <button type="submit" className="button primary" disabled={pending || !draft.trim()}>
              {pending ? "Waiting for the reply…" : "Send"}
            </button>
            {debate.messages.some((message) => message.role === "user") ? (
              <Link className="button" to={`/debates/${debate.id}/analysis`}>
                End debate and analyze
              </Link>
            ) : null}
          </div>
        </form>
      )}
    </section>
  );
}
