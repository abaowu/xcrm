import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, type CustomerStatus } from "../api";

export default function CustomerNew() {
  const nav = useNavigate();
  const [name, setName] = useState("");
  const [university_or_club, setUniversityOrClub] = useState("");
  const [linkedin_url, setLinkedin] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [other_contact, setOther] = useState("");
  const [notes, setNotes] = useState("");
  const [status, setStatus] = useState<CustomerStatus>("new");
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit() {
    setErr(null);
    if (!name.trim()) {
      setErr("Please enter a customer name.");
      return;
    }
    setBusy(true);
    try {
      const c = await api.createCustomer({
        name: name.trim(),
        university_or_club: university_or_club.trim() || null,
        linkedin_url: linkedin_url.trim() || null,
        email: email.trim() || null,
        phone: phone.trim() || null,
        other_contact: other_contact.trim() || null,
        notes: notes.trim() || null,
        status,
      });
      nav(`/customers/${c.id}`);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <div className="h2">New customer</div>
      {err ? <div className="err">{err}</div> : null}
      <div className="card stack">
        <label className="stack">
          <span className="muted">Name *</span>
          <input value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        <label className="stack">
          <span className="muted">University / Club</span>
          <input value={university_or_club} onChange={(e) => setUniversityOrClub(e.target.value)} />
        </label>
        <div className="row">
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">LinkedIn</span>
            <input value={linkedin_url} onChange={(e) => setLinkedin(e.target.value)} />
          </label>
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">Email</span>
            <input value={email} onChange={(e) => setEmail(e.target.value)} />
          </label>
        </div>
        <div className="row">
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">Phone</span>
            <input value={phone} onChange={(e) => setPhone(e.target.value)} />
          </label>
          <label className="stack" style={{ flex: "1 1 240px" }}>
            <span className="muted">Status</span>
            <select value={status} onChange={(e) => setStatus(e.target.value as CustomerStatus)}>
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
          <textarea value={other_contact} onChange={(e) => setOther(e.target.value)} />
        </label>
        <label className="stack">
          <span className="muted">Notes</span>
          <textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
        </label>
        <div className="row">
          <button className="primary" type="button" disabled={busy} onClick={submit}>
            {busy ? "Saving…" : "Create"}
          </button>
          <button type="button" disabled={busy} onClick={() => nav(-1)}>
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}
