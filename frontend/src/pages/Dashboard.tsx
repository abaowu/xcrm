import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Stats } from "../api";

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .stats()
      .then((s) => {
        if (alive) setStats(s);
      })
      .catch((e: Error) => {
        if (alive) setErr(e.message);
      });
    return () => {
      alive = false;
    };
  }, []);

  return (
    <div className="stack">
      <div>
        <div className="h2">Dashboard</div>
        <div className="muted">
          Lightweight CRM for US university student clubs: customer profiles, communication summaries
          for AI memory + conversion review, and download tracking.
        </div>
      </div>
      {err ? <div className="err">{err}</div> : null}
      <div className="grid4">
        <div className="card stat">
          <div className="num">{stats?.customers ?? "—"}</div>
          <div className="lbl">Customers</div>
        </div>
        <div className="card stat">
          <div className="num">{stats?.communications ?? "—"}</div>
          <div className="lbl">Communications</div>
        </div>
        <div className="card stat">
          <div className="num">{stats?.downloads ?? "—"}</div>
          <div className="lbl">Downloads</div>
        </div>
        <div className="card stat">
          <div className="num">{stats?.club_research ?? "—"}</div>
          <div className="lbl">Club intel</div>
        </div>
      </div>
      <div className="card row">
        <Link to="/customers">
          <button className="primary" type="button">
            Manage customers
          </button>
        </Link>
        <span className="muted">Default SQLite path: `backend/data/crm.sqlite3`</span>
      </div>
    </div>
  );
}
