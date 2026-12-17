import React, { useState } from "react";
import { skipSimulationRound } from "../../api/clubs";

interface SkipSimulationProps {
  onComplete: () => Promise<void>;
}

const SkipSimulation: React.FC<SkipSimulationProps> = ({ onComplete }) => {
  const [targetGW, setTargetGW] = useState<number>(19);
  const [isSkipping, setIsSkipping] = useState(false);
  const [progress, setProgress] = useState("");
  const [error, setError] = useState("");

  const runSkip = async (wholeSeason: boolean) => {
    if (isSkipping) return;

    setIsSkipping(true);
    setError("");
    setProgress("Preparing simulation...");
    let simulatedRounds = 0;

    try {
      let completed = false;
      while (!completed) {
        const result = await skipSimulationRound(targetGW, wholeSeason);
        completed = result.completed;

        if (result.simulated_gw !== undefined) {
          simulatedRounds += 1;
          setProgress(
            wholeSeason
              ? `Simulating season — completed GW ${result.simulated_gw} (${simulatedRounds} rounds)`
              : `Simulating through GW ${targetGW} — completed GW ${result.simulated_gw} (${simulatedRounds} rounds)`,
          );
        }
      }

      await onComplete();
      setProgress(
        wholeSeason
          ? `Season simulation complete. ${simulatedRounds} gameweeks processed.`
          : `Simulation complete through GW ${targetGW}. ${simulatedRounds} gameweeks processed.`,
      );
    } catch (skipError) {
      setError(
        skipError instanceof Error
          ? skipError.message
          : "The simulation stopped unexpectedly.",
      );
      setProgress("");
    } finally {
      setIsSkipping(false);
    }
  };

  return (
    <div className="mx-auto mt-8 max-w-2xl rounded-xl border border-white/10 bg-stone-900/70 p-4 text-center space-y-3">
      <div className="font-semibold">Skip simulation</div>
      <p className="text-xs text-white/60">
        Simulates every competition in the current season and applies normal match updates.
      </p>
      <div className="flex flex-wrap items-center justify-center gap-3">
        <label htmlFor="skip-target-gw" className="text-sm">Simulate through</label>
        <select
          id="skip-target-gw"
          value={targetGW}
          onChange={(event) => setTargetGW(Number(event.target.value))}
          disabled={isSkipping}
          className="rounded-lg bg-stone-800 px-3 py-2 text-sm text-white border border-white/15"
        >
          {Array.from({ length: 46 }, (_, index) => index + 1).map((gw) => (
            <option key={gw} value={gw}>GW {gw}</option>
          ))}
        </select>
        <button
          type="button"
          onClick={() => runSkip(false)}
          disabled={isSkipping}
          className="rounded-lg bg-stone-700 px-4 py-2 text-sm hover:bg-white hover:text-stone-900 disabled:opacity-50"
        >
          Skip to GW
        </button>
        <button
          type="button"
          onClick={() => runSkip(true)}
          disabled={isSkipping}
          className="rounded-lg bg-emerald-700 px-4 py-2 text-sm hover:bg-emerald-600 disabled:opacity-50"
        >
          Skip whole season
        </button>
      </div>
      {isSkipping && (
        <p role="status" className="text-sm text-emerald-300">{progress}</p>
      )}
      {!isSkipping && progress && (
        <p role="status" className="text-sm text-emerald-300">{progress}</p>
      )}
      {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
    </div>
  );
};

export default SkipSimulation;
