"""Microbenchmark the spatial tick's state-copy overhead.

Run from the backend working directory:
    python -m game.match_engine.benchmarks.profile_spatial_tick

This uses a deterministic, representative 22-player spatial state. It is a
repeatable local comparison tool, not a substitute for profiling a live match
with its full production decision callback.
"""

from copy import deepcopy
import argparse
import json
import statistics
import time

from game.match_engine.spatial_simulation import SpatialSimulation


def build_state():
    teams = []
    for team_index, club in enumerate(("Home FC", "Away FC")):
        players = []
        for index in range(11):
            player_id = team_index * 11 + index + 1
            players.append({
                "id": str(player_id),
                "name": f"Player {player_id}",
                "position": ("GK", "LB", "CB", "CB", "RB", "CDM",
                            "CM", "CAM", "LW", "ST", "RW")[index],
                "x": 12.0 + (index % 5) * 16.0 if team_index == 0 else 88.0 - (index % 5) * 16.0,
                "y": 8.0 + index * 8.0,
                "vx": 0.0,
                "vy": 0.0,
                "max_speed": 6.0 + (index % 4) * 0.4,
                "control": 6.0,
                "first_touch": 6.0,
                "dribbling": 6.0,
                "strength": 6.0,
                "tackling": 6.0,
                "positioning": 6.0,
                "aggression": 5.0,
                "jumping": 5.0,
                "heading": 5.0,
                "tackle_cooldown": 0.0,
                "movement_intent": "tick_movement",
                "role": "balanced",
            })
        teams.append({"club": club, "players": players})

    return {
        "tick": 1200,
        "simulation_time": 120.0,
        "tick_seconds": 0.1,
        "possession_club": "Home FC",
        "teams": teams,
        "ball": {"x": 50.0, "y": 50.0, "z": 0.0, "mode": "controlled", "carrier_id": "8"},
        "ball_state": {"mode": "controlled", "carrier_id": "8", "vx": 0.0, "vy": 0.0},
    }


def build_decider():
    def decide(snapshot):
        player_intents = {}
        for team in snapshot.get("teams", []):
            for player in team.get("players", []):
                x = float(player.get("x", 50.0))
                y = float(player.get("y", 50.0))
                player_intents[str(player.get("id"))] = {
                    "target": (max(0.0, min(100.0, x + 0.15)),
                               max(0.0, min(100.0, y + 0.05))),
                    "movement": "benchmark",
                }
        return {"players": player_intents}
    return decide


def measure(callable_, iterations, warmup):
    for _ in range(warmup):
        callable_()
    samples = []
    for _ in range(iterations):
        start = time.perf_counter_ns()
        callable_()
        samples.append((time.perf_counter_ns() - start) / 1000.0)
    ordered = sorted(samples)
    p95_index = min(len(ordered) - 1, int(len(ordered) * 0.95))
    return {
        "median_us": round(statistics.median(samples), 2),
        "p95_us": round(ordered[p95_index], 2),
        "mean_us": round(statistics.fmean(samples), 2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=2000)
    parser.add_argument("--warmup", type=int, default=100)
    args = parser.parse_args()
    if args.iterations < 1 or args.warmup < 0:
        parser.error("--iterations must be positive and --warmup cannot be negative")

    state = build_state()
    copied_state = deepcopy(state)
    decide = build_decider()
    simulation = SpatialSimulation(tick_seconds=0.1)

    results = {
        "iterations": args.iterations,
        "warmup": args.warmup,
        "players": sum(len(team["players"]) for team in state["teams"]),
        "state_deepcopy": measure(lambda: deepcopy(state), args.iterations, args.warmup),
        "decision_snapshot_deepcopy": measure(lambda: deepcopy(copied_state), args.iterations, args.warmup),
        "full_tick": measure(lambda: simulation.tick(state, decide), args.iterations, args.warmup),
    }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
