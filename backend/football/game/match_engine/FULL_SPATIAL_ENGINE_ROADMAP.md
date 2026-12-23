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
- Select the actor and target from actual player coordinates, not only from a positional bucket.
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

## Existing spatial foundations

### Phase 1 — persistent state, substitutions, and formation continuity

- Match.spatial_state is the authoritative current pitch state; spatial_snapshots remains the historical trail.
- Player snapshots include normalized coordinates, velocity, movement intent, stamina, fatigue, and tactical role.
- The ball has persisted coordinates, velocity, controlled/loose mode, and carrier ID.
- Substitutes inherit the outgoing player's last location and move toward their inherited role; formation changes move players gradually rather than teleporting them.
- Pitch boundary and goal-centre metadata are explicit.
- Ball flight is not yet physically advanced over time.

### Phase 2 — spatial positioning, passing, carrying, and support

- Receiver selection scans every active teammate and ranks actual coordinates using forward progress, pressure, corridor clearance, distance, movement intent, vision, manager awareness, directness, and tempo.
- Forward options are preferred, with safe sideways/backward outlets available when forward lanes are blocked.
- Carriers compare forward and diagonal destination coordinates using space, pressure, lane clearance, congestion, and touchline risk.
- Off-ball players move into distinct support pockets; defensive shape compresses toward the ball according to compactness.
- Specialized runs in behind and drop-deeper support remain distinct from ordinary support lanes.
- These spatial decisions are still called by the compatibility match-action flow.

## Architecture migration

### Iterative action driver

- Replaced recursive calls between match actions with explicit engine-state transitions handled by a while loop.
- The public match_engine interface and resumable-match checkpoint path remain unchanged.
- Existing action resolution and event/statistics behaviour are retained.

### Fixed-tick simulation foundation

- Added a fixed-step SpatialSimulation and a central SpatialMatchLoop.
- Each tick has shared-state decision, simultaneous movement, ball update, interaction resolution, and event-recording phases.
- Loose-ball velocity advances independently; a controlled ball follows its carrier.
- The generic loop remains opt-in; the legacy match progression path remains the production compatibility route.

### Tactical movement connected to the tick loop

- Added tick_match as a football-specific adapter around the existing build_spatial_snapshot positioning engine.
- Formation anchors, tactical width/compactness, pressing, marking, support runs, and transition movement now produce per-player movement targets for a shared tick.
- Player speed limits movement per tick, and all 22 active player positions are updated in one movement phase.
- The adapter persists the resulting state back to Match.spatial_state and supports interaction/event callbacks.
- This is an integration seam, not yet the production match driver: legacy match actions still decide possession and action outcomes. Ball-flight trajectories and real spatial interaction resolution remain future phases.


### Spatial defensive actor selection

- Added a live-coordinate defender selector that considers the full outfield squad rather than only the expected positional matchup.
- Actual distance to the ball carrier is the main factor; goal-side positioning, approach movement, tackling/positioning ability, and role preference are secondary adjustments.
- Legacy positional selection remains the fallback when spatial state or player coordinates are unavailable.
- The selector is now used by the compatibility action flow wherever it chooses an opposing player for a pass, dribble, through ball, cross, or shot blocker. This improves actor selection but does not yet make the fixed-tick loop resolve tackles or possession changes itself.


### Fixed-tick defensive interactions

- The fixed-tick simulation now resolves loose-ball recoveries and interceptions along the ball's travel segment using player proximity, control, and first-touch quality.
- Close-range tackles are evaluated after all players move. The best eligible defender is selected using distance, approach movement, tackling, positioning, and aggression against the carrier's control, dribbling, and strength.
- Successful tackles transfer the ball carrier and possession club in the authoritative spatial state and emit a structured `tackle_won` event. A short per-defender cooldown prevents repeated tackle events every tick.
- These are deterministic spatial outcomes and do not yet replace the legacy action/statistics pipeline in production. The tick loop can emit interaction events through its existing event callback; wiring those events to the full match-statistics/commentary system and migrating controlled pass/shot flight are still outstanding.


### Spatial ball flight foundation

- Added a time-based ball-flight state with origin, destination, elapsed time, duration, velocity, flight type, passer, intended receiver, and action metadata.
- The fixed-tick simulation can release a controlled ball toward a target and advance it over multiple ticks. Ground passes and aerial deliveries share the same trajectory model; aerial balls also carry a time-varying height value.
- Existing path-interception and loose-ball recovery logic evaluates the moving ball during flight. Aerial contests additionally consider jumping, heading, positioning, and the ball's current height.
- Completed deliveries become loose balls at their actual destination and can be claimed by nearby players. Structured arrival events identify the passer, intended receiver, and action.
- Spatial shot trajectories can resolve a goal-line crossing, a wide attempt, a goalkeeper save based on position/reach/reflexes/handling, or a goal event.
- This is a reusable fixed-tick foundation and is not yet wired into the legacy production pass/shot action pipeline. A caller must issue a ball intent with a target, speed, action, and optional receiver. Shot events are not yet mapped into the existing match score/statistics/commentary pipeline.
- Focused tests cover gradual travel, aerial height/landing, receiving at the destination, goalkeeper saves, and goals. Tests have been added but have not yet been executed in this environment.


### Spatial pass and duel integration with the match action flow

- Successful compatibility-engine passes, through balls, and crosses now enter the fixed-tick ball-flight resolver before the next action is selected.
- The selected receiver is resolved from the live spatial state. Receivers run toward through-ball space at a speed-scaled distance; defenders near the projected corridor close toward it during flight.
- The ball advances through multiple fixed ticks. Interceptions are decided against the moving path, and the receiver claims the ball at arrival when able to reach it. Crosses use an aerial trajectory.
- A spatial interception transfers the live carrier and possession to the actual defender, changes the next action's target to that defender, adds interception commentary/statistics, and reverses the successful-completion counters that the compatibility pass decision had provisionally awarded.
- Between pass flights, the match action flow now runs a spatial carrier-duel phase. A successful tackle changes the authoritative carrier and possession, increments the tackler's tackle statistic, clears stale assist context, and adds match commentary.
- This is an incremental integration: the existing pass/through/cross skill checks still decide whether an attempted delivery is made; the spatial layer now decides what happens to the ball in flight. The full fixed-tick movement loop is still not running continuously for the whole match, and spatial shooting has not yet replaced the legacy shot resolver.
- Added focused integration tests for completed passes, interceptions along the path, receiver runs onto through balls, and spatial tackles. Tests have been added but not executed in this environment.
