import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  api,
  type Communication,
  type CommunicationChannel,
  type CommunicationOutcome,
  type Customer,
  type CustomerStatus,
  type DownloadEvent,
} from "../api";

export default function CustomerDetail() {
  const { id } = useParams();
  const nav = useNavigate();
  const customerId = useMemo(() => Number(id), [id]);

  const [c, setC] = useState<Customer | null>(null);
  const [comms, setComms] = useState<Communication[]>([]);
  const [dls, setDls] = useState<DownloadEvent[]>([]);
  const [memory, setMemory] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const [draft, setDraft] = useState<Partial<Customer>>({});
  const [saving, setSaving] = useState(false);

  const [ch, setCh] = useState<CommunicationChannel>("email");
  const [subj, setSubj] = useState("");
  const [sum, setSum] = useState("");
  const [bodyEx, setBodyEx] = useState("");
  const [out, setOut] = useState<CommunicationOutcome>("none");

  const [resName, setResName] = useState("");
  const [resDetail, setResDetail] = useState("");

  useEffect(() => {
    if (!Number.isFinite(customerId)) return;
    let alive = true;
    setErr(null);
    Promise.all([
      api.getCustomer(customerId),
      api.communications(customerId),
      api.downloads(customerId),
    ])
      .then(([cust, co, dl]) => {
        if (!alive) return;
        setC(cust);
        setDraft(cust);
        setComms(co);
        setDls(dl);
      })
      .catch((e: Error) => {
        if (alive) setErr(e.message);
      });
    return () => {
      alive = false;
    };
  }, [customerId]);

  async function saveCustomer() {
    if (!c) return;
    setSaving(true);
    setErr(null);
    try {
      const updated = await api.updateCustomer(c.id, {
        name: draft.name,
        university_or_club: draft.university_or_club,
        linkedin_url: draft.linkedin_url,
        email: draft.email,
        phone: draft.phone,
        other_contact: draft.other_contact,
        notes: draft.notes,
        status: draft.status,
      });
      setC(updated);
      setDraft(updated);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setSaving(false);
    }
  }

  async function addComm() {
    if (!c) return;
    if (!sum.trim()) {
      setErr("Please enter a communication summary (for AI memory and review).");
      return;
    }
    setErr(null);
    try {
      const row = await api.createCommunication(c.id, {
        channel: ch,
        subject: subj.trim() || null,
        summary: sum.trim(),
        body_excerpt: bodyEx.trim() || null,
        outcome: out,
      });
      setComms([row, ...comms]);
      setSubj("");
      setSum("");
      setBodyEx("");
      setOut("none");
    } catch (e) {
      setErr((e as Error).message);
    }
  }

  async function removeComm(cid: number) {
    if (!confirm("Delete this communication?")) return;
    await api.deleteCommunication(cid);
    setComms(comms.filter((x) => x.id !== cid));
  }

  async function addDl() {
    if (!c) return;
    if (!resName.trim()) {
      setErr("Please enter a resource name.");
      return;
    }
    setErr(null);
    try {
      const row = await api.createDownload(c.id, {
        resource_name: resName.trim(),
        detail: resDetail.trim() || null,
      });
      setDls([row, ...dls]);
      setResName("");
      setResDetail("");
    } catch (e) {
      setErr((e as Error).message);
    }
  }

  async function removeDl(did: number) {
    if (!confirm("Delete this download event?")) return;
    await api.deleteDownload(did);
    setDls(dls.filter((x) => x.id !== did));
  }

  async function loadMemory() {
    if (!c) return;
    setErr(null);
    try {
      const m = await api.memory(c.id);
      setMemory(m.memory_plaintext);
    } catch (e) {
      setErr((e as Error).message);
    }
  }

  async function removeCustomer() {
    if (!c) return;
    if (!confirm("Delete this customer and all related records? This cannot be undone.")) return;
    await api.deleteCustomer(c.id);
    nav("/customers");
  }

  if (!Number.isFinite(customerId)) {
    return <div className="err">Invalid customer ID</div>;
  }

  if (err && !c) {
    return (
      <div className="stack">
        <div className="err">{err}</div>
        <Link to="/customers">Back to list</Link>
      </div>
    );
  }

  if (!c) {
    return <div className="muted">Loading…</div>;
  }

  return (
    <div className="stack">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div>
          <div className="muted">
            <Link to="/customers">Customers</Link> / {c.name}
          </div>
          <div className="h2">{c.name}</div>
        </div>
        <button className="danger" type="button" onClick={removeCustomer}>
          Delete customer
        </button>
      </div>
      {err ? <div className="err">{err}</div> : null}

      <div className="card stack">
        <div className="h2" style={{ fontSize: 16 }}>
          Profile
        </div>
        <label className="stack">
          <span className="muted">Name</span>
          <input
            value={draft.name ?? ""}
            onChange={(e) => setDraft({ ...draft, name: e.target.value })}
          />
        </label>
        <label className="stack">
          <span className="muted">University / Club</span>
          <input
            value={draft.university_or_club ?? ""}
            onChange={(e) => setDraft({ ...draft, university_or_club: e.target.value })}
          />
        </label>
        <div className="row">
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">LinkedIn</span>
            <input
              value={draft.linkedin_url ?? ""}
              onChange={(e) => setDraft({ ...draft, linkedin_url: e.target.value })}
            />
          </label>
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">Email</span>
            <input
              value={draft.email ?? ""}
              onChange={(e) => setDraft({ ...draft, email: e.target.value })}
            />
          </label>
        </div>
        <div className="row">
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">Phone</span>
            <input
              value={draft.phone ?? ""}
              onChange={(e) => setDraft({ ...draft, phone: e.target.value })}
            />
          </label>
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">Status</span>
            <select
              value={draft.status ?? "new"}
              onChange={(e) => setDraft({ ...draft, status: e.target.value as CustomerStatus })}
            >
              <option value="new">new</option>
              <option value="contacted">contacted</option>
              <option value="interested">interested</option>
              <option value="registered">registered</option>
              <option value="paused">paused</option>
              <option value="lost">lost</option>
            </select>
          </label>
        </div>
        <label className="stack">
          <span className="muted">Other contact</span>
          <textarea
            value={draft.other_contact ?? ""}
            onChange={(e) => setDraft({ ...draft, other_contact: e.target.value })}
          />
        </label>
        <label className="stack">
          <span className="muted">Notes</span>
          <textarea
            value={draft.notes ?? ""}
            onChange={(e) => setDraft({ ...draft, notes: e.target.value })}
          />
        </label>
        <button className="primary" type="button" disabled={saving} onClick={saveCustomer}>
          {saving ? "Saving…" : "Save profile"}
        </button>
      </div>

      <div className="card stack">
        <div className="row" style={{ justifyContent: "space-between" }}>
          <div className="h2" style={{ fontSize: 16 }}>
            Communications (summary / excerpt)
          </div>
          <button type="button" onClick={loadMemory}>
            Generate memory text
          </button>
        </div>
        <div className="muted">
          Write a clear summary for each touchpoint to support AI context and conversion review.
        </div>
        {memory ? (
          <pre
            style={{
              margin: 0,
              padding: 12,
              borderRadius: 8,
              border: "1px solid var(--border)",
              overflow: "auto",
              maxHeight: 280,
              fontSize: 12,
              lineHeight: 1.45,
            }}
          >
            {memory}
          </pre>
        ) : null}
        <div className="row">
          <select value={ch} onChange={(e) => setCh(e.target.value as CommunicationChannel)}>
            <option value="email">email</option>
            <option value="linkedin">linkedin</option>
            <option value="phone">phone</option>
            <option value="meeting">meeting</option>
            <option value="other">other</option>
          </select>
          <select value={out} onChange={(e) => setOut(e.target.value as CommunicationOutcome)}>
            <option value="none">outcome: none</option>
            <option value="no_response">no_response</option>
            <option value="replied">replied</option>
            <option value="meeting_booked">meeting_booked</option>
            <option value="registered">registered</option>
            <option value="declined">declined</option>
          </select>
        </div>
        <label className="stack">
          <span className="muted">Subject (optional)</span>
          <input value={subj} onChange={(e) => setSubj(e.target.value)} />
        </label>
        <label className="stack">
          <span className="muted">Summary *</span>
          <textarea value={sum} onChange={(e) => setSum(e.target.value)} />
        </label>
        <label className="stack">
          <span className="muted">Body excerpt (optional)</span>
          <textarea value={bodyEx} onChange={(e) => setBodyEx(e.target.value)} />
        </label>
        <button className="primary" type="button" onClick={addComm}>
          Add communication
        </button>
      </div>

      <div className="card" style={{ padding: 0, overflow: "auto" }}>
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Channel</th>
              <th>Subject</th>
              <th>Summary</th>
              <th>Outcome</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {comms.map((x) => (
              <tr key={x.id}>
                <td className="muted" style={{ whiteSpace: "nowrap" }}>
                  {new Date(x.communicated_at).toLocaleString()}
                </td>
                <td>
                  <span className="pill">{x.channel}</span>
                </td>
                <td className="muted">{x.subject || "—"}</td>
                <td style={{ minWidth: 260 }}>
                  {x.summary}
                  {x.body_excerpt ? (
                    <div className="muted" style={{ marginTop: 6, fontSize: 12 }}>
                      Excerpt: {x.body_excerpt}
                    </div>
                  ) : null}
                </td>
                <td>
                  <span className="pill">{x.outcome}</span>
                </td>
                <td>
                  <button className="danger" type="button" onClick={() => removeComm(x.id)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
            {comms.length === 0 ? (
              <tr>
                <td colSpan={6} className="muted">
                  No communications yet
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>

      <div className="card stack">
        <div className="h2" style={{ fontSize: 16 }}>
          Downloads / resources
        </div>
        <div className="row">
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">Resource name *</span>
            <input value={resName} onChange={(e) => setResName(e.target.value)} />
          </label>
          <label className="stack" style={{ flex: "1 1 320px" }}>
            <span className="muted">Detail (optional)</span>
            <input value={resDetail} onChange={(e) => setResDetail(e.target.value)} />
          </label>
          <button className="primary" type="button" style={{ alignSelf: "end" }} onClick={addDl}>
            Record download
          </button>
        </div>
      </div>

      <div className="card" style={{ padding: 0, overflow: "auto" }}>
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Resource</th>
              <th>Detail</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {dls.map((x) => (
              <tr key={x.id}>
                <td className="muted" style={{ whiteSpace: "nowrap" }}>
                  {new Date(x.occurred_at).toLocaleString()}
                </td>
                <td>{x.resource_name}</td>
                <td className="muted">{x.detail || "—"}</td>
                <td>
                  <button className="danger" type="button" onClick={() => removeDl(x.id)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
            {dls.length === 0 ? (
              <tr>
                <td colSpan={4} className="muted">
                  No downloads yet
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </div>
  );
}
