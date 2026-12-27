import React, { useEffect, useMemo, useState } from "react";
import {
  CareerPlayer,
  CareerStart,
  CareerTacticsDraft,
  CareerTacticsSlot,
  fetchCareerSquad,
  fetchCareerTactics,
  fetchCareerCalendar,
  saveCareerTactics,
} from "../../api/manager";
import { serverUrl } from "../../utils/utils";

interface Props { career: CareerStart; onBack: () => void; }
interface PitchSlot extends CareerTacticsSlot { x: number; y: number; }

const formations: Record<string, Array<Omit<PitchSlot, "player_id" | "role">>> = {
  "4-3-3": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LB", label: "LB", position: "LB", x: 15, y: 73 },
    { key: "LCB", label: "LCB", position: "LCB", x: 39, y: 77 },
    { key: "RCB", label: "RCB", position: "RCB", x: 61, y: 77 },
    { key: "RB", label: "RB", position: "RB", x: 85, y: 73 },
    { key: "LCM", label: "LCM", position: "LCM", x: 30, y: 52 },
    { key: "CM", label: "CM", position: "CM", x: 50, y: 57 },
    { key: "RCM", label: "RCM", position: "RCM", x: 70, y: 52 },
    { key: "LW", label: "LW", position: "LW", x: 18, y: 27 },
    { key: "ST", label: "ST", position: "ST", x: 50, y: 20 },
    { key: "RW", label: "RW", position: "RW", x: 82, y: 27 },
  ],
  "4-2-3-1": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LB", label: "LB", position: "LB", x: 15, y: 73 },
    { key: "LCB", label: "LCB", position: "LCB", x: 39, y: 77 },
    { key: "RCB", label: "RCB", position: "RCB", x: 61, y: 77 },
    { key: "RB", label: "RB", position: "RB", x: 85, y: 73 },
    { key: "LCDM", label: "LCDM", position: "LCDM", x: 35, y: 59 },
    { key: "RCDM", label: "RCDM", position: "RCDM", x: 65, y: 59 },
    { key: "LW", label: "LW", position: "LW", x: 20, y: 37 },
    { key: "CAM", label: "CAM", position: "CAM", x: 50, y: 42 },
    { key: "RW", label: "RW", position: "RW", x: 80, y: 37 },
    { key: "ST", label: "ST", position: "ST", x: 50, y: 19 },
  ],
  "4-2-2-2": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LB", label: "LB", position: "LB", x: 15, y: 73 },
    { key: "LCB", label: "LCB", position: "LCB", x: 39, y: 77 },
    { key: "RCB", label: "RCB", position: "RCB", x: 61, y: 77 },
    { key: "RB", label: "RB", position: "RB", x: 85, y: 73 },
    { key: "LCDM", label: "LCDM", position: "LCDM", x: 35, y: 59 },
    { key: "RCDM", label: "RCDM", position: "RCDM", x: 65, y: 59 },
    { key: "LAM", label: "LAM", position: "LAM", x: 32, y: 38 },
    { key: "RAM", label: "RAM", position: "RAM", x: 68, y: 38 },
    { key: "LS", label: "LS", position: "LS", x: 39, y: 19 },
    { key: "RS", label: "RS", position: "RS", x: 61, y: 19 },
  ],
  "4-1-2-1-2": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LB", label: "LB", position: "LB", x: 15, y: 73 },
    { key: "LCB", label: "LCB", position: "LCB", x: 39, y: 77 },
    { key: "RCB", label: "RCB", position: "RCB", x: 61, y: 77 },
    { key: "RB", label: "RB", position: "RB", x: 85, y: 73 },
    { key: "CDM", label: "CDM", position: "CDM", x: 50, y: 62 },
    { key: "LCM", label: "LCM", position: "LCM", x: 34, y: 49 },
    { key: "RCM", label: "RCM", position: "RCM", x: 66, y: 49 },
    { key: "CAM", label: "CAM", position: "CAM", x: 50, y: 34 },
    { key: "LS", label: "LS", position: "LS", x: 39, y: 19 },
    { key: "RS", label: "RS", position: "RS", x: 61, y: 19 },
  ],
  "4-4-2": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LB", label: "LB", position: "LB", x: 15, y: 73 },
    { key: "LCB", label: "LCB", position: "LCB", x: 39, y: 77 },
    { key: "RCB", label: "RCB", position: "RCB", x: 61, y: 77 },
    { key: "RB", label: "RB", position: "RB", x: 85, y: 73 },
    { key: "LM", label: "LM", position: "LM", x: 15, y: 51 },
    { key: "LCM", label: "LCM", position: "LCM", x: 39, y: 55 },
    { key: "RCM", label: "RCM", position: "RCM", x: 61, y: 55 },
    { key: "RM", label: "RM", position: "RM", x: 85, y: 51 },
    { key: "LS", label: "LS", position: "LS", x: 39, y: 25 },
    { key: "RS", label: "RS", position: "RS", x: 61, y: 25 },
  ],
  "3-2-4-1": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LCB", label: "LCB", position: "LCB", x: 24, y: 77 },
    { key: "CB", label: "CB", position: "CB", x: 50, y: 80 },
    { key: "RCB", label: "RCB", position: "RCB", x: 76, y: 77 },
    { key: "LCDM", label: "LCDM", position: "LCDM", x: 38, y: 60 },
    { key: "RCDM", label: "RCDM", position: "RCDM", x: 62, y: 60 },
    { key: "LW", label: "LW", position: "LW", x: 12, y: 37 },
    { key: "LAM", label: "LAM", position: "LAM", x: 36, y: 36 },
    { key: "RAM", label: "RAM", position: "RAM", x: 64, y: 36 },
    { key: "RW", label: "RW", position: "RW", x: 88, y: 37 },
    { key: "ST", label: "ST", position: "ST", x: 50, y: 18 },
  ],
  "3-5-2": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LCB", label: "LCB", position: "LCB", x: 24, y: 77 },
    { key: "CB", label: "CB", position: "CB", x: 50, y: 80 },
    { key: "RCB", label: "RCB", position: "RCB", x: 76, y: 77 },
    { key: "LWB", label: "LWB", position: "LWB", x: 10, y: 53 },
    { key: "LCM", label: "LCM", position: "LCM", x: 34, y: 56 },
    { key: "CM", label: "CM", position: "CM", x: 50, y: 49 },
    { key: "RCM", label: "RCM", position: "RCM", x: 66, y: 56 },
    { key: "RWB", label: "RWB", position: "RWB", x: 90, y: 53 },
    { key: "LS", label: "LS", position: "LS", x: 39, y: 23 },
    { key: "RS", label: "RS", position: "RS", x: 61, y: 23 },
  ],
  "3-4-3": [
    { key: "GK", label: "GK", position: "GK", x: 50, y: 90 },
    { key: "LCB", label: "LCB", position: "LCB", x: 24, y: 77 },
    { key: "CB", label: "CB", position: "CB", x: 50, y: 80 },
    { key: "RCB", label: "RCB", position: "RCB", x: 76, y: 77 },
    { key: "LM", label: "LM", position: "LM", x: 13, y: 53 },
    { key: "LCM", label: "LCM", position: "LCM", x: 38, y: 57 },
    { key: "RCM", label: "RCM", position: "RCM", x: 62, y: 57 },
    { key: "RM", label: "RM", position: "RM", x: 87, y: 53 },
    { key: "LW", label: "LW", position: "LW", x: 19, y: 26 },
    { key: "ST", label: "ST", position: "ST", x: 50, y: 19 },
    { key: "RW", label: "RW", position: "RW", x: 81, y: 26 },
  ],
};

const roles = [
  { value: "none", label: "Standard role" },
  { value: "ball_playing_defender", label: "Ball-playing defender" },
  { value: "no_nonsense_centre_back", label: "No-nonsense defender" },
  { value: "deep_lying_playmaker", label: "Deep-lying playmaker" },
  { value: "box_to_box_midfielder", label: "Box-to-box midfielder" },
  { value: "inside_forward", label: "Inside forward" },
  { value: "target_forward", label: "Target forward" },
  { value: "sweeper_keeper", label: "Sweeper keeper" },
  { value: "attacking_fullback", label: "Attacking fullback" },
  { value: "underlapping_fullback", label: "Underlapping fullback" },
  { value: "inverted_fullback", label: "Inverted fullback" },
  { value: "defensive_fullback", label: "Defensive fullback" },
];
const legacyRoleValues: Record<string, string> = {
  "Standard role": "none", "Balanced": "none",
  "Ball-playing defender": "ball_playing_defender", "Ball Playing": "ball_playing_defender",
  "No-nonsense defender": "no_nonsense_centre_back", "Defend": "no_nonsense_centre_back",
  "Deep-lying playmaker": "deep_lying_playmaker", "Deep Lying Playmaker": "deep_lying_playmaker",
  "Box-to-box midfielder": "box_to_box_midfielder", "Box to Box": "box_to_box_midfielder",
  "Inside forward": "inside_forward", "Inside Forward": "inside_forward",
  "Target forward": "target_forward", "Target Forward": "target_forward",
  "Sweeper keeper": "sweeper_keeper", "Sweeper Keeper": "sweeper_keeper",
  "Attacking fullback": "attacking_fullback", "Wing Back": "attacking_fullback",
  "Underlapping fullback": "underlapping_fullback",
  "Inverted fullback": "inverted_fullback", "Holding": "inverted_fullback",
  "Defensive fullback": "defensive_fullback", "Stay Back": "defensive_fullback",
};
const defaults = {
  identity: "balanced",
  in_possession: { passing_directness: "mixed", tempo: "standard", attacking_width: "balanced", build_up: "mixed", chance_creation: "mixed", wide_support: "balanced" },
  out_of_possession: { pressing_intensity: "standard", defensive_line: "standard", defensive_width: "balanced", pressing_trigger: "standard", marking: "zonal", defensive_compactness: "standard", offside_trap: false, block: "mid" },
  transitions: { after_possession_lost: "regroup", after_possession_won: "hold_shape", goalkeeper_distribution: "mixed" },
  set_pieces: { corner_taker_id: null as number | null },
};
const imageUrl = (path: string) => path ? (path.startsWith("http") ? path : `${serverUrl}${path}`) : "";
const compatiblePositions: Record<string, string[]> = {
  CB: ["CB", "LCB", "RCB"], LCB: ["LCB", "CB"], RCB: ["RCB", "CB"],
  LB: ["LB", "LWB"], RB: ["RB", "RWB"], LWB: ["LWB", "LB"], RWB: ["RWB", "RB"],
  LCM: ["LCM", "CM", "CAM"], RCM: ["RCM", "CM", "CDM"],
  CM: ["CM", "LCM", "RCM", "CAM", "CDM"], CAM: ["CAM", "LAM", "RAM", "CM"],
  LCDM: ["LCDM", "CDM", "CM", "CB"], RCDM: ["RCDM", "CDM", "CM", "CB"],
  CDM: ["CDM", "CM", "CB"], LAM: ["LAM", "CAM", "LW", "LM"], RAM: ["RAM", "CAM", "RW", "RM"],
  LM: ["LM", "LW", "CM"], RM: ["RM", "RW", "CM"], LW: ["LW", "LM", "CAM"], RW: ["RW", "RM", "CAM"],
  ST: ["ST", "LS", "RS", "LW", "RW", "CAM"], LS: ["LS", "ST", "LW", "CAM"], RS: ["RS", "ST", "RW", "CAM"],
  GK: ["GK"],
};

const buildSlots = (formation: string, saved: CareerTacticsSlot[] = []): PitchSlot[] =>
  formations[formation].map((slot) => {
    const existing = saved.find((item) => item.key === slot.key);
    return { ...slot, player_id: existing?.player_id ?? null, role: legacyRoleValues[existing?.role || ""] || existing?.role || "none", instructions: existing?.instructions || { pressing: "standard", attacking_movement: "balanced", defensive_duty: "balanced" } };
  });

const ManagerTactics: React.FC<Props> = ({ career, onBack }) => {
  const [players, setPlayers] = useState<CareerPlayer[]>([]);
  const [careerDate, setCareerDate] = useState("");
  const [formation, setFormation] = useState("4-3-3");
  const [slotKey, setSlotKey] = useState<"A" | "B">("A");
  const [savedSlots, setSavedSlots] = useState<Record<string, any>>({});
  const [slots, setSlots] = useState<PitchSlot[]>(() => buildSlots("4-3-3"));
  const [substitutes, setSubstitutes] = useState<number[]>([]);
  const [tactics, setTactics] = useState(defaults);
  const [selectedSlot, setSelectedSlot] = useState<string | null>("GK");
  const [playerCardId, setPlayerCardId] = useState<number | null>(null);
  const [instructionTab, setInstructionTab] = useState<"identity" | "possession" | "defending" | "transitions">("identity");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([fetchCareerSquad(career.career_id), fetchCareerTactics(career.career_id), fetchCareerCalendar(career.career_id)])
      .then(([squad, saved, calendar]) => {
        if (!active) return;
        setPlayers(squad);
        setCareerDate(calendar.current_date || "");
        const nextSlot = saved.slot_key === "B" ? "B" : "A";
        const initialSlots = saved.slots || {};
        setSavedSlots(initialSlots);
        setSlotKey(nextSlot);
        const activeDraft = initialSlots[nextSlot] || saved;
        const nextFormation = formations[activeDraft.formation] ? activeDraft.formation : "4-3-3";
        setFormation(nextFormation);
        setSlots(buildSlots(nextFormation, activeDraft.starting_xi || []));
        setSubstitutes(activeDraft.substitutes || []);
        const savedTactics: any = activeDraft.tactics || {};
        if (savedTactics.in_possession || savedTactics.out_of_possession || savedTactics.transitions) {
          setTactics({
            ...defaults,
            ...savedTactics,
            in_possession: { ...defaults.in_possession, ...(savedTactics.in_possession || {}) },
            out_of_possession: { ...defaults.out_of_possession, ...(savedTactics.out_of_possession || {}) },
            transitions: { ...defaults.transitions, ...(savedTactics.transitions || {}) },
          });
        } else {
          setTactics({
            ...defaults,
            identity: ({ "Very Defensive": "park_the_bus", Defensive: "park_the_bus", Balanced: "balanced", Positive: "possession", Attacking: "gegenpress" } as Record<string, string>)[savedTactics.mentality || "Balanced"] || "balanced",
            in_possession: { ...defaults.in_possession, build_up: ({ Direct: "long_kick", Mixed: "mixed", "Short Passing": "play_out" } as Record<string, string>)[savedTactics.build_up || "Mixed"] || "mixed", passing_directness: ({ Direct: "direct", Mixed: "mixed", "Short Passing": "short" } as Record<string, string>)[savedTactics.build_up || "Mixed"] || "mixed" },
            out_of_possession: { ...defaults.out_of_possession, defensive_line: ({ Deep: "deep", Standard: "standard", High: "high" } as Record<string, string>)[savedTactics.defensive_line || "Standard"] || "standard", pressing_intensity: ({ Low: "low", Medium: "standard", High: "high" } as Record<string, string>)[savedTactics.pressing || "Medium"] || "standard" },
          });
        }
      })
      .catch((reason: Error) => { if (active) setError(reason.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [career.career_id]);

  const assigned = useMemo(() => new Set([
    ...slots.flatMap((slot) => slot.player_id === null ? [] : [slot.player_id]),
    ...substitutes,
  ]), [slots, substitutes]);
  const available = players.filter((player) => !assigned.has(player.id));
  const startersCount = slots.filter((slot) => slot.player_id !== null).length;
  const selected = slots.find((slot) => slot.key === selectedSlot) || null;
  const selectedPlayer = selected?.player_id ? players.find((player) => player.id === selected.player_id) : null;
  const cardPlayer = playerCardId === null ? null : players.find((player) => player.id === playerCardId) || null;
  const formTone = (rating: number) => rating >= 7 ? "text-emerald-300 bg-emerald-300/10 border-emerald-300/20" : rating >= 6 ? "text-amber-200 bg-amber-300/10 border-amber-300/20" : "text-rose-300 bg-rose-300/10 border-rose-300/20";
  const staminaTone = (value: number) => value >= 7 ? "bg-emerald-400" : value >= 4 ? "bg-amber-300" : "bg-rose-400";
  const staminaBar = (player: CareerPlayer) => <div className="mt-2"><div className="mb-1 flex justify-between text-[9px] text-white/40"><span>Stamina</span><span>{Number(player.attributes.stamina ?? player.fitness).toFixed(1)}/10</span></div><div className="h-1.5 overflow-hidden rounded-full bg-white/10"><div className={`h-full rounded-full ${staminaTone(player.attributes.stamina ?? player.fitness)}`} style={{ width: `${Math.max(0, Math.min(10, player.attributes.stamina ?? player.fitness)) * 10}%` }} /></div></div>;

  const warnings = slots.flatMap((slot) => {
    if (!slot.player_id) return [];
    const player = players.find((item) => item.id === slot.player_id);
    if (!player) return [];
    const eligible = [player.position, ...player.alternate_positions];
    return (compatiblePositions[slot.position] || [slot.position]).some((position) => eligible.includes(position)) ? [] : [`${player.name} is out of position at ${slot.label}.`];
  });

  const changeFormation = (next: string) => {
    setFormation(next);
    setSlots(buildSlots(next, slots));
    setSelectedSlot(null);
    setNotice("");
  };

  const assignPlayer = (player: CareerPlayer) => {
    if (!selectedSlot) return;
    setSlots((current) => current.map((slot) => slot.key === selectedSlot ? { ...slot, player_id: player.id } : slot));
    setSubstitutes((current) => current.filter((id) => id !== player.id));
    setNotice("");
  };

  const addSubstitute = (player: CareerPlayer) => {
    if (substitutes.length >= 7) return;
    setSubstitutes((current) => current.includes(player.id) ? current : [...current, player.id]);
    setNotice("");
  };

  const removeSubstitute = (id: number) => setSubstitutes((current) => current.filter((playerId) => playerId !== id));
  const promoteSubstitute = (id: number) => {
    if (!selectedSlot) {
      setNotice("Select a pitch position first.");
      return;
    }
    const outgoing = slots.find((slot) => slot.key === selectedSlot)?.player_id ?? null;
    if (outgoing !== null && !substitutes.includes(outgoing) && substitutes.length >= 7) {
      setNotice("Your bench is full. Remove a substitute before making this change.");
      return;
    }
    setSlots((current) => current.map((slot) => slot.key === selectedSlot ? { ...slot, player_id: id } : slot));
    setSubstitutes((current) => [...current.filter((playerId) => playerId !== id), ...(outgoing !== null && outgoing !== id ? [outgoing] : [])].slice(0, 7));
    setPlayerCardId(id);
    setNotice("");
  };
  const clearSelectedSlot = () => {
    if (!selectedSlot) return;
    setSlots((current) => current.map((slot) => slot.key === selectedSlot ? { ...slot, player_id: null } : slot));
  };

  const updateRole = (role: string) => {
    if (!selectedSlot) return;
    setSlots((current) => current.map((slot) => slot.key === selectedSlot ? { ...slot, role } : slot));
  };

  const saveDraft = async () => {
    setSaving(true);
    setError("");
    setNotice("");
    const payload: CareerTacticsDraft = {
      slot_key: slotKey,
      formation,
      starting_xi: slots.map(({ x, y, ...slot }) => slot),
      substitutes,
      tactics,
    };
    try {
      const response = await saveCareerTactics(career.career_id, payload, slotKey);
      setSavedSlots(response.slots || { ...savedSlots, [slotKey]: payload });
      setNotice("Tactical slot " + slotKey + " has been saved.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to save your draft.");
    } finally {
      setSaving(false);
    }
  };

  const switchSlot = async (nextSlot: "A" | "B") => {
    if (nextSlot === slotKey || saving) return;
    setSaving(true);
    setError("");
    setNotice("");
    const currentDraft: CareerTacticsDraft = {
      formation,
      starting_xi: slots.map(({ x, y, ...slot }) => slot),
      substitutes,
      tactics,
    };
    try {
      const savedResponse = await saveCareerTactics(career.career_id, currentDraft, slotKey);
      const nextDraft = savedResponse.slots?.[nextSlot] || savedSlots[nextSlot] || {
        formation: "4-3-3",
        starting_xi: [],
        substitutes: [],
        tactics: defaults,
      };
      // Persist the newly selected slot too, so the next pre-match setup uses it
      // even if the manager leaves the tactics screen without making another edit.
      const switchedResponse = await saveCareerTactics(career.career_id, nextDraft, nextSlot);
      setSavedSlots(switchedResponse.slots || { ...savedResponse.slots, [nextSlot]: nextDraft });
      setSlotKey(nextSlot);
      const nextFormation = formations[nextDraft.formation] ? nextDraft.formation : "4-3-3";
      setFormation(nextFormation);
      setSlots(buildSlots(nextFormation, nextDraft.starting_xi || []));
      setSubstitutes(nextDraft.substitutes || []);
      const nextTactics: any = nextDraft.tactics || defaults;
      setTactics({ ...defaults, ...nextTactics, in_possession: { ...defaults.in_possession, ...(nextTactics.in_possession || {}) }, out_of_possession: { ...defaults.out_of_possession, ...(nextTactics.out_of_possession || {}) }, transitions: { ...defaults.transitions, ...(nextTactics.transitions || {}) } });
      setSelectedSlot("GK");
      setPlayerCardId(null);
      setNotice("Switched to tactical slot " + nextSlot + ".");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to switch tactical slot.");
    } finally {
      setSaving(false);
    }
  };
  const changeTactic = (section: "in_possession" | "out_of_possession" | "transitions", key: string, value: string | boolean) => setTactics((current: any) => ({ ...current, [section]: { ...current[section], [key]: value } }));
  const changeIdentity = (value: string) => setTactics((current) => ({ ...current, identity: value }));
  const updatePlayerInstruction = (key: string, field: string, value: string) => setSlots((current: any) => current.map((slot: any) => slot.key === key ? { ...slot, instructions: { ...(slot.instructions || {}), [field]: value } } : slot));

  return (
    <main className="min-h-screen bg-[#080d0c] px-4 py-6 text-white sm:px-7 lg:px-10">
      <div className="mx-auto max-w-[1550px]">
        <button type="button" onClick={onBack} className="mb-6 text-xs text-white/45 transition hover:text-white">← Back to club headquarters</button>
        <header className="flex flex-wrap items-end justify-between gap-4 border-b border-white/[0.07] pb-6">
          <div><p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-200/75">Tactical room · Saved game plans</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">Build your first team</h1><p className="mt-2 text-sm text-white/40">{career.club_name} · {careerDate ? `Season date: ${new Date(`${careerDate}T12:00:00`).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" })} · ` : ""}Slot {slotKey} is your saved pre-match plan. Live-match changes stay separate.</p></div>
          <div className="flex flex-wrap items-center gap-2"><div className="flex rounded-lg border border-white/10 bg-white/[0.03] p-1"><button type="button" onClick={() => switchSlot("A")} disabled={saving || loading} className={`rounded-md px-3 py-2 text-xs font-semibold transition ${slotKey === "A" ? "bg-emerald-300 text-[#07110d]" : "text-white/55 hover:text-white"}`}>Slot A</button><button type="button" onClick={() => switchSlot("B")} disabled={saving || loading} className={`rounded-md px-3 py-2 text-xs font-semibold transition ${slotKey === "B" ? "bg-emerald-300 text-[#07110d]" : "text-white/55 hover:text-white"}`}>Slot B</button></div><span className="rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2 text-xs text-white/55">{startersCount}/11 starters</span><span className="rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2 text-xs text-white/55">{substitutes.length}/7 substitutes</span><button type="button" onClick={saveDraft} disabled={saving || loading} className="rounded-lg bg-emerald-300 px-5 py-2.5 text-xs font-semibold text-[#07110d] transition hover:bg-emerald-200 disabled:opacity-50">{saving ? "Saving…" : "Save draft"}</button></div>
        </header>

        {loading ? <p className="py-16 text-sm text-white/45">Loading your squad and tactical draft…</p> : (
          <div className="mt-6 grid items-start gap-6 xl:grid-cols-[minmax(480px,1.1fr)_minmax(380px,0.9fr)]">
            <section className="min-w-0">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
                <div><h2 className="text-sm font-semibold">Formation & positions</h2><p className="mt-1 text-[11px] text-white/35">Select a position, then choose a squad player. Use Start beside a substitute to bring them straight into the selected position.</p></div>
                <select value={formation} onChange={(event) => changeFormation(event.target.value)} className="rounded-lg border border-white/10 bg-[#111b18] px-3 py-2 text-xs text-white outline-none focus:border-emerald-300/50">{Object.keys(formations).map((item) => <option key={item} value={item}>{item}</option>)}</select>
              </div>

              <div className="relative mx-auto aspect-[0.88] w-full max-w-[480px] overflow-hidden rounded-2xl border border-emerald-200/20 bg-[#123b2d] p-3 shadow-[0_20px_70px_rgba(0,0,0,0.25)]">
                <div className="absolute inset-3 rounded-xl border border-white/35" />
                <div className="absolute inset-x-3 top-1/2 border-t border-white/30" />
                <div className="absolute left-1/2 top-1/2 h-[18%] aspect-square -translate-x-1/2 -translate-y-1/2 rounded-full border border-white/30" />
                <div className="absolute left-1/2 top-3 h-[14%] w-[48%] -translate-x-1/2 border-x border-b border-white/30" />
                <div className="absolute bottom-3 left-1/2 h-[14%] w-[48%] -translate-x-1/2 border-x border-t border-white/30" />
                <div className="absolute left-1/2 top-3 h-[5%] w-[20%] -translate-x-1/2 border-x border-b border-white/30" />
                <div className="absolute bottom-3 left-1/2 h-[5%] w-[20%] -translate-x-1/2 border-x border-t border-white/30" />
                <div className="absolute inset-3 opacity-[0.08]" style={{ backgroundImage: "repeating-linear-gradient(90deg,transparent,transparent 12.5%,rgba(255,255,255,.5) 12.5%,rgba(255,255,255,.5) 25%)" }} />
                {slots.map((slot) => {
                  const player = players.find((item) => item.id === slot.player_id);
                  const active = selectedSlot === slot.key;
                  return <button key={slot.key} type="button" onClick={() => { setSelectedSlot(slot.key); if (player) setPlayerCardId(player.id); }} style={{ left: `${slot.x}%`, top: `${slot.y}%` }} className={`absolute z-10 flex w-[76px] -translate-x-1/2 -translate-y-1/2 flex-col items-center rounded-xl px-1 py-1.5 text-center transition sm:w-[88px] ${active ? "bg-emerald-200/20 ring-2 ring-emerald-200" : "bg-black/25 hover:bg-black/45"}`}>
                    <span className={`flex h-8 w-8 items-center justify-center overflow-hidden rounded-full border text-[10px] font-bold sm:h-9 sm:w-9 ${player ? "border-emerald-100/70 bg-[#0c241b]" : "border-dashed border-white/50 bg-black/20"}`}>{player && imageUrl(player.image) ? <img src={imageUrl(player.image)} alt="" className="h-full w-full object-cover" /> : player ? player.name.slice(0,1) : "+"}</span>
                    <span className="mt-1 max-w-full truncate text-[9px] font-semibold text-white sm:text-[10px]">{player ? player.name.split(" ").slice(-1)[0] : slot.label}</span>
                    <span className="text-[8px] text-emerald-100/70">{slot.label}{player ? ` · ${player.overall.toFixed(1)}` : ""}</span>
                  </button>;
                })}
                <span className="absolute bottom-5 left-1/2 -translate-x-1/2 text-[8px] font-semibold tracking-[0.25em] text-white/20">TOUCHLINE</span>
              </div>

              {selected && <div className="mt-4 rounded-xl border border-emerald-300/15 bg-emerald-300/[0.045] p-4">
                <div className="flex flex-wrap items-center justify-between gap-3"><div><p className="text-[9px] uppercase tracking-[0.18em] text-emerald-200/65">Selected position</p><h3 className="mt-1 text-sm font-semibold">{selected.label} <span className="ml-1 text-xs font-normal text-white/40">· Preferred {selected.position}</span></h3></div>{selectedPlayer && <button type="button" onClick={clearSelectedSlot} className="text-[10px] text-rose-200/70 hover:text-rose-100">Remove player</button>}</div>
                <div className="mt-3 grid gap-3 sm:grid-cols-2">
                  <TacticSelect label="Player role" value={selected.role} options={roles.map((role) => role.value)} onChange={updateRole} />
                  <TacticSelect label="Individual pressing" value={selected.instructions?.pressing || "standard"} options={["standard","press_more","hold_position"]} onChange={(value) => updatePlayerInstruction(selected.key,"pressing",value)} />
                  <TacticSelect label="Attacking movement" value={selected.instructions?.attacking_movement || "balanced"} options={["balanced","stay_wide","cut_inside","get_forward","roam","drop_deeper"]} onChange={(value) => updatePlayerInstruction(selected.key,"attacking_movement",value)} />
                  <TacticSelect label="Defensive duty" value={selected.instructions?.defensive_duty || "balanced"} options={["balanced","stay_back","join_attack","mark_tighter"]} onChange={(value) => updatePlayerInstruction(selected.key,"defensive_duty",value)} />
                </div>
                {selectedPlayer && <p className="mt-2 text-[10px] text-white/40">Selected: {selectedPlayer.name} · {selectedPlayer.position} · {selectedPlayer.overall.toFixed(1)} overall</p>}
              </div>}
            </section>

            <section className="space-y-5">
              <div className="rounded-2xl border border-white/[0.08] bg-white/[0.025] p-5">
                <div className="flex items-center justify-between"><div><h2 className="text-sm font-semibold">Squad selection</h2><p className="mt-1 text-[11px] text-white/35">{selectedSlot ? `Choose a player for ${selected?.label || selectedSlot}` : "Select a position on the pitch first."}</p></div><span className="text-[10px] text-white/35">{available.length} available</span></div>
                <div className="mt-4 max-h-[360px] space-y-1.5 overflow-y-auto pr-1">
                  {available.map((player) => <div key={player.id} className="flex items-center gap-3 rounded-xl border border-white/[0.05] bg-black/15 p-2.5">
                    <div className="h-9 w-9 shrink-0 overflow-hidden rounded-lg bg-white/10">{imageUrl(player.image) ? <img src={imageUrl(player.image)} alt="" className="h-full w-full object-cover" /> : <div className="flex h-full items-center justify-center text-xs text-emerald-200">{player.name.slice(0,1)}</div>}</div>
                    <button type="button" onClick={() => assignPlayer(player)} disabled={!selectedSlot} className="min-w-0 flex-1 text-left disabled:cursor-not-allowed disabled:opacity-45"><p className="truncate text-xs font-medium">{player.name}</p><p className="mt-1 text-[10px] text-white/35">{player.position} · Age {player.age} · {player.overall.toFixed(1)} OVR</p></button>
                    <button type="button" onClick={() => addSubstitute(player)} disabled={substitutes.length >= 7} className="rounded-lg border border-white/10 px-2.5 py-1.5 text-[9px] text-white/55 transition hover:border-emerald-300/30 hover:text-emerald-100 disabled:opacity-30">Bench</button>
                  </div>)}
                  {available.length === 0 && <p className="py-6 text-center text-xs text-white/35">Every player is already selected.</p>}
                </div>
              </div>

              <div className="rounded-2xl border border-white/[0.08] bg-white/[0.025] p-5">
                <div className="flex items-center justify-between"><div><h2 className="text-sm font-semibold">Substitutes</h2><p className="mt-1 text-[11px] text-white/35">Choose up to seven players for the bench.</p></div><span className="text-xs text-white/45">{substitutes.length}/7</span></div>
                <div className="mt-3 grid gap-2 sm:grid-cols-2">{substitutes.map((id) => { const player = players.find((item) => item.id === id); return player ? <div key={id} className="rounded-xl border border-white/[0.07] bg-black/20 p-3"><div className="flex items-center gap-2"><button type="button" onClick={() => setPlayerCardId(player.id)} className="flex min-w-0 flex-1 items-center gap-2 text-left"><span className="h-9 w-9 shrink-0 overflow-hidden rounded-lg bg-white/10">{imageUrl(player.image) ? <img src={imageUrl(player.image)} alt="" className="h-full w-full object-cover" /> : <span className="flex h-full items-center justify-center text-xs text-emerald-200">{player.name.slice(0,1)}</span>}</span><span className="min-w-0"><span className="block truncate text-xs font-medium text-white">{player.name}</span><span className="mt-0.5 block text-[10px] text-white/40">{player.position} · {player.overall.toFixed(1)} OVR</span></span></button><div className="flex items-center gap-1"><button type="button" onClick={() => promoteSubstitute(id)} disabled={!selectedSlot} className="rounded-md border border-emerald-300/20 px-2 py-1 text-[9px] text-emerald-100/80 hover:bg-emerald-300/10 disabled:opacity-30">Start</button><button type="button" onClick={() => removeSubstitute(id)} aria-label={`Remove ${player.name} from bench`} className="rounded-md px-2 py-1 text-white/35 hover:bg-rose-300/10 hover:text-rose-200">×</button></div></div><div className="mt-2 flex items-center justify-between"><span className={`rounded-md border px-2 py-1 text-[9px] ${formTone(player.form_rating)}`}>Form {player.form_rating.toFixed(1)}</span><span className="text-[9px] text-white/40">Age {player.age}</span></div>{staminaBar(player)}</div> : null; })}{substitutes.length === 0 && <p className="text-[11px] text-white/30">No substitutes selected yet.</p>}</div>
              </div>

              <div className="rounded-2xl border border-white/[0.08] bg-white/[0.025] p-5">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div><h2 className="text-sm font-semibold">Match-engine instructions</h2><p className="mt-1 text-[11px] text-white/35">Configure each phase of your team's play.</p></div>
                  <span className="rounded-full border border-emerald-300/15 bg-emerald-300/[0.06] px-2.5 py-1 text-[9px] text-emerald-100/70">Engine settings</span>
                </div>
                <div className="mt-4 grid grid-cols-2 gap-1 rounded-xl border border-white/[0.06] bg-black/20 p-1 sm:grid-cols-4" role="tablist" aria-label="Match engine instruction categories">
                  {([{id:"identity",label:"Identity"},{id:"possession",label:"In possession"},{id:"defending",label:"Out of possession"},{id:"transitions",label:"Transitions"}] as const).map((tab) => <button key={tab.id} type="button" role="tab" aria-selected={instructionTab === tab.id} onClick={() => setInstructionTab(tab.id)} className={`rounded-lg px-2 py-2.5 text-[10px] font-medium transition ${instructionTab === tab.id ? "bg-emerald-300 text-[#07110d] shadow" : "text-white/45 hover:bg-white/[0.05] hover:text-white/80"}`}>{tab.label}</button>)}
                </div>
                <div className="mt-4 min-h-[190px]" role="tabpanel">
                  {instructionTab === "identity" && <div className="space-y-3"><div><h3 className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-emerald-200/70">Tactical identity</h3><p className="mb-3 text-[11px] text-white/35">Choose the overall approach your team should follow.</p><TacticSelect label="Identity" value={tactics.identity} options={["balanced","gegenpress","possession","counter_attack","explosive_counter","park_the_bus","positional_play","direct_play"]} onChange={changeIdentity} /></div></div>}
                  {instructionTab === "possession" && <div><h3 className="mb-3 text-[10px] font-semibold uppercase tracking-wider text-emerald-200/70">In possession</h3><div className="grid gap-3 sm:grid-cols-2">
                    <TacticSelect label="Passing directness" value={tactics.in_possession.passing_directness} options={["short","mixed","direct"]} onChange={(v) => changeTactic("in_possession","passing_directness",v)} />
                    <TacticSelect label="Tempo" value={tactics.in_possession.tempo} options={["slow","standard","fast"]} onChange={(v) => changeTactic("in_possession","tempo",v)} />
                    <TacticSelect label="Attacking width" value={tactics.in_possession.attacking_width} options={["narrow","balanced","wide"]} onChange={(v) => changeTactic("in_possession","attacking_width",v)} />
                    <TacticSelect label="Build-up" value={tactics.in_possession.build_up} options={["play_out","mixed","long_kick"]} onChange={(v) => changeTactic("in_possession","build_up",v)} />
                    <TacticSelect label="Chance creation" value={tactics.in_possession.chance_creation} options={["work_ball_into_box","mixed","early_crosses","shoot_on_sight"]} onChange={(v) => changeTactic("in_possession","chance_creation",v)} />
                    <TacticSelect label="Wide support" value={tactics.in_possession.wide_support} options={["overlap","underlap","balanced","none"]} onChange={(v) => changeTactic("in_possession","wide_support",v)} />
                  </div></div>}
                  {instructionTab === "defending" && <div><h3 className="mb-3 text-[10px] font-semibold uppercase tracking-wider text-emerald-200/70">Out of possession</h3><div className="grid gap-3 sm:grid-cols-2">
                    <TacticSelect label="Pressing intensity" value={tactics.out_of_possession.pressing_intensity} options={["low","standard","high","maximum"]} onChange={(v) => changeTactic("out_of_possession","pressing_intensity",v)} />
                    <TacticSelect label="Defensive line" value={tactics.out_of_possession.defensive_line} options={["deep","standard","high"]} onChange={(v) => changeTactic("out_of_possession","defensive_line",v)} />
                    <TacticSelect label="Defensive width" value={tactics.out_of_possession.defensive_width} options={["narrow","balanced","wide"]} onChange={(v) => changeTactic("out_of_possession","defensive_width",v)} />
                    <TacticSelect label="Pressing trigger" value={tactics.out_of_possession.pressing_trigger} options={["standard","back_pass","poor_touch","wide_area","goalkeeper"]} onChange={(v) => changeTactic("out_of_possession","pressing_trigger",v)} />
                    <TacticSelect label="Marking" value={tactics.out_of_possession.marking} options={["zonal","man_to_man"]} onChange={(v) => changeTactic("out_of_possession","marking",v)} />
                    <TacticSelect label="Defensive compactness" value={tactics.out_of_possession.defensive_compactness} options={["narrow","standard","wide"]} onChange={(v) => changeTactic("out_of_possession","defensive_compactness",v)} />
                    <TacticSelect label="Block" value={tactics.out_of_possession.block} options={["low","mid","high"]} onChange={(v) => changeTactic("out_of_possession","block",v)} />
                    <label className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2.5 text-xs text-white/70"><input type="checkbox" checked={tactics.out_of_possession.offside_trap} onChange={(e) => changeTactic("out_of_possession","offside_trap",e.target.checked)} /> Offside trap</label>
                  </div></div>}
                  {instructionTab === "transitions" && <div><h3 className="mb-3 text-[10px] font-semibold uppercase tracking-wider text-emerald-200/70">Transitions</h3><div className="grid gap-3 sm:grid-cols-2">
                    <TacticSelect label="After possession lost" value={tactics.transitions.after_possession_lost} options={["counter_press","regroup"]} onChange={(v) => changeTactic("transitions","after_possession_lost",v)} />
                    <TacticSelect label="After possession won" value={tactics.transitions.after_possession_won} options={["counter","explosive_counter","hold_shape"]} onChange={(v) => changeTactic("transitions","after_possession_won",v)} />
                    <TacticSelect label="Goalkeeper distribution" value={tactics.transitions.goalkeeper_distribution} options={["short","mixed","long"]} onChange={(v) => changeTactic("transitions","goalkeeper_distribution",v)} />
                  </div></div>}
                </div>
              </div>

              <div className="rounded-2xl border border-white/[0.08] bg-white/[0.025] p-5">
                <div>
                  <h2 className="text-sm font-semibold">Set pieces</h2>
                  <p className="mt-1 text-[11px] text-white/35">Choose your corner taker. If they are unavailable or substituted, the match engine will use the next suitable player.</p>
                </div>
                <div className="mt-4 max-w-md">
                  <label className="block">
                    <span className="mb-1.5 block text-[10px] text-white/40">Corner taker</span>
                    <select
                      value={tactics.set_pieces?.corner_taker_id ?? ""}
                      onChange={(event) => setTactics((current: any) => ({
                        ...current,
                        set_pieces: { ...(current.set_pieces || {}), corner_taker_id: event.target.value ? Number(event.target.value) : null },
                      }))}
                      className="w-full rounded-lg border border-white/10 bg-[#111b18] px-3 py-2.5 text-xs text-white outline-none focus:border-emerald-300/40"
                    >
                      <option value="">Automatic selection</option>
                      {slots.filter((slot) => slot.player_id !== null).map((slot) => {
                        const player = players.find((item) => item.id === slot.player_id);
                        return player ? <option key={player.id} value={player.id}>{player.name} · {player.position}</option> : null;
                      })}
                    </select>
                  </label>
                </div>
              </div>

              <div className="rounded-2xl border border-white/[0.07] bg-black/15 p-4">
                <div className="flex items-center justify-between"><h2 className="text-xs font-semibold">Squad check</h2><span className={startersCount === 11 ? "text-[10px] text-emerald-200" : "text-[10px] text-amber-200"}>{startersCount}/11 selected</span></div>
                <ul className="mt-2 space-y-1 text-[10px] text-white/45">
                  {startersCount !== 11 && <li>• Select {11 - startersCount} more player{11 - startersCount === 1 ? "" : "s"} for your starting XI.</li>}
                  {substitutes.length !== 7 && <li>• You can still select {7 - substitutes.length} substitute{7 - substitutes.length === 1 ? "" : "s"}.</li>}
                  {warnings.map((warning) => <li key={warning} className="text-amber-200/80">• {warning}</li>)}
                  {startersCount === 11 && warnings.length === 0 && <li className="text-emerald-200">• Your starting XI is complete with no positional mismatches.</li>}
                </ul>
              </div>
            </section>
          </div>
        )}
        {error && <p role="alert" className="mt-5 rounded-xl border border-rose-300/15 bg-rose-300/[0.06] p-3 text-xs text-rose-200">{error}</p>}
        {cardPlayer && <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm" onClick={() => setPlayerCardId(null)}><section role="dialog" aria-modal="true" aria-label={`${cardPlayer.name} player attributes`} onClick={(event) => event.stopPropagation()} className="max-h-[85vh] w-full max-w-md overflow-y-auto rounded-2xl border border-white/10 bg-[#101a16] p-5 shadow-2xl"><div className="flex items-start justify-between gap-3"><div className="flex items-center gap-3"><div className="h-14 w-14 overflow-hidden rounded-xl bg-white/10">{imageUrl(cardPlayer.image) ? <img src={imageUrl(cardPlayer.image)} alt="" className="h-full w-full object-cover" /> : <div className="flex h-full items-center justify-center text-lg text-emerald-200">{cardPlayer.name.slice(0,1)}</div>}</div><div><h2 className="text-base font-semibold text-white">{cardPlayer.name}</h2><p className="mt-1 text-[10px] text-white/45">{cardPlayer.position} · Age {cardPlayer.age} · {cardPlayer.overall.toFixed(1)} OVR</p></div></div><button type="button" onClick={() => setPlayerCardId(null)} className="rounded-lg px-2 py-1 text-white/50 hover:bg-white/10">✕</button></div><div className="mt-4 grid grid-cols-2 gap-2"><div className={`rounded-xl border p-3 ${formTone(cardPlayer.form_rating)}`}><p className="text-[9px] uppercase tracking-wider opacity-70">Recent form</p><p className="mt-1 text-xl font-semibold">{cardPlayer.form_rating.toFixed(1)} <span className="text-xs font-normal">/ 10</span></p><p className="mt-1 text-[9px] opacity-70">{cardPlayer.form_rating >= 7 ? "Good form" : cardPlayer.form_rating >= 6 ? "Below average" : "Poor form"}</p></div><div className="rounded-xl border border-white/10 bg-white/[0.03] p-3"><p className="text-[9px] uppercase tracking-wider text-white/40">Stamina</p><p className="mt-1 text-xl font-semibold text-white">{Number(cardPlayer.attributes.stamina ?? cardPlayer.fitness).toFixed(1)}/10</p><div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10"><div className={`h-full rounded-full ${staminaTone(cardPlayer.attributes.stamina ?? cardPlayer.fitness)}`} style={{ width: `${Math.max(0, Math.min(10, cardPlayer.attributes.stamina ?? cardPlayer.fitness)) * 10}%` }} /></div></div></div><div className="mt-4"><h3 className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-white/45">Attributes</h3><div className="grid grid-cols-2 gap-2">{Object.entries(cardPlayer.attributes).map(([name, value]) => <div key={name} className="flex items-center justify-between rounded-lg bg-white/[0.035] px-3 py-2"><span className="text-[10px] capitalize text-white/55">{name.replace(/_/g, " ")}</span><span className="text-xs font-semibold tabular-nums text-white/85">{Number(value).toFixed(1)}</span></div>)}</div></div><div className="mt-4 flex items-center justify-between text-[10px] text-white/40"><span>Preferred foot: {cardPlayer.strong_foot || "—"}</span><span>{cardPlayer.height ? `${cardPlayer.height} cm` : ""}</span></div></section></div>}
        {notice && <p role="status" className="mt-5 rounded-xl border border-emerald-300/15 bg-emerald-300/[0.06] p-3 text-xs text-emerald-100">{notice}</p>}
        <p className="mt-8 border-t border-white/[0.06] pt-5 text-[10px] text-white/25">Your saved formation, roles and tactical instructions are applied to your career matches.</p>
      </div>
    </main>
  );
};

const TacticSelect: React.FC<{ label: string; value: string; options: string[]; onChange: (value: string) => void }> = ({ label, value, options, onChange }) => (
  <label className="block"><span className="mb-1.5 block text-[10px] text-white/40">{label}</span><select value={value} onChange={(event) => onChange(event.target.value)} className="w-full rounded-lg border border-white/10 bg-[#111b18] px-3 py-2.5 text-xs text-white outline-none focus:border-emerald-300/40">{options.map((option) => <option key={option} value={option}>{option.replace(/_/g, " ").replace(/\b\w/g, (letter) => letter.toUpperCase())}</option>)}</select></label>
);

export default ManagerTactics;
