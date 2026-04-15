import { useEffect, useMemo, useState } from "react";
import { api, type ClubResearch } from "../api";

function matches(row: ClubResearch, q: string): boolean {
  if (!q.trim()) return true;
  const s = q.trim().toLowerCase();
  const hay = [
    row.university_name,
    row.club_name,
    row.leader_names,
    row.leader_roles ?? "",
    row.contact_email ?? "",
    row.linkedin_url ?? "",
    row.notes ?? "",
    row.club_website,
    row.source_urls,
  ]
    .join(" ")
    .toLowerCase();
  return hay.includes(s);
}

export default function ClubIntel() {
  const [rows, setRows] = useState<ClubResearch[]>([]);
  const [q, setQ] = useState("");
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(true);

  useEffect(() => {
    let alive = true;
    setBusy(true);
    setErr(null);
    api
      .clubResearch()
      .then((r) => {
        if (alive) setRows(r);
      })
      .catch((e: Error) => {
        if (alive) setErr(e.message);
      })
      .finally(() => {
        if (alive) setBusy(false);
      });
    return () => {
      alive = false;
    };
  }, []);

  const filtered = useMemo(() => rows.filter((r) => matches(r, q)), [rows, q]);

  return (
    <div className="stack">
      <div>
        <div className="h2">Club intel</div>
        <div className="muted">
          Structured outreach data (university, entrepreneurship/tech club, website, leaders, email,
          LinkedIn). Filter is client-side over the loaded list.
        </div>
      </div>
      {err ? <div className="err">{err}</div> : null}
      <div className="card row">
        <input
          placeholder="Search university, club, leader, URL…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          style={{ minWidth: 240, flex: "1 1 240px" }}
        />
        <span className="muted">
          {busy ? "Loading…" : `${filtered.length} / ${rows.length} rows`}
        </span>
      </div>
      <div className="card" style={{ padding: 0, overflow: "auto" }}>
        <table>
          <thead>
            <tr>
              <th>University</th>
              <th>Club</th>
              <th>Leaders</th>
              <th>Email</th>
              <th>LinkedIn</th>
              <th>Club site</th>
              <th>Sources</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((r) => (
              <tr key={r.id}>
                <td>
                  <div>{r.university_name}</div>
                  {r.university_official_url ? (
                    <div className="muted" style={{ fontSize: 12, marginTop: 4 }}>
                      <a href={r.university_official_url} target="_blank" rel="noreferrer">
                        University site
                      </a>
                    </div>
                  ) : null}
                </td>
                <td style={{ minWidth: 200 }}>{r.club_name}</td>
                <td style={{ minWidth: 180 }}>
                  <div>{r.leader_names}</div>
                  {r.leader_roles ? (
                    <div className="muted" style={{ fontSize: 12, marginTop: 4 }}>
                      {r.leader_roles}
                    </div>
                  ) : null}
                  {r.notes ? (
                    <div className="muted" style={{ fontSize: 12, marginTop: 4 }}>
                      {r.notes}
                    </div>
                  ) : null}
                </td>
                <td style={{ minWidth: 160, fontSize: 13 }}>
                  {r.contact_email ? (
                    <span style={{ wordBreak: "break-word" }}>
                      {r.contact_email.split(";").map((e) => {
                        const addr = e.trim();
                        if (!addr) return null;
                        return (
                          <div key={addr} style={{ marginBottom: 4 }}>
                            <a href={`mailto:${addr}`}>{addr}</a>
                          </div>
                        );
                      })}
                    </span>
                  ) : (
                    <span className="muted">—</span>
                  )}
                </td>
                <td style={{ minWidth: 120 }}>
                  {r.linkedin_url ? (
                    <a href={r.linkedin_url} target="_blank" rel="noreferrer">
                      Page
                    </a>
                  ) : (
                    <span className="muted">—</span>
                  )}
                </td>
                <td>
                  <a href={r.club_website} target="_blank" rel="noreferrer">
                    Link
                  </a>
                </td>
                <td style={{ maxWidth: 280 }}>
                  {r.source_urls.split(/[|\n]/).map((u) => {
                    const url = u.trim();
                    if (!url) return null;
                    return (
                      <div key={url} style={{ marginBottom: 4 }}>
                        <a href={url} target="_blank" rel="noreferrer" style={{ wordBreak: "break-all" }}>
                          {url}
                        </a>
                      </div>
                    );
                  })}
                </td>
              </tr>
            ))}
            {!busy && filtered.length === 0 ? (
              <tr>
                <td colSpan={7} className="muted">
                  No rows match your search.
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </div>
  );
}
