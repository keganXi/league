# Full Spatial Match Engine

## Objective

Make the live pitch state authoritative. Match actions should be selected and resolved from the positions, movement, pressure, passing lanes, available space, and goal geometry of all players—not primarily from positional buckets with spatial modifiers added afterwards.

The existing normalized 0–100 pitch model and spatial snapshots are the foundation. This is an evolution of the current engine, not a replacement of the career-mode, match-statistics, commentary, or simulation interfaces.

## Non-negotiable design rules

- Maintain one authoritative position for every active player and the ball.
- Use the same spatial rules for user-managed matches, AI matches, normal simulation, and skipped/fast simulation.
- Select the actual player involved in an action from the live spatial state; positional roles are tactical context, not hard-coded action destinations.
- Resolve passes against the actual passer-to-target lane and receiver movement.
- Resolve shots from distance, angle, pressure, blockers, goalkeeper position, and shooter ability.
- Make tactics and player instructions influence movement and choices through geometry.
- Keep player attributes meaningful: space creates the opportunity; attributes and decisions determine execution.
- Preserve existing match events, player statistics, ratings, substitutions, and API payloads unless a deliberate migration is required.
- Keep deterministic, focused unit tests for geometry and action resolution. Add integration coverage for full match flows before switching defaults.

## Migration phases

### Phase 0 — Baseline and contracts

- Map every caller of the match engine and every consumer of spatial snapshots.
- Identify the current authoritative state, recursive state hand-offs, and any duplicated simulation paths.
- Capture baseline tests for normal matches, skipped matches, AI matches, substitutions, and match statistics.
- Define a stable spatial-state contract and compatibility adapter.

### Phase 1 — Spatial state becomes authoritative

- Represent all 22 active players with persistent coordinates, velocity/movement intent, role, team, and fatigue context.
- Keep player coordinates continuous between match events rather than rebuilding positions from role anchors.
- Move the ball independently while in flight; attach it to the carrier only when possession is controlled.
- Model pitch boundaries, goals, penalty areas, touchlines, and restart locations explicitly.
- Ensure substitutions and formation changes add/remove/reposition the correct player state.

### Phase 2 — Spatial player decisions

- Generate eligible actions from the current state: pass, through ball, carry/dribble, cross, shoot, clear, shield, tackle, press, intercept, and goalkeeper distribution.
- Score each candidate using visible space, pressure, support options, risk, tactical instructions, player attributes, and match context.
- Select the actor and target from actual player coordinates, not only a positional bucket.
- Make off-ball movement create and close passing lanes, overloads, cover, and defensive gaps.

### Phase 3 — Ball and duel simulation

- Simulate ball travel along a real path with travel time and interception opportunities.
- Resolve receiving quality using pass accuracy, receiver movement, pressure, and first touch.
- Resolve tackles and dribbles using approach angle, distance, momentum, cover, and timing.
- Resolve aerial duels and crosses using delivery path, target movement, defender position, and physical attributes.
- Resolve goalkeeper actions using shot trajectory, reaction, positioning, reach, and defensive traffic.

### Phase 4 — Spatial shooting and defending

- Calculate shot quality from distance and angle to goal, goalkeeper position, pressure, and blocking lanes.
- Distinguish shot choice from shot execution.
- Model defensive line coordination, compactness, marking, pressing triggers, cover shadows, and offside decisions from player positions.
- Make defensive actions emerge from the nearest and best-positioned eligible players rather than a fixed opponent role.

### Phase 5 — Match integration and performance

- Integrate the same spatial simulation into normal, AI, and fast/skip match paths.
- Keep commentary and statistics tied to the actual actor, target, and outcome.
- Profile full-match runtime and optimize snapshot/state updates without removing meaningful spatial interactions.
- Run regression tests across formations, tactics, player roles, substitutions, and match scenarios.
- Roll out behind a controlled compatibility switch until parity and performance are established.

### Phase 2 — coordinate-based passing and carrying

- Carriers now compare several forward and diagonal destination coordinates, scoring forward progress, nearby opponents, the path through the lane, teammate congestion, and touchline risk.
- The carrier advances toward the best available coordinate rather than moving in a straight line toward the opposition goal. The carry opportunity score is derived from the selected destination's progress and space.
- Added focused geometry tests for diagonal space selection and reversed attacking direction. Tests have been added but not executed.

### Phase 2 — first spatial passing scan\n\n- Replaced role-bucket receiver eligibility with a scan of every active teammate, including defenders and the goalkeeper.\n- Receiver ranking now uses actual coordinates, forward progress, receiver pressure, pass-corridor clearance, distance, movement intent, vision, manager awareness, passing directness, and tempo.\n- Forward options are preferred, but safe sideways/backward outlets remain available when progressive lanes are blocked. Position labels are retained only as a compatibility value for the existing recursive match-engine interface; they no longer decide who may receive the pass.\n- Added focused tests for coordinate-based forward selection and recycling under blocked forward lanes. Tests have been added but not executed.\n\n## First implementation target

Start with Phase 0 and Phase 1. Do not attempt to replace every action resolver in one change. First establish the state contract and prove that player and ball positions persist correctly across consecutive match events. Then migrate action selection and resolution one family at a time.

## Implementation progress

### Phase 1 foundation — initial state contract

- Added a declared Match.spatial_state field for the current authoritative pitch state; spatial_snapshots remains the historical trail.
- Match simulation now resumes spatial movement from that current state, with fallback to the latest historical snapshot for older saved matches.
- Player snapshots now include normalized velocity, movement intent, stamina, and derived fatigue alongside their coordinates and tactical role.
- The ball now has an explicit persisted state record (coordinates, velocity, controlled/loose mode, and carrier ID) while retaining the legacy ball fields for existing consumers.
- Added explicit normalized pitch boundary and goal-centre metadata plus an active-player count.
- Ball flight is not yet physically advanced over time; trajectory travel and interception timing remain Phase 3 work.
- Automated tests have been added for persistence and state metadata, but have not yet been run.

### Phase 1 — substitution and formation continuity

- Active spatial rosters are rebuilt from the current on-pitch squad every update, so substituted-off players leave the live state and substitutes enter it.
- A substitute inherits the outgoing player's last recorded pitch coordinates and moves from there toward the inherited match role.
- A player whose role or squad group changes during an in-match formation adjustment moves toward the new tactical anchor over multiple updates instead of being snapped instantly into place.
- Added tests for substitution entry, outgoing-player removal, carrier handover, and formation-role movement.
- Automated tests have not yet been run.


### Phase 2 — compactness and active off-ball support

- Defensive shape now compresses the team's horizontal spread and pulls the defensive, midfield, and forward lines modestly towards the live ball coordinate. The configured narrow/standard/wide compactness still controls how tightly the team contracts.
- In possession, off-ball players evaluate nearby coordinates around the ball, favouring reachable passing angles with space from opponents and enough separation from teammates. They move towards those support positions instead of only advancing towards a fixed role anchor.
- Support movement is more decisive, while existing specialised runs, drop-deeper support, and player instructions remain part of the movement decision.
- Added focused tests for open-coordinate support movement and defensive compactness. Tests have been added but not executed.


### Phase 2 — coordinated support lanes

- Off-ball support destinations are now reserved as the team is positioned. Later teammates score their candidate coordinates against already selected support pockets, discouraging multiple players from converging on the same passing lane.
- Dedicated runs in behind and drop-deeper support retain priority and are not treated as ordinary reserved support pockets.
- Added a focused test to check that a player avoids a teammate's already selected receiving lane. Tests have not been executed.

### Architecture migration — iterative action driver (in progress)

- Replaced recursive calls between match actions with explicit engine-state transitions handled by a while loop.
- The public match_engine interface and its existing arguments remain unchanged, including the resumable-match checkpoint path.
- This removes match-length-dependent Python call-stack growth while retaining the existing action resolution and event/statistics behavior.
- This is the first migration step, not yet the completed fixed-tick simulation. The next step is to separate each simulation tick into shared-state movement, player decision, interaction resolution, and event-recording phases.
- Added a focused test that executes 5,000 transitions without recursion, plus argument and terminal-result tests. Tests have not been run in this environment.