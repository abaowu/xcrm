import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Customer, type CustomerStatus } from "../api";

const statuses: CustomerStatus[] = [
  "new",
  "contacted",
  "interested",
  "registered",
  "paused",
  "lost",
];

export default function Customers() {
  const [rows, setRows] = useState<Customer[]>([]);
  const [q, setQ] = useState("");
  const [status, setStatus] = useState<string>("");
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const queryKey = useMemo(() => `${q}__${status}`, [q, status]);

  useEffect(() => {
    let alive = true;
    setBusy(true);
    api
      .customers(q || undefined, status || undefined)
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
  }, [queryKey]);

  return (
    <div className="stack">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div>
          <div className="h2">Customers</div>
          <div className="muted">Search by name / email / university or club</div>
        </div>
        <Link to="/customers/new">
          <button className="primary" type="button">
            New customer
          </button>
        </Link>
      </div>
      {err ? <div className="err">{err}</div> : null}
      <div className="card row">
        <input
          placeholder="Search…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          style={{ minWidth: 220, flex: "1 1 220px" }}
        />
        <select value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All statuses</option>
          {statuses.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <span className="muted">{busy ? "Loading…" : `${rows.length} items`}</span>
      </div>
      <div className="card" style={{ padding: 0, overflow: "auto" }}>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>University/Club</th>
              <th>Email</th>
              <th>Status</th>
              <th>Updated</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((c) => (
              <tr key={c.id}>
                <td>
                  <Link to={`/customers/${c.id}`}>{c.name}</Link>
                </td>
                <td className="muted">{c.university_or_club || "—"}</td>
                <td className="muted">{c.email || "—"}</td>
                <td>
                  <span className="pill">{c.status}</span>
                </td>
                <td className="muted" style={{ whiteSpace: "nowrap" }}>
                  {new Date(c.updated_at).toLocaleString()}
                </td>
              </tr>
            ))}
            {rows.length === 0 ? (
              <tr>
                <td colSpan={5} className="muted">
                  No data
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </div>
  );
}
