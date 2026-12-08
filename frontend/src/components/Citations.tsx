import type { Source } from "../types";

export function Citations({ sources }: { sources: Source[] }) {
  if (sources.length === 0) {
    return null;
  }
  return (
    <ol className="citations">
      {sources.map((source) => (
        <li key={source.id}>
          <p className="cite-title">{source.title}</p>
          <p className="cite-meta">
            {source.publisher}
            {source.is_mock ? " · Mock source" : ""}
          </p>
          {source.locator.startsWith("http://") || source.locator.startsWith("https://") ? (
            <a className="cite-locator" href={source.locator} rel="noreferrer" target="_blank">
              {source.locator}
            </a>
          ) : (
            <code className="cite-locator">{source.locator}</code>
          )}
          <p className="cite-snippet">{source.snippet}</p>
        </li>
      ))}
    </ol>
  );
}
