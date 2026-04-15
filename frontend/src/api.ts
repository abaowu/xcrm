const base = "/api";

async function j<T>(res: Response | Promise<Response>): Promise<T> {
  const r = await res;
  if (!r.ok) {
    const text = await r.text();
    throw new Error(text || r.statusText);
  }
  return r.json() as Promise<T>;
}

export type CustomerStatus =
  | "new"
  | "contacted"
  | "interested"
  | "registered"
  | "paused"
  | "lost";

export type CommunicationChannel = "email" | "linkedin" | "phone" | "meeting" | "other";
export type CommunicationOutcome =
  | "none"
  | "no_response"
  | "replied"
  | "meeting_booked"
  | "registered"
  | "declined";

export interface Customer {
  id: number;
  name: string;
  university_or_club: string | null;
  linkedin_url: string | null;
  email: string | null;
  phone: string | null;
  other_contact: string | null;
  notes: string | null;
  status: CustomerStatus;
  created_at: string;
  updated_at: string;
}

export interface Communication {
  id: number;
  customer_id: number;
  channel: CommunicationChannel;
  subject: string | null;
  summary: string;
  body_excerpt: string | null;
  outcome: CommunicationOutcome;
  communicated_at: string;
}

export interface DownloadEvent {
  id: number;
  customer_id: number;
  resource_name: string;
  detail: string | null;
  occurred_at: string;
}

export interface Stats {
  customers: number;
  communications: number;
  downloads: number;
  /** Present when API supports `ClubResearch` stats. */
  club_research?: number;
}

export interface ClubResearch {
  id: number;
  country_code: string;
  university_name: string;
  university_official_url: string | null;
  club_name: string;
  club_website: string;
  leader_names: string;
  leader_roles: string | null;
  contact_email: string | null;
  linkedin_url: string | null;
  source_urls: string;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export const api = {
  health: () => j<{ ok: boolean }>(fetch(`${base}/health`)),
  stats: () => j<Stats>(fetch(`${base}/stats`)),
  customers: (q?: string, status?: string) => {
    const p = new URLSearchParams();
    if (q) p.set("q", q);
    if (status) p.set("status", status);
    const qs = p.toString();
    return j<Customer[]>(fetch(`${base}/customers${qs ? `?${qs}` : ""}`));
  },
  createCustomer: (body: Partial<Customer> & { name: string }) =>
    j<Customer>(
      fetch(`${base}/customers`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
    ),
  getCustomer: (id: number) => j<Customer>(fetch(`${base}/customers/${id}`)),
  updateCustomer: (id: number, body: Record<string, unknown>) =>
    j<Customer>(
      fetch(`${base}/customers/${id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
    ),
  deleteCustomer: (id: number) =>
    j<{ deleted: boolean }>(fetch(`${base}/customers/${id}`, { method: "DELETE" })),
  communications: (customerId: number) =>
    j<Communication[]>(fetch(`${base}/customers/${customerId}/communications`)),
  createCommunication: (
    customerId: number,
    body: {
      channel: CommunicationChannel;
      subject?: string | null;
      summary: string;
      body_excerpt?: string | null;
      outcome?: CommunicationOutcome;
      communicated_at?: string | null;
    },
  ) =>
    j<Communication>(
      fetch(`${base}/customers/${customerId}/communications`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
    ),
  updateCommunication: (id: number, body: Record<string, unknown>) =>
    j<Communication>(
      fetch(`${base}/communications/${id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
    ),
  deleteCommunication: (id: number) =>
    j<{ deleted: boolean }>(fetch(`${base}/communications/${id}`, { method: "DELETE" })),
  downloads: (customerId: number) =>
    j<DownloadEvent[]>(fetch(`${base}/customers/${customerId}/downloads`)),
  createDownload: (
    customerId: number,
    body: { resource_name: string; detail?: string | null; occurred_at?: string | null },
  ) =>
    j<DownloadEvent>(
      fetch(`${base}/customers/${customerId}/downloads`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
    ),
  updateDownload: (id: number, body: Record<string, unknown>) =>
    j<DownloadEvent>(
      fetch(`${base}/downloads/${id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
    ),
  deleteDownload: (id: number) =>
    j<{ deleted: boolean }>(fetch(`${base}/downloads/${id}`, { method: "DELETE" })),
  memory: (customerId: number) =>
    j<{
      customer_id: number;
      profile_text: string;
      timeline: {
        at: string;
        channel: string;
        subject: string | null;
        summary: string;
        outcome: string;
      }[];
      memory_plaintext: string;
    }>(fetch(`${base}/customers/${customerId}/memory`)),
  clubResearch: () => j<ClubResearch[]>(fetch(`${base}/club-research`)),
};
