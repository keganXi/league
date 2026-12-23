import React, { useCallback, useEffect, useState } from "react";
import { CareerInboxData, fetchCareerInbox, updateCareerInbox } from "../../api/manager";

const formatMailDate = (value: string) => {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "Recently" : date.toLocaleString("en-GB", {
    day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit",
  });
};

const ManagerInbox: React.FC<{ careerId: number; onUnreadChange?: (count: number) => void }> = ({ careerId, onUnreadChange }) => {
  const [inbox, setInbox] = useState<CareerInboxData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<number | "all" | null>(null);

  const load = useCallback(async () => {
    setLoading(true); setError("");
    try { const data = await fetchCareerInbox(careerId); setInbox(data); onUnreadChange?.(data.unread_count); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "Unable to load your inbox."); }
    finally { setLoading(false); }
  }, [careerId, onUnreadChange]);

  useEffect(() => { void load(); }, [load]);

  const markRead = async (id?: number) => {
    setBusyId(id ?? "all");
    try {
      await updateCareerInbox(careerId, id ? "mark_read" : "mark_all_read", id);
      await load();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Unable to update your inbox."); }
    finally { setBusyId(null); }
  };

  return (
    <div className="mt-8">
      <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/60">Manager correspondence</p>
          <h2 className="mt-1 text-2xl font-semibold tracking-tight">Inbox</h2>
          <p className="mt-1 text-sm text-white/40">Transfer decisions, negotiation replies and scouting alerts.</p>
        </div>
        {!!inbox?.unread_count && <button type="button" disabled={busyId !== null} onClick={() => void markRead()} className="rounded-lg border border-white/10 px-3 py-2 text-xs text-white/65 transition hover:border-emerald-200/30 hover:text-emerald-100 disabled:opacity-40">Mark all as read</button>}
      </div>
      {error && <p className="mb-4 rounded-xl border border-rose-300/15 bg-rose-300/[0.04] p-3 text-xs text-rose-200">{error}</p>}
      {loading ? <div className="rounded-2xl border border-white/[0.07] bg-[#101917] p-10 text-center text-sm text-white/40">Loading inbox…</div>
        : !inbox?.messages.length ? <div className="rounded-2xl border border-white/[0.07] bg-[#101917] px-6 py-16 text-center"><div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl border border-white/10 bg-white/[0.03] text-xl text-white/35">✉</div><h3 className="mt-4 text-sm font-semibold text-white/75">Your inbox is clear</h3><p className="mt-2 text-xs text-white/35">Transfer responses and updates about shortlisted players will appear here.</p></div>
        : <div className="space-y-2">
          {inbox.messages.map((mail) => <article key={mail.id} className={`rounded-2xl border p-4 transition ${mail.is_read ? "border-white/[0.07] bg-[#101917]" : "border-emerald-200/20 bg-emerald-300/[0.045]"}`}>
            <div className="flex items-start gap-3">
              <div className={`mt-1 h-2 w-2 shrink-0 rounded-full ${mail.is_read ? "bg-white/15" : "bg-emerald-300"}`} />
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-[10px] font-medium uppercase tracking-[0.15em] text-white/35">{mail.sender} · {mail.category}</p>
                  <time className="text-[10px] text-white/30">{formatMailDate(mail.created_at)}</time>
                </div>
                <h3 className={`mt-2 text-sm ${mail.is_read ? "font-medium text-white/75" : "font-semibold text-white"}`}>{mail.subject}</h3>
                <p className="mt-2 whitespace-pre-line text-xs leading-6 text-white/50">{mail.body}</p>
                {!mail.is_read && <button type="button" disabled={busyId !== null} onClick={() => void markRead(mail.id)} className="mt-3 text-[10px] font-semibold text-emerald-200/75 transition hover:text-emerald-100 disabled:opacity-40">Mark as read</button>}
              </div>
            </div>
          </article>)}
        </div>}
    </div>
  );
};

export default ManagerInbox;
