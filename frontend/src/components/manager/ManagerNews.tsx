import React, { useEffect, useMemo, useState } from "react";
import { fetchNews, fetchLeagueAnalysis } from "../../api/news";
import type { LeagueAnalysisArticle, News } from "../../store/news";

type Channel = "sky" | "talksport" | "x";

const TALKSPORT_PANEL = [
  "Rory Jennings", "Jim White", "Simon Jordan", "Gabby Agbonlahor",
  "Jason Cundy", "Jamie O'Hara", "Martin Keown",
];
const TRANSFER_JOURNALISTS = [
  "Fabrizio Romano", "Samuel Luckhurst", "David Ornstein", "Florian Plettenberg",
];

const channelMeta: Record<Channel, { name: string; eyebrow: string; description: string }> = {
  sky: {
    name: "Sky Sports",
    eyebrow: "THE ANALYSIS DESK",
    description: "Professional analysis of performances, tactics, transfers and the bigger picture.",
  },
  talksport: {
    name: "talkSPORT",
    eyebrow: "THE DEBATE ROOM",
    description: "Lively, conversational reaction to results, form, pressure and club expectations.",
  },
  x: {
    name: "X · Transfer feed",
    eyebrow: "BREAKING ON THE TIMELINE",
    description: "Short-form transfer updates from the journalists covering your football world.",
  },
};

const formatDate = (value?: string) => {
  if (!value) return "Career world";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Career world"
    : date.toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
};

const ManagerNews: React.FC<{ onBack: () => void }> = ({ onBack }) => {
  const [channel, setChannel] = useState<Channel>("sky");
  const [articles, setArticles] = useState<LeagueAnalysisArticle[]>([]);
  const [news, setNews] = useState<News[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    Promise.allSettled([fetchLeagueAnalysis(), fetchNews()]).then(([analysisResult, newsResult]) => {
      if (!active) return;
      const failures: string[] = [];
      if (analysisResult.status === "fulfilled") setArticles(analysisResult.value as LeagueAnalysisArticle[]);
      else failures.push("league analysis");
      if (newsResult.status === "fulfilled") setNews(newsResult.value as News[]);
      else failures.push("news feed");
      if (failures.length === 2) setError("The news workspace could not connect to the career world.");
      setLoading(false);
    });
    return () => { active = false; };
  }, []);

  const transferNews = useMemo(
    () => news.filter((item) => item.news_type === "TRANSFERS").slice(0, 30),
    [news],
  );
  const generalNews = useMemo(
    () => news.filter((item) => item.news_type !== "TRANSFERS"),
    [news],
  );
  const skyDeskNews = useMemo(() => [...generalNews, ...transferNews], [generalNews, transferNews]);

  const openArticleCount = channel === "x"
    ? transferNews.length
    : channel === "sky"
      ? articles.length + skyDeskNews.length
      : articles.length + generalNews.length;

  return (
    <main className="relative min-h-screen overflow-hidden bg-[#080d0c] text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_75%_0%,rgba(16,185,129,0.12),transparent_36%)]" />
      <div className="relative mx-auto min-h-screen w-full max-w-[1600px] px-5 py-7 sm:px-8 lg:px-10 lg:py-9">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.07] pb-6">
          <div>
            <button type="button" onClick={onBack} className="mb-4 inline-flex items-center gap-2 text-xs text-white/45 transition hover:text-white">
              <span aria-hidden="true">←</span> Back to headquarters
            </button>
            <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">Manager workspace / Media</p>
            <h1 className="mt-1 text-2xl font-semibold tracking-tight sm:text-3xl">Newsroom</h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-white/40">Follow the stories, opinions and transfer chatter shaping your career world.</p>
          </div>
          <div className="rounded-xl border border-white/[0.08] bg-white/[0.025] px-4 py-3">
            <p className="text-[10px] uppercase tracking-wider text-white/35">Stories in this feed</p>
            <p className="mt-1 text-xl font-semibold tabular-nums text-white">{openArticleCount}</p>
          </div>
        </header>

        <div className="mt-7 grid gap-3 md:grid-cols-3">
          {(["sky", "talksport", "x"] as Channel[]).map((key) => {
            const meta = channelMeta[key];
            const active = channel === key;
            return (
              <button key={key} type="button" onClick={() => setChannel(key)} className={`rounded-2xl border p-4 text-left transition ${active ? "border-emerald-300/30 bg-emerald-300/[0.08] shadow-[0_10px_35px_rgba(0,0,0,0.16)]" : "border-white/[0.07] bg-[#101917] hover:border-white/15 hover:bg-white/[0.04]"}`}>
                <div className="flex items-center justify-between gap-3">
                  <span className={`text-[9px] font-semibold tracking-[0.18em] ${active ? "text-emerald-200" : "text-white/35"}`}>{meta.eyebrow}</span>
                  <span className={`h-2 w-2 rounded-full ${active ? "bg-emerald-300" : "bg-white/15"}`} />
                </div>
                <h2 className="mt-3 text-lg font-semibold">{meta.name}</h2>
                <p className="mt-1 text-xs leading-5 text-white/40">{meta.description}</p>
              </button>
            );
          })}
        </div>

        <section className="mt-7">
          <div className="flex flex-wrap items-end justify-between gap-3 border-b border-white/[0.07] pb-4">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-emerald-200/65">{channelMeta[channel].eyebrow}</p>
              <h2 className="mt-1 text-xl font-semibold">{channelMeta[channel].name}</h2>
            </div>
            <span className="text-[10px] text-white/30">Career-world coverage · Simulated media</span>
          </div>

          {loading ? (
            <div className="mt-6 rounded-2xl border border-white/[0.07] bg-[#101917] px-5 py-12 text-center text-sm text-white/40">Loading the latest stories…</div>
          ) : error ? (
            <div role="alert" className="mt-6 rounded-2xl border border-rose-300/15 bg-rose-300/[0.04] px-5 py-8 text-sm text-rose-200/80">{error}</div>
          ) : channel === "sky" ? (
            <div className="mt-5 grid gap-4 xl:grid-cols-2">
              {articles.map((article) => (
                <article key={article.id} className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101917]">
                  <div className="border-b border-white/[0.07] px-5 py-4">
                    <div className="flex flex-wrap items-center gap-2 text-[9px] font-semibold uppercase tracking-wider text-sky-200/70">
                      <span>Sky Sports analysis</span><span className="text-white/20">·</span><span>{article.league}</span><span className="text-white/20">·</span><span>GW {article.gameweek}</span>
                    </div>
                    <h3 className="mt-3 text-lg font-semibold leading-7 text-white">{article.title}</h3>
                    <p className="mt-2 text-sm leading-6 text-white/50">{article.content}</p>
                  </div>
                  {article.dialogue.length > 0 && (
                    <div className="space-y-3 p-5">
                      <p className="text-[9px] font-semibold uppercase tracking-[0.18em] text-white/30">The panel</p>
                      {article.dialogue.map((line, index) => (
                        <div key={index} className="border-l-2 border-sky-300/25 pl-3">
                          <p className="text-[11px] font-semibold text-sky-100/80">{line.pundit}</p>
                          <p className="mt-1 text-xs leading-5 text-white/55">{line.text}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </article>
              ))}
              {skyDeskNews.map((item) => (
                <article key={item.id} className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                  <p className="text-[9px] font-semibold uppercase tracking-wider text-sky-200/70">Sky Sports · {item.news_type === "TRANSFERS" ? "Transfer desk" : item.news_type}</p>
                  <h3 className="mt-3 text-lg font-semibold leading-7">{item.title}</h3>
                  <p className="mt-2 text-sm leading-6 text-white/50">{item.content}</p>
                  <p className="mt-4 text-[10px] text-white/30">{item.season}</p>
                </article>
              ))}
              {!articles.length && !skyDeskNews.length && <EmptyFeed message="There are no analysis stories yet. Stories will appear as your football world develops." />}
            </div>
          ) : channel === "talksport" ? (
            <div className="mt-5 grid gap-4 xl:grid-cols-2">
              {articles.map((article, index) => {
                const first = TALKSPORT_PANEL[index % TALKSPORT_PANEL.length];
                const second = TALKSPORT_PANEL[(index + 3) % TALKSPORT_PANEL.length];
                return (
                  <article key={article.id} className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                    <div className="flex flex-wrap items-center gap-2 text-[9px] font-semibold uppercase tracking-wider text-amber-200/75">
                      <span>talkSPORT debate</span><span className="text-white/20">·</span><span>{article.league}</span><span className="text-white/20">·</span><span>GW {article.gameweek}</span>
                    </div>
                    <h3 className="mt-3 text-lg font-semibold leading-7">{article.title}</h3>
                    <p className="mt-3 text-sm leading-6 text-white/55">Right, here is the big talking point: {article.content} Is this a genuine statement of intent, or is there still plenty to prove?</p>
                    <div className="mt-5 rounded-xl border border-amber-200/10 bg-amber-200/[0.035] p-4">
                      <p className="text-[9px] font-semibold uppercase tracking-[0.16em] text-amber-100/55">Around the table</p>
                      <div className="mt-3 space-y-3">
                        <div><p className="text-[11px] font-semibold text-amber-100/85">{first}</p><p className="mt-1 text-xs leading-5 text-white/50">Is this a genuine turning point, or do they need to show they can repeat it next week?</p></div>
                        <div><p className="text-[11px] font-semibold text-amber-100/85">{second}</p><p className="mt-1 text-xs leading-5 text-white/50">The real question is what this says about the manager and the expectations around the club.</p></div>
                      </div>
                    </div>
                  </article>
                );
              })}
              {generalNews.map((item) => (
                <article key={item.id} className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                  <p className="text-[9px] font-semibold uppercase tracking-wider text-amber-200/70">talkSPORT · {item.news_type}</p>
                  <h3 className="mt-3 text-lg font-semibold leading-7">{item.title}</h3>
                  <p className="mt-2 text-sm leading-6 text-white/55">And that is where the debate starts. {item.content}</p>
                  <p className="mt-4 text-[10px] text-white/30">{item.season}</p>
                </article>
              ))}
              {!articles.length && !generalNews.length && <EmptyFeed message="No debates just yet. Match results and season storylines will give the panel plenty to discuss." />}
            </div>
          ) : (
            <div className="mx-auto mt-5 max-w-3xl space-y-3">
              {transferNews.map((item, index) => {
                const journalist = TRANSFER_JOURNALISTS[index % TRANSFER_JOURNALISTS.length];
                return (
                  <article key={item.id} className="rounded-2xl border border-white/[0.08] bg-[#101917] p-5">
                    <div className="flex items-start gap-3">
                      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-sky-300/15 bg-sky-300/[0.08] text-sm font-bold text-sky-100">{journalist.split(" ").map((part) => part[0]).join("").slice(0, 2)}</div>
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <p className="text-xs font-semibold text-white">{journalist}</p>
                          <span className="text-[10px] text-white/30">· Transfer correspondent</span>
                          <span className="ml-auto text-[9px] text-white/25">{formatDate(item.created_at)}</span>
                        </div>
                        <p className="mt-3 text-sm font-semibold leading-6 text-white/90">{item.title}</p>
                        <p className="mt-2 text-sm leading-6 text-white/55">{item.content}</p>
                        <div className="mt-4 flex items-center gap-2 text-[9px] font-semibold uppercase tracking-wider text-sky-200/65"><span>↗</span> Transfer update <span className="text-white/20">·</span> {item.season}</div>
                      </div>
                    </div>
                  </article>
                );
              })}
              {!transferNews.length && <EmptyFeed message="No transfer updates have been generated yet. Negotiations, bids and completed deals will appear here as transfer activity happens in your career world." />}
            </div>
          )}
        </section>
        <p className="mt-10 border-t border-white/[0.06] pt-5 text-[10px] text-white/25">TOUCHLINE · MEDIA COVERAGE IS SIMULATED FROM YOUR CAREER WORLD</p>
      </div>
    </main>
  );
};

const EmptyFeed: React.FC<{ message: string }> = ({ message }) => (
  <div className="rounded-2xl border border-dashed border-white/[0.1] bg-white/[0.015] px-6 py-12 text-center">
    <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-xl border border-white/[0.08] bg-white/[0.035] text-lg text-white/35">▤</div>
    <p className="mx-auto mt-4 max-w-md text-sm leading-6 text-white/45">{message}</p>
  </div>
);

export default ManagerNews;
