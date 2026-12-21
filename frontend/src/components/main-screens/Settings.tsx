import React, { useState } from "react";
import { resetWorld, WorldResetResult } from "../../api/world";

const Settings: React.FC = () => {
  const [showConfirmation, setShowConfirmation] = useState(false);
  const [confirmation, setConfirmation] = useState("");
  const [isResetting, setIsResetting] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<WorldResetResult | null>(null);

  const handleReset = async () => {
    setIsResetting(true);
    setError("");
    setResult(null);

    try {
      const response = await resetWorld();
      setResult(response);
      setConfirmation("");
      setShowConfirmation(false);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to reset the football world.",
      );
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <div className="space-y-6 text-white">
      <div>
        <h1 className="text-2xl font-semibold">Settings</h1>
        <p className="mt-2 text-sm text-gray-300">
          Manage your simulator and generated football world.
        </p>
      </div>

      <section className="max-w-3xl rounded border border-red-900/70 bg-black/30 p-5">
        <div className="flex items-start gap-3">
          <div className="mt-1 text-red-400" aria-hidden="true">⚠</div>
          <div>
            <h2 className="text-lg font-semibold">Reset football world</h2>
            <p className="mt-2 text-sm leading-6 text-gray-300">
              Permanently clears the current simulation and generates a fresh
              world, including clubs, players, managers, league objectives and
              fixtures. Match results, form, transfers, scouting history,
              shortlists and generated news will also be cleared.
            </p>
            <p className="mt-2 text-sm text-gray-400">
              Your Django users, login accounts, database schema and source
              datasets are preserved. This action cannot be undone.
            </p>

            {!showConfirmation && !result && (
              <button
                type="button"
                onClick={() => {
                  setError("");
                  setShowConfirmation(true);
                }}
                className="mt-4 rounded bg-red-700 px-4 py-2 text-sm font-semibold transition hover:bg-red-600"
              >
                Reset football world
              </button>
            )}

            {showConfirmation && (
              <div className="mt-5 space-y-3 rounded border border-red-900/70 bg-black/40 p-4">
                <p className="text-sm font-medium text-white">
                  To confirm, type <span className="font-bold text-red-300">RESET WORLD</span>.
                </p>
                <input
                  type="text"
                  value={confirmation}
                  onChange={(event) => setConfirmation(event.target.value)}
                  disabled={isResetting}
                  placeholder="Type RESET WORLD"
                  className="w-full rounded border border-gray-600 bg-gray-900 px-3 py-2 text-sm text-white outline-none focus:border-red-500"
                />
                <div className="flex flex-wrap gap-3">
                  <button
                    type="button"
                    onClick={handleReset}
                    disabled={confirmation !== "RESET WORLD" || isResetting}
                    className="rounded bg-red-700 px-4 py-2 text-sm font-semibold transition hover:bg-red-600 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    {isResetting ? "Resetting and regenerating..." : "Confirm full reset"}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setShowConfirmation(false);
                      setConfirmation("");
                    }}
                    disabled={isResetting}
                    className="rounded border border-gray-600 px-4 py-2 text-sm text-gray-200 transition hover:bg-white/10 disabled:opacity-40"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}

            {error && (
              <div className="mt-4 rounded border border-red-800 bg-red-950/40 p-3 text-sm text-red-200">
                {error}
                <div className="mt-2">
                  <a
                    href="http://localhost:8000/admin/"
                    target="_blank"
                    rel="noreferrer"
                    className="underline underline-offset-2"
                  >
                    Open Django admin to sign in
                  </a>
                </div>
              </div>
            )}

            {result && (
              <div className="mt-4 rounded border border-green-800 bg-green-950/30 p-4">
                <p className="font-semibold text-green-300">{result.message}</p>
                <div className="mt-3 grid grid-cols-2 gap-3 text-sm sm:grid-cols-3">
                  <div><span className="text-gray-400">Clubs</span><p className="font-semibold">{result.counts.clubs}</p></div>
                  <div><span className="text-gray-400">Players</span><p className="font-semibold">{result.counts.players}</p></div>
                  <div><span className="text-gray-400">Managers</span><p className="font-semibold">{result.counts.managers}</p></div>
                  <div><span className="text-gray-400">Fixtures</span><p className="font-semibold">{result.counts.fixtures}</p></div>
                  <div><span className="text-gray-400">News remaining</span><p className="font-semibold">{result.counts.news}</p></div>
                  <div><span className="text-gray-400">Scouting runs</span><p className="font-semibold">{result.counts.scouting_runs}</p></div>
                </div>
                <button
                  type="button"
                  onClick={() => window.location.reload()}
                  className="mt-4 rounded border border-green-700 px-4 py-2 text-sm font-semibold text-green-200 transition hover:bg-green-900/40"
                >
                  Reload simulator
                </button>
              </div>
            )}
          </div>
        </div>
      </section>
    </div>
  );
};

export default Settings;
