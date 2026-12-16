import React, { useState } from "react";
import { GoalHighlight, Match } from "../../store/match";
import GoalSpatialReplay from "./GoalSpatialReplay";
import { mediaUrl } from "../../utils/utils";

interface CardProps {
    highlight: GoalHighlight;
    onReplay?: () => void;
}

const GoalHighlightCard: React.FC<CardProps> = ({ highlight, onReplay }) => {
    return (
        <article className="overflow-hidden rounded-xl border border-violet-300/20 bg-gradient-to-br from-violet-400/[0.12] via-violet-950/30 to-slate-950/70 backdrop-blur-md">
            <div className="flex items-center justify-between gap-3 border-b border-white/10 px-4 py-3">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-violet-200">Goal · {Math.floor(highlight.minute)}'</p>
                    <p className="mt-0.5 text-sm font-semibold text-white">{highlight.scorer?.club}</p>
                </div>
                <span className="rounded-full bg-violet-300/10 px-3 py-1 text-[10px] font-bold text-violet-100">GOAL</span>
            </div>

            <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-3 p-4">
                <div className="flex min-w-0 items-center gap-2">
                    {highlight.scorer?.image ? (
                        <img src={mediaUrl.concat(highlight.scorer.image)} alt="" className="h-12 w-10 rounded-md bg-black/30 object-cover" />
                    ) : <div className="h-12 w-10 rounded-md bg-white/10" />}
                    <div className="min-w-0">
                        <p className="text-[9px] uppercase tracking-wide text-slate-400">Scorer</p>
                        <p className="truncate text-xs font-bold text-white">{highlight.scorer?.full_name || "Unknown scorer"}</p>
                        <p className="text-[10px] text-slate-400">{highlight.scorer?.position || ""}</p>
                    </div>
                </div>
                <div className="text-center text-xl font-black text-violet-200">⚽</div>
                <div className="flex min-w-0 items-center justify-end gap-2 text-right">
                    <div className="min-w-0">
                        <p className="text-[9px] uppercase tracking-wide text-slate-400">Assist</p>
                        <p className="truncate text-xs font-bold text-white">{highlight.assist?.full_name || "Unassisted"}</p>
                        <p className="text-[10px] text-slate-400">{highlight.assist?.position || ""}</p>
                    </div>
                    {highlight.assist?.image ? (
                        <img src={mediaUrl.concat(highlight.assist.image)} alt="" className="h-12 w-10 rounded-md bg-black/30 object-cover" />
                    ) : <div className="h-12 w-10 rounded-md bg-white/10" />}
                </div>
            </div>

            {onReplay && (
                <div className="px-4 pt-3">
                    <button type="button" onClick={onReplay} className="w-full rounded-lg bg-violet-300/15 px-4 py-2 text-xs font-bold text-violet-100 ring-1 ring-inset ring-violet-200/20 transition hover:bg-violet-300/25">
                        Watch pitch replay
                    </button>
                </div>
            )}

        </article>
    );
};

const GoalHighlights: React.FC<{ highlights: GoalHighlight[]; match?: Match }> = ({ highlights, match }) => {
    const [selectedHighlight, setSelectedHighlight] = useState<GoalHighlight | null>(null);

    return (
        <>
            <div className="space-y-3 px-3 pb-3">
                <div className="flex items-center justify-between">
                    <h3 className="text-xs font-bold uppercase tracking-[0.18em] text-slate-200">Match highlights</h3>
                    <span className="text-[10px] text-slate-500">{highlights.length} goal{highlights.length === 1 ? "" : "s"}</span>
                </div>
                {highlights.length ? (
                    highlights.map((highlight, index) => (
                        <GoalHighlightCard
                            key={String(highlight.minute) + "-" + String(highlight.scorer?.id || index)}
                            highlight={highlight}
                            onReplay={() => setSelectedHighlight(highlight)}
                        />
                    ))
                ) : (
                    <div className="rounded-xl border border-white/10 bg-white/[0.03] p-5 text-center">
                        <p className="text-sm font-semibold text-white">No goal highlights</p>
                        <p className="mt-1 text-xs text-slate-400">Goal build-ups will appear here after the match.</p>
                    </div>
                )}
            </div>
            {selectedHighlight && (
                <GoalHighlightModal
                    highlight={selectedHighlight}
                    match={match}
                    onClose={() => setSelectedHighlight(null)}
                />
            )}
        </>
    );
};

export const GoalHighlightModal: React.FC<{
    highlight: GoalHighlight;
    match?: Match;
    onClose: () => void;
}> = ({ highlight, match, onClose }) => (
    <div className="fixed inset-0 z-[200] flex items-center justify-center overflow-y-auto bg-black/85 p-3 backdrop-blur-sm">
        <section role="dialog" aria-modal="true" aria-label="Goal spatial replay" className="my-auto max-h-[92vh] w-full max-w-3xl overflow-y-auto rounded-2xl border border-violet-300/25 bg-violet-950/40 backdrop-blur-xl p-3 text-white shadow-2xl sm:p-4">
            <div className="mb-4 flex items-center justify-between gap-3">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-emerald-300">Goal replay · {Math.floor(highlight.minute)}'</p>
                    <h2 className="mt-1 text-lg font-bold">{highlight.scorer?.full_name} scores</h2>
                    <p className="text-xs text-slate-400">{highlight.assist?.full_name ? "Assisted by " + highlight.assist.full_name : "Unassisted"}</p>
                </div>
                <button type="button" onClick={onClose} className="rounded-full border border-white/15 px-4 py-2 text-xs font-semibold text-slate-200 transition hover:bg-white/10">Continue match</button>
            </div>
            <GoalSpatialReplay match={match} highlight={highlight} />
            <div className="mt-4">
                <GoalHighlightCard highlight={highlight} />
            </div>
            <button type="button" onClick={onClose} className="mt-4 w-full rounded-lg bg-violet-300/15 px-4 py-2.5 text-sm font-bold text-violet-100 ring-1 ring-inset ring-violet-200/20 transition hover:bg-violet-300/25">Continue match</button>
        </section>
    </div>
);

export default GoalHighlights;
