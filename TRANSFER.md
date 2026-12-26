# Transfer Market — Project Context

This document is the handoff/context file for future work on the Career Mode transfer market. Read it before changing transfer-market code or continuing the phased implementation.

## Project

- Repository: `keganXi/league`
- Application: Django backend + React frontend football simulator.
- Career Mode foundation branch: `feature/game-mode-and-manager-setup`
- Current transfer-market implementation branch: `feature/career-permanent-player-sales`
- Backend lives under `backend/football/`; frontend under `frontend/src/`.
- Do not make changes directly to `prod`, and do not merge anything into `prod` unless the user explicitly asks.
- The user prefers implementation in small, manually testable phases. Be precise about branch names, commits, and pull commands. Never claim tests/builds were run unless they actually were.

## Product vision: Squad Management & Transfer Market

This is intended to become a proper **Squad Management & Transfer Market** feature, not just a shortlist or player-selling screen.

The simulator has two distinct existing concepts which should remain separate:

- **Scouting:** a searchable database for discovering players across leagues.
- **Manager-generated shortlist:** players identified by the manager based on squad gaps, manager needs, player quality and potential.

Keep scouting separate from transfer administration so the scouting database does not become cluttered with transfer workflows.

### Transfer Centre areas

The intended Transfer Centre has four areas:

1. **Shortlist** — players the manager wants the club to sign. Reuse the existing manager-generated shortlist logic.
2. **Scouting** — search the wider player database and discover targets.
3. **Transfer list** — players other clubs have made available for permanent sale or loan.
4. **Outgoing players** — manage the user's own players listed for permanent transfer or loan.

The original concept also includes player-card actions, depending on context:

- Add to shortlist (for players at other clubs).
- List for transfer.
- Offer for loan.
- Remove from transfer list.
- View offers.

### Permanent transfer listing requirements

When listing a player, the manager should be able to configure:

- Asking price.
- Whether offers below the asking price will be considered.
- Whether the player is available immediately.

AI clubs should make enquiries based on their squad needs, finances, player quality and tactical requirements.

**Listing a player must not guarantee an offer.** Some players may attract interest quickly; others may receive no interest. The current immediate-offer behaviour described below is only a temporary testing shortcut and must not be mistaken for the intended final design.

### Loan system requirements

Loans have a different purpose from permanent transfers and should support two use cases:

- **Development loans:** primarily for young players who need meaningful first-team minutes. Development and playing-time expectations matter.
- **Surplus loans:** established players who are unlikely to feature much and whose loan can reduce squad congestion and potentially free up wages.

Intended outgoing-loan workflow:

1. Select a player, often someone unlikely to receive meaningful minutes this season.
2. Offer the player for loan, setting:
   - Loan duration.
   - Preferred/expected playing time.
   - Whether the receiving club pays some or all of the player's wages.
   - Recall conditions / whether recall is allowed and when.
3. Interested clubs assess the player's ability, squad needs and available budget.
4. Once accepted, register the player at the receiving club for the loan period.
5. Allow the parent club to recall the player when permitted by the loan agreement.

Recall availability must depend on the loan agreement. Some loans may allow immediate recall; others may only permit recall during specified windows.

Track loaned players' appearances, minutes, development and performance while away.

### Career Mode transfer-window schedule

The user has specified these fixed transfer-window durations, measured in **gameweeks**:

- **Summer transfer window:** open for 4 gameweeks. Once those 4 gameweeks have elapsed, the summer window closes.
- **January transfer window:** open for 3 gameweeks. Once those 3 gameweeks have elapsed, the January window closes.

These durations are authoritative Career Mode rules. Transfer-market implementation must respect the active window and its closure:
- Do not allow transfers that require an open window once the relevant window has closed.
- Offers/enquiries and negotiations may need separate handling from final registration/completion; preserve that distinction when designing the workflow.
- Do not assume the windows reopen or extend beyond the specified durations.
- Use the Career Mode game's gameweek progression as the source of truth for determining whether a window is open; do not use real-world dates or wall-clock time.

### AI club behaviour

The long-term system must make AI clubs behave like actual managers. Other clubs should be able to:

- List surplus players for permanent sale.
- Offer players out on loan.
- Accept or reject incoming offers.
- Recall their own loaned players.
- Make offers for players on the user's transfer list.

AI decisions should consider squad depth, player potential, wages, age, quality and tactical requirements.

Examples of intended behaviour:
- A club with several good right-wingers might loan out its youngest prospect.
- A club short of strikers might approach the user for a listed backup striker.
- A club's interest in a listed player should reflect its needs, finances and tactical fit rather than being guaranteed.

### Assistant-coach loan recommendations — decision confirmed

The **assistant coach** is responsible for analysing the squad and recommending players who would benefit from a loan. The user is the manager and retains full control: recommendations are advice, never automatic loan listings.

The assistant coach should assess:
- Expected first-team minutes and the player's current squad role.
- Age and development needs, especially young prospects who need regular football.
- Squad depth and competition in the player's positions.
- Whether the player is a development prospect or an established player surplus to requirements.
- Whether a loan is likely to provide a meaningful development or squad-management benefit.

The current implementation calculates recommendations from age, positional ranking/depth and first-team appearances. It presents those recommendations as the assistant coach's assessment, while the manager must choose whether to open the loan form and offer the player out. There is not yet a separate persistent assistant-coach staff model or an independent staff-attribute system; the assessment is currently a rules-based part of the loan-market API response.

## Agreed implementation roadmap

The user approved this phased plan:

1. **Transfer centre UI and existing shortlist integration** — completed in the initial implementation.
2. **List players for permanent transfer and receive offers** — implemented; user should manually test this before moving on.
3. **Loan offers, acceptance and registration** — implemented on `feature/career-player-loans`; awaiting manual testing.
4. **Recall mechanics and loan returns** — implemented and manually confirmed working by the user.
5. **AI club transfer and loan activity** — Phases 5A–5E are implemented. Phase 5F (unsolicited loan approaches and loan term negotiations) is now implemented; Phase 5G (loan performance tracking) is the next planned phase.

Do not start Phase 3 until the user has manually tested Phase 2 or explicitly says to proceed.

## Phase 1 — Career shortlist screen (completed)

Branch: `feature/squad-shortlists-and-player-market`

Implementation:

- Reused existing manager-generated shortlist logic in `backend/football/players/scouting.py`, especially `_consolidate_recommendations`.
- Reused existing models `Shortlist` and `ShortlistRecommendation`.
- Added a `club_id` filter to the `ShortlistAPI` endpoint (`players/shortlist/`) so the career shortlist is scoped to the selected club.
- Added frontend API types/functions and `fetchCareerShortlist(clubId)`.
- Added `frontend/src/components/manager/ManagerShortlist.tsx` and a Shortlist tab in `ManagerHome.tsx`.
- Removed duplicate player recommendations by `player.id`, merging target positions and windows and retaining the strongest priority/fit.
- Added pagination; final requested page size was **5 players per page**.

Latest recorded Phase 1 commit: `bc4b159852d45347c95c63aea1700d989b9c8ea8`

Pull command:

```bash
git pull origin feature/squad-shortlists-and-player-market
```

## Phase 2 — Permanent player sales (implemented; awaiting user testing)

Branch: `feature/career-permanent-player-sales`

This branch was created from `feature/squad-shortlists-and-player-market`.

### Backend implementation

- Added `CareerTransferOffer` to `backend/football/managers/models.py`.
- Fields include:
  - player
  - seller club
  - buyer club
  - asking price
  - offer amount
  - status (`pending`, `accepted`, `rejected`)
  - created/resolved timestamps
- Added a uniqueness constraint preventing duplicate pending offers for the same player/buyer club.
- Added migration: `backend/football/managers/migrations/0007_career_transfer_offer.py`.
  - Dependencies recorded: `managers.0006_merge_20261222_0958` and `players.0015_repair_playermatchperformance_real_date`.
- Added `CareerPlayerSalesAPI` in `backend/football/managers/views.py`.
- Added route `managers/career/player-sales/` in `backend/football/managers/urls.py`.
- Listing/delisting players, viewing incoming offers, accepting/rejecting offers, budget changes, player club changes, permanent `Transfer` record creation, and tactical-draft cleanup are implemented.
- Sale acceptance uses atomic transactions and row locking.
- Existing `Transfer` model fields `start` and `end` were confirmed.
- A related fix changed `self.player.name` to `self.player.full_name` in `backend/football/players/models.py` for transfer slug generation.
- Transfer dates use `season_year()`.

### Frontend implementation

- Added API client interfaces/functions in `frontend/src/api/manager.ts`.
- Added the transfer-market panel to `frontend/src/components/manager/ManagerSquad.tsx`.
- Users can list/delist squad players and accept/reject incoming offers.
- When a sale is accepted, the player is removed from the seller's club and the tactical draft is cleaned up (starting XI/substitutes).

### Current temporary offer-generation behaviour

**Important: offers are currently generated immediately when a player is listed. This is a simplified testing mechanism, not the intended final transfer-market behaviour.**

Current simplified behaviour:

- Listing a player triggers up to three AI club offers immediately.
- Offer amounts are set at 78%, 84%, and 90% of the asking price.
- Buyer selection/order is based on influence/name, and clubs must have sufficient budgets.
- This lets the user test the listing, offer, accept, reject, budget, and transfer-record flows without waiting for in-game time.

The user explicitly asked whether immediate offers were the final behaviour or only for testing. The answer given was that this is temporary.

### Intended realistic offer behaviour (future work)

When the user asks to replace immediate offers, the recommended direction is:

1. Listing a player should **not** create offers immediately.
2. AI clubs should assess squad needs, player quality, age, budget, and tactical suitability.
3. Offers should arrive over subsequent in-game days, if clubs are genuinely interested.
4. Some listed players may receive no offers.
5. The user should be able to accept, reject, or negotiate/counter the fee.
6. Transfers should complete only during appropriate transfer windows, subject to the intended availability rules.

Do not implement this timing redesign until the user asks for it. It is a separate follow-up to the current manually testable sale mechanics.

### Player age and market value update

The user asked to see market value and age (not just birth year) so they can judge asking prices.

Implemented on `feature/career-permanent-player-sales`:

- `CareerSquadAPI` returns actual age calculated with `_age(player, season_year()["start"])`.
- Squad market value is calculated using existing `_market_valuation(overall, age, form_rating)`.
- `CareerPlayerSalesAPI._payload` also returns age and market value, using current season year and recent form.
- Frontend `CareerPlayer` and `CareerSalePlayer` types include `market_value`.
- Squad rows display age in years and market value.
- Player profile shows market value.
- Asking price is prefilled from the calculated market value.

No migration was required for the age/market-value update.

### Phase 2 commits

Original Phase 2 commit:

- `16d0e273b2eee8e85d4535207d5b1fab114130b0`

Subsequent recorded commits:

- `494fca003614d198cd5de36ce8c3df2c4fd9d416` — backend age/market-value additions
- `945cdba136a3dfad8d92e491846f37dd9c2022db` — sale interface typing
- `aea28852736f9541395a5b36c715dad1ba538d31` — market-value UI
- `92f5d9328464c5d8aa38517ad90bea635fdf180e` — squad player type update

Latest recorded branch head at the time this section was written: `92f5d9328464c5d8aa38517ad90bea635fdf180e`. A later documentation commit updated this file; always inspect the live branch head before making changes.


## Phase 3 — Outgoing loans (implemented; awaiting user testing)

Branch: `feature/career-player-loans`

This branch is based on `feature/career-permanent-player-sales`. It adds the first playable outgoing-loan workflow while keeping permanent sales separate.

### Manager-led loan recommendations

The manager proactively reviews the squad and recommends players who may benefit from a loan. Recommendations are calculated from:

- Player age and development stage.
- Competition and depth in the player's position group.
- Relative squad-quality ranking.
- First-team appearances recorded in the current season.

The user remains in control: a recommendation does not automatically list or loan a player. The user chooses whether to offer the player out.

### Loan terms available when offering a player

The squad player profile now includes an **Offer for loan** section with:

- Duration: 4, 8, 12 gameweeks, or the rest of the season.
- Expected playing time: development prospect, squad player, regular starter, or important first-team player.
- Receiving club wage contribution: 0–100%.
- Recall terms: recall at any time, transfer windows only, or no recall clause.

The wage contribution is currently stored as an agreement term. The existing game does not yet have a complete player-wage/payroll system, so this percentage does not currently debit or credit club finances.

### AI club interest

When a player is offered out, AI clubs in the same country are assessed using:

- Squad depth in the player's position group.
- The player's overall quality compared with the borrowing club's current options.
- Whether the club has a genuine positional need.
- Whether the loan is framed as a development move.

Only clubs that meet the need/quality checks submit an offer. **A loan listing does not guarantee interest or an offer.** Broader ongoing AI loan activity remains part of Phase 5.

### Accepting a loan

- Incoming loan offers appear in the Outgoing Loans panel.
- The user can accept or reject each offer.
- Accepting registers the player at the borrowing club by updating the player's club.
- A `Transfer` record is created with status `LOAN` and zero transfer fee.
- A `CareerLoanAgreement` preserves the parent club, borrowing club, season, start/end gameweeks, expected playing time, wage contribution and recall terms.
- The listing and accepted offer are marked accordingly; other pending offers for that listing are rejected.
- The loaned player leaves the user's active squad.

Migration: `backend/football/managers/migrations/0008_career_loan_market.py`.

New models:
- `CareerLoanListing`
- `CareerLoanOffer`
- `CareerLoanAgreement`

New API route: `managers/career/loans/`.

Frontend:
- Added loan-market API types and actions in `frontend/src/api/manager.ts`.
- Added assistant-coach recommendations, outgoing listings, incoming offers, active-loan summaries and loan-term controls to `frontend/src/components/manager/ManagerSquad.tsx`.

### Transfer-window enforcement

The loan API uses the Career Mode fixture schedule to determine the next unplayed gameweek for the user's club. It enforces these agreed rules:

- Summer: gameweeks 1–4.
- January: gameweeks 20–22.
- New loan listings and offer acceptance are blocked outside those windows.
- Rejecting an offer or withdrawing a listing remains possible when the window is closed.

The January window is currently mapped to GW20–22 (three gameweeks). If the user later defines a different January start gameweek, update this mapping and this document together.

### Phase 3 boundaries / not yet implemented

- Loan expiry and manager-initiated recall are implemented in Phase 4 (see below).
- Loan appearance/minute/development monitoring remains outstanding and is a follow-up within Phase 4.
- No automatic AI club loan listings, AI-initiated recalls, or ongoing background AI market activity yet; those belong to Phase 5.
- Wage contribution is stored but not applied to a wage ledger because the current game has no wage accounting model.
- AI interest is assessed when the user lists a player; it is not yet a continuing simulation that can generate later interest.

Latest recorded Phase 3 code commit before this documentation update: `2656490457fceeee3d120e0d143fb2ff18c65c46`.

Pull command:

```bash
git checkout feature/career-player-loans
git pull origin feature/career-player-loans
```

No frontend build or backend tests have been run for Phase 3. The implementation is awaiting manual testing.

## Known caveats / verification status

- No frontend build or backend tests had been run for Phase 2 or the age/market-value updates at the time this document was written.
- Do not state that the implementation is tested or verified.
- Potential area to inspect if bugs are reported: tactical cleanup assumes `starting_xi` and `substitutes` are arrays and slot values are dictionaries.
- The backend valuation update reuses `_age` and `_market_valuation` helpers in `backend/football/managers/views.py`; the existing helper patterns were checked during implementation.
- If the user reports an issue, inspect the current branch/files and current commit before editing. Do not assume the recorded SHAs are still the latest remote head.

## Working instructions for future sessions

1. Read this file before continuing transfer-market work.
2. Check the current branch and latest commit before making changes; the user may have made local or remote changes since this document was written.
3. Keep work on the relevant feature branch. Never silently switch to or modify `prod`.
4. Preserve the agreed phase boundaries. Phase 2 must be manually tested before Phase 3 begins unless the user explicitly directs otherwise.
5. Treat immediate permanent-sale offer generation as temporary until the user asks for the realistic time-based AI market.
6. Follow the confirmed manager-led loan suggestion behaviour: the manager proactively identifies suitable loan candidates using expected playing time, age, development needs and squad depth.
7. Enforce the confirmed transfer windows: summer lasts 4 gameweeks (GW1–4) and January lasts 3 gameweeks (currently GW20–22), using Career Mode gameweek progression.
8. Phase 3 is implemented on `feature/career-player-loans`; its manual testing remains outstanding. Phase 4 was started at the user's explicit request and is implemented but also requires manual testing.
9. After code changes, report exactly what changed, the branch, commit SHA, and pull command. Clearly disclose any tests/builds that were not run.
10. Update this document when transfer-market architecture, phase status, branch names, key commits, or agreed behaviour changes. Keep it as the durable handoff source for future context windows.


## Loan offer button validation fix (2026-12-22)

- Fixed the wage-contribution input validation in `ManagerSquad.tsx`: the regular expression was double-escaped, so valid numeric values such as `50` were rejected and the **Offer player for loan** button remained disabled.
- The button still correctly requires an open transfer window and a wage contribution between 0 and 100.
- This is a frontend validation fix only; no backend or migration changes.


## Phase 4 — Loan expiry, returns and recall (implemented; manually tested)

Branch: `feature/career-player-loans`.

### Automatic expiry and return

- A loan's agreed `end_gameweek` is treated as the final gameweek the player spends at the borrowing club.
- The match-completion pipeline checks for due loans only after all fixtures in the relevant parent-club league gameweek have been played.
- The loan API also checks for overdue agreements when the loan centre is loaded or used, so saves that had already passed a loan's end gameweek are caught up after this update. A return still requires the full parent-league round to be complete.
- Due agreements are locked and processed once; the player is moved from the borrowing club back to the parent club.
- The agreement is marked `completed`, and its listing is marked `completed`, removing it from active loans.
- The player's transfer status is reset to `NOT_FOR_SALE`.
- A player sent out on loan is removed from the parent club's saved starting XI/substitutes so matchday validation does not reference a player registered elsewhere. On return, the player is back in the squad but is not automatically reinserted into the saved XI; the manager can select them again.

### Manager-initiated recall

- Active loans with `immediate` terms can be recalled at any time.
- Loans with `window` terms can only be recalled while the Career Mode transfer window is open (Summer GW1–4 or January GW20–22).
- Loans with `none` terms cannot be recalled early.
- The active-loan panel displays a recall control only when the agreement permits it; otherwise it explains why recall is unavailable.
- A recalled agreement is marked `recalled` and its listing is marked `completed`; the player returns to the parent club.

### Current Phase 4 scope / limitations

- Return processing is tied to completed Career Mode league gameweeks, not wall-clock time or merely opening the squad page.
- Expiry waits until the full parent-club league round is complete, preventing a player from returning halfway through that round.
- Loan appearance/minute/development tracking is not yet implemented.
- Wage contribution remains a stored term only; there is no wage ledger.
- No AI-initiated recalls or background AI loan activity; those remain Phase 5 work.

The user manually confirmed on 2026-12-22 that loan expiry/return and recall work in their save. No automated backend tests or frontend build have been run.


## Workspace Transfer Hub entry (2026-12-22)

- Added a dedicated **Transfer Hub** entry to the Manager Career workspace sidebar.
- It opens the existing Squad Management screen and scrolls directly to the Transfer Market column, keeping squad administration and transfer administration in one shared screen rather than creating a duplicate transfer workflow.
- The regular **Squad** entry still opens at the top of Squad Management.
- Added the `career-transfer-hub` entry mode in `frontend/src/App.tsx` and the `onOpenTransferHub` callback in `ManagerHome.tsx`.
- `ManagerSquad` accepts optional `initialPanel="transfers"` and scrolls to the transfer-market panel on entry.
- This is a navigation/accessibility improvement; it does not yet implement Phase 5 AI club market activity.


## Transfer Hub — league-wide activity centre (2026-12-22)

The user clarified that **Transfer Hub is not the user's own club's transfer-management screen**. It is a league-wide monitoring destination in the Workspace dashboard, for inspecting what every club is doing in the transfer market.

### Intended views

1. **Overview**
   - Total completed transfer spend and income for the selected league.
   - League net spend and completed deal count.
   - Biggest-spending clubs.
2. **Club activity**
   - Per-club incoming and outgoing deal counts.
   - Transfer spend, transfer income and net spend.
   - Select a club to inspect its activity.
3. **All transfers**
   - Chronological feed of completed transfers in the selected league.
   - Filter by club and deal type (permanent or loan).

### Data rules

- Use actual completed `players.Transfer` records for the current Career Mode season (`start=season_year()["start"]`).
- Do not show pending offers as completed transfers.
- A club's spend is the sum of fees for players joining it; its income is the sum of fees for players leaving it; net spend is spend minus income.
- Loan registrations are included in the activity feed as loans. Their current transfer records have a zero fee, so show them as loans without inventing a fee.
- A transfer is included in a selected league's activity if either its destination or origin club belongs to that league. Club-level spend/income is attributed only to clubs in the selected league.
- The league selector uses leagues present in the current season's fixtures, with the manager's own league retained as a fallback.

### Implementation

- Added backend endpoint `managers/career/transfer-hub/` via `CareerTransferHubAPI`.
- Added typed frontend client `fetchCareerTransferHub(careerId, league)`.
- Added dedicated `ManagerTransferHub.tsx` with Overview, Club activity and All transfers tabs.
- The Workspace sidebar's existing Transfer Hub entry now opens this dedicated screen. It no longer redirects to the user's own Squad Management / outgoing transfer panel.
- The user's own player sales, loan listings and offer management remain in Squad Management.

Branch: `feature/career-player-loans`.

This feature is implemented but has not yet been verified with a frontend build or backend tests. Check actual season transfer records in a Career Mode save, especially permanent fees, loan entries and cross-league transfers.


## Phase 5A — AI club permanent transfer market (2026-12-22)

The user approved Phase 5 on `feature/career-player-loans`. The first slice adds persistent AI-club transfer listings and completed AI-to-AI permanent deals, driven by completed Career Mode gameweeks.

### Implemented in Phase 5A
- AI market processing runs only after the relevant league's full gameweek has been completed, using the existing match-progression hook.
- A unique `AIClubMarketRun` record makes each league/season/gameweek run idempotent; replaying a completed match response cannot duplicate the same market round.
- AI clubs (excluding clubs controlled by a Career Mode save) can list up to three surplus players per club in each transfer window, selected from positional groups where the squad exceeds its target depth.
- Surplus assessment uses position-group depth, player quality/ranking and age. Asking prices are based on the existing player market-valuation helper.
- Other AI clubs assess available listings against positional depth, average squad quality and transfer budget. Buyers check positional needs in priority order and continue to their next need when no suitable listing matches their largest gap. A club can complete at most one AI purchase per window.
- Completed AI deals update both club budgets, player registration and the existing `Transfer` table. The existing Transfer Hub spend/income totals and completed-deal feed therefore reflect those moves automatically.
- The Transfer Hub now has a **Transfer list** tab showing active AI listings in the selected league.
- Summer and January registration periods follow the established Career Mode gameweek rules: summer GW1–4 and January GW20–22.
- Uncompleted AI listings from an earlier season are withdrawn at the first processed round of the new season, and the player's transfer status is reset if they are still at the listing club.

### Current boundaries
- This is the first AI-market slice: AI-to-AI permanent listings and purchases are implemented.
- AI loan listings, AI-to-AI loan registrations and loan returns are implemented in Phase 5B; manager-player loan approaches and loan-term negotiations are implemented in Phase 5C/5F.
- AI offers to manager-owned players are handled by the later Career Mode transfer-market flow (Phases 5D–5E), including unsolicited approaches and manager/AI fee negotiations.
- AI-to-AI permanent transfers use the automated same-gameweek listing, buying and short counter-offer flow described in the latest AI transfer activity tuning section below. Negotiations resolve automatically within the market run; they are not player-facing pending offers.
- The AI-to-AI permanent-transfer market now searches active listings across all leagues. Buyers are still processed by their own completed league gameweek.
- No backend tests or frontend build have been run for this change. Manual Career Mode testing is required.

## Phase 5B — AI club loan activity (implemented; awaiting manual testing)

Branch: `feature/career-player-loans`

Implemented on top of Phase 5A:

- Added dedicated `AIClubLoanListing` records so AI-to-AI loans do not depend on a human `ManagerCareer` or reuse the manager's outgoing-loan listings.
- Added `AIClubLoanMarketRun` for once-per-completed-gameweek idempotency.
- AI clubs identify surplus players by positional depth and squad ranking, prioritising young prospects and allowing established surplus players when a position is particularly crowded.
- AI clubs assess listed players against positional depth and average squad quality, then register a suitable loan when there is a genuine gap.
- Registration moves the player to the borrowing club and records the parent club, borrower, playing-time expectation, wage contribution, recall terms and gameweek duration.
- Due AI loans return players to their parent club after the relevant league round is complete.
- AI loan-market processing is triggered alongside the permanent AI market after a completed league gameweek. It processes due returns even when the transfer window is closed; new listings and registrations are limited to the Summer (GW1–4) and January (GW20–22) windows.
- The Transfer Hub market view now includes AI loan listings and active AI loans.

### Manual testing still required

The GitHub file changes have been committed, but no local Django migrations, backend tests or frontend build have been run from this environment. Before treating Phase 5B as complete, verify:

1. Apply migrations, including `managers.0010_ai_club_loan_market`.
2. Complete gameweeks during the Summer or January window and check that surplus AI clubs list eligible players.
3. Confirm AI clubs with positional gaps register suitable players, while clubs with adequate depth do not.
4. Confirm a registered loanee appears at the borrowing club and later returns to the parent club after the agreed duration.
5. Confirm the Transfer Hub displays both available AI loan listings and active AI loans.
6. Confirm the AI market does not process the same league/gameweek twice.

The AI loan market is intentionally AI-to-AI at this stage. AI clubs do not yet make loan offers for, or automatically take, players listed by the user's club; that is a later negotiation/market-interaction step.



## Phase 5C — AI interest in manager-listed loans (in progress)

Branch: `feature/career-player-loans`.

- Removed immediate loan offers when the manager lists a player. A listing now records the Career Mode season and gameweek in which it was created.
- After the listing gameweek (or a later completed league gameweek) inside the Summer (GW1–4) or January (GW20–22) window, AI clubs assess the listing.
- Assessment considers positional depth, squad quality, player quality, age and the expected playing-time role.
- A listing can attract up to three distinct clubs over time, but no offer is guaranteed. Clubs already managing a Career Mode save are excluded from AI bidding.
- The market evaluation is attached to the completed-gameweek pipeline and records the last evaluated gameweek to prevent duplicate offers if a match response is replayed.
- This slice covers loan interest/offers. Permanent-transfer interest was subsequently replaced by the gameweek-driven system in Phase 5E, while its negotiation layer was added in Phase 5D.
- Apply migration `managers.0011_career_loan_interest_timing` before testing.
- Manual testing: list a player before completing a transfer-window gameweek; complete the league round and check that a suitable AI club can submit an offer. Replay the same completed round and confirm no duplicate offer appears. Check that an unsuitable player can remain listed without an offer, and that no new offers are generated outside the transfer windows.
- No backend tests or frontend build have been run.



## Squad registration limits (added)

- A manager cannot list a player for permanent sale or loan if removing that player would leave fewer than two players in the player's positional group (goalkeeper, defence, midfield or attack).
- Clubs are capped at **40 registered players**. AI permanent-transfer purchases, AI loan registrations, unsolicited loan approaches and manager-confirmed permanent/loan deals enforce this cap.
- The 40-player cap must also be applied to any future user-initiated permanent purchase flow. The current Career Mode API in this branch does not yet expose a user purchase/signing action, so that purchase-side check will be added when that workflow is implemented.

## Phase 5D — Permanent transfer negotiations (implemented; awaiting manual testing)

Branch: `feature/career-player-loans`.

- Added iterative fee negotiations to the manager's permanent-sale offer panel; the same negotiation path is now used for unsolicited AI approaches to unlisted squad players.
- The manager can accept or reject an AI bid, or submit a higher counteroffer.
- AI clubs can respond by accepting the manager's requested fee, making a counteroffer, or withdrawing when the requested amount is outside their budget/negotiation range.
- The manager can accept the AI counter or submit another counter. Negotiations are limited to three manager counter rounds per offer.
- A fee agreed by both sides is not completed automatically: the manager must explicitly accept/confirm it.
- The final completed transfer uses the currently agreed offer amount, including an AI counteroffer where applicable.
- Competing open offers are closed when a player is sold or delisted.
- Negotiations may continue while the transfer window is closed, but final acceptance/registration is blocked until the Summer GW1–4 or January GW20–22 window is open.
- Existing squad registration rules remain in force: buyer must have fewer than 40 players and enough transfer budget at completion.
- The immediate test-offer generation was removed in Phase 5E and replaced with gameweek-based AI interest in listed and unlisted manager-owned players.
- Loan offer negotiation is not included; outgoing-loan terms remain the current listing terms and AI offers.

Migration: `managers.0012_career_transfer_negotiations`.

### Manual testing checklist

1. Apply migrations through `managers.0012_career_transfer_negotiations`.
2. List a player and confirm the existing AI bids still appear.
3. Counter a bid below or near the asking price; confirm the AI either agrees to the fee or returns a counter.
4. Counter an AI counter and confirm the negotiation round increments, stopping after three rounds.
5. Accept an initial bid, an AI counter, and an agreed manager counter in separate tests; confirm the correct fee reaches the seller budget, leaves the buyer budget and appears in the Transfer Hub.
6. Reject an offer and delist a player; confirm open negotiations are closed.
7. Attempt to complete a deal outside the transfer windows and confirm it is blocked, while countering remains possible.
8. Confirm a buyer with 40 players or insufficient budget cannot complete the transfer.

No backend tests or frontend build have been run from this environment.


## Phase 5E — Realistic AI interest in permanent transfers (implemented; awaiting manual testing)

Branch: `feature/career-player-loans`.

### Implemented behaviour

- Removed the immediate test bids created when a manager lists a player. Listing a player now records the asking price, Career Mode season and gameweek; it does not guarantee an offer.
- After a complete league gameweek during the Summer (GW1–4) or January (GW20–22) window, AI clubs assess eligible players belonging to Career Mode-managed clubs.
- AI clubs can approach both transfer-listed players and players who have **not** been listed. An unlisted player can receive an unsolicited permanent-transfer offer while remaining in the seller's squad.
- Interest is based on positional depth, squad size, player quality and whether the target is a credible upgrade. Clubs controlled by another Career Mode save are excluded, and clubs at the 40-player limit are not considered.
- Each player can attract up to three distinct AI clubs over time. Offers are generated one at a time as completed gameweeks progress; no suitable interest means no offer. A newly listed player is intentionally not eligible for an approach until a later completed gameweek.
- A unique league/season/gameweek run record prevents duplicate market activity if a completed match response is replayed.
- Incoming offers identify whether they are for a listed player or an unsolicited approach and show the player's market value.
- Existing accept/reject/counter/confirm negotiation flow is retained. The AI's willingness to meet a manager's counter is now measured against market value: players rated 7.0+ can command up to a 15% premium, and players rated 8.0+ can command up to a 25% premium, subject to the buyer's budget. AI counteroffers become more flexible over up to three manager counter rounds.
- Completing a sale still requires an open transfer window, enough buyer budget and fewer than 40 registered players. The sale updates both budgets, the player's registration and the Transfer Hub record; competing offers close.
- Listed-player timing is stored separately from the player's transfer status so the market can wait until a subsequent completed gameweek before generating interest. This one-gameweek delay applies to AI interest in manager-listed players; it is separate from the AI-to-AI listing/purchase process.

### Migration

Apply `managers.0013_career_transfer_market_interest` after the previous `0012_career_transfer_negotiations` migration.

### Existing-save note

- Existing pending offers are preserved for continuity. Players who were already transfer-listed before this migration do not have the new timed listing record; delist and relist those players once during an open window so they enter the new gameweek-based interest process.

### Manual testing checklist

1. Apply migrations through `0013_career_transfer_market_interest`.
2. List a player during Summer GW1–4 or January GW20–22. Confirm no offer appears immediately.
3. Complete the listing gameweek and confirm the newly listed player does not receive an offer during that same gameweek; a suitable approach may arrive after a subsequent completed gameweek.
4. Complete a later window gameweek and confirm a suitable AI club may approach; confirm unsuitable players can remain listed without offers.
5. Keep a good player unlisted and complete a transfer-window gameweek. Confirm an AI club with a positional need can make an unsolicited approach without the player being transfer-listed.
6. Confirm a player can attract up to three distinct clubs over successive gameweeks, with no duplicate offer from the same club.
7. Replay a completed gameweek and confirm no duplicate market run or offers.
8. Counter an offer at market value, 15% above market value and (for a top-rated player) 25% above market value. Confirm the AI response respects the premium ceiling and buyer budget.
9. Confirm acceptance is blocked outside the transfer windows and when the buyer has 40 players or insufficient funds.
10. Complete a deal and confirm the fee, budgets, player registration, tactical-draft cleanup and Transfer Hub entry.

No backend tests, local migrations or frontend build have been run from this environment. Manual testing is required.

### Remaining transfer-market work

- Phase 5G: loan performance tracking — record appearances, starts, minutes, performance and development while a player is away; compare actual playing time with the agreed expectation and provide assistant-coach guidance to continue, recall or reassess the loan.
- The 15%/25% premium examples are now part of the permanent-transfer negotiation rules. The premium tiers are currently derived from player overall; richer squad-importance, age and potential weighting can be refined after manual testing.


## Phase 5F — Unsolicited loan approaches (first slice implemented)

Branch: `feature/career-player-loans`.

- AI clubs now assess players at Career Mode-managed clubs who have not been listed for loan, using positional need, squad depth, player quality and age/development fit.
- An unsolicited approach is stored separately from an outgoing loan listing. The player remains registered at the parent club and their transfer status is not changed while the enquiry is pending.
- The manager sees the approach in the existing Incoming loan offers panel, clearly labelled **Unsolicited approach**.
- The Squad Management loan panel paginates incoming loan offers and outgoing loan listings at three items per page.
- Assistant coach loan recommendations now count only players who are currently available (not already transfer-listed or loan-listed). A player is recommended only when at least three available players remain in that positional group before the proposed loan, ensuring at least two would remain afterward. Goalkeeper, defence, midfield and attack depth use the same positional groupings as the loan safeguards.
- The manager can accept or reject the approach. Accepting registers the loan through the existing agreement/return/recall workflow and retains the agreed duration, playing-time, wage-contribution and recall terms.
- A player can attract up to three distinct AI clubs over successive completed gameweeks. The market remains limited to Summer GW1–4 and January GW20–22, runs only after completed league rounds, and excludes clubs controlled by another Career Mode save.
- The existing 40-player borrower cap and positional-depth safeguards are retained. Wage contribution remains a recorded term only because the game has no wage ledger.

Migration: `managers.0014_career_loan_unsolicited_approaches`.

### Current boundary

This first slice implemented unsolicited enquiries and manager accept/reject. The subsequent Phase 5F negotiation slice below adds revised duration, playing-time, wage contribution and recall terms.

### Manual testing checklist

1. Apply migrations through `0014_career_loan_unsolicited_approaches`.
2. During Summer GW1–4 or January GW20–22, leave a suitable squad player unlisted and complete a league gameweek. Confirm a suitable AI club can approach.
3. Confirm the player remains in the manager's squad and is not marked loan-listed while the approach is pending.
4. Confirm the incoming offer is labelled **Unsolicited approach** and displays the proposed terms.
5. Reject an approach and confirm the player remains at the parent club.
6. Accept an approach and confirm the player moves to the borrowing club, an active loan agreement and Transfer record are created, and the player returns according to the existing expiry/recall rules.
7. Confirm unsuitable players can receive no approach, a player can attract no more than three distinct clubs, no duplicate offer is created by replaying a completed round, and no new approaches are generated outside the transfer windows.
8. Confirm clubs at the 40-player limit are not approached as borrowers.

No backend tests, local migrations or frontend build have been run from this environment.


## Phase 5F — Loan term negotiations (second slice implemented)

The unsolicited-approach and listed-loan offer flows now support offer-specific loan terms and negotiations.

- Each incoming offer stores its own proposed duration, expected playing time, borrower wage contribution and recall clause. Negotiating one club's offer does not mutate the shared outgoing listing or another club's offer.
- The manager can accept the initial proposal, reject it, or counter all four terms.
- AI clubs assess counteroffers against the player's quality relative to their positional group and the requested playing-time role, duration, wage contribution and recall restrictions. They can agree, return a revised set of terms, or withdraw.
- The manager may counter up to three times per offer. An AI-agreed set of terms must be explicitly confirmed by the manager before the loan is registered. An AI counter can also be accepted directly.
- Final loan registration uses the offer's current negotiated terms, not the original listing defaults.
- Existing transfer-window, two-player positional-depth, 40-player borrower cap, recall/return and idempotent market rules remain in force.
- Loan negotiations can continue while the window is closed; final acceptance/registration still requires an open window.
- Wage contribution remains a recorded agreement term only; no wage ledger exists yet.
- The Transfer Hub remains a completed-business / market-listings view. Pending offers and negotiations remain in Squad Management, not the Transfer Hub.

Migration: `managers.0015_career_loan_term_negotiations`.

### Manual testing checklist

1. Apply migration `0015_career_loan_term_negotiations`.
2. Create a listed-loan offer and an unsolicited approach; verify each incoming offer shows its own proposed terms.
3. Accept an initial proposal and verify the registered agreement uses exactly those terms.
4. Counter one or more terms and verify the AI either agrees, returns a counteroffer or withdraws.
5. Counter an AI counter and confirm the round count stops at three.
6. Confirm an AI-agreed proposal requires explicit manager confirmation before registration.
7. Accept an AI counter directly and verify the agreement uses the countered terms.
8. Confirm the listing's terms and any other clubs' offers are unchanged by negotiations.
9. Recheck window restrictions, minimum parent positional depth, borrower 40-player cap, recall and automatic return.
10. Confirm the Transfer Hub continues to show only completed transfers/registered loan activity and available AI listings, never pending offers.

No backend tests, local migrations or frontend build have been run from this environment.


### AI transfer activity tuning (latest)

- Increased AI-to-AI permanent-transfer listings from one to a maximum of three surplus players per club per window, giving buyers a wider pool of realistic targets.
- Buyers now evaluate positional needs from largest to smallest and continue to the next need when no suitable listed player matches the first. This fixes the previous failure mode where one unmatched biggest need caused the club to skip all available targets.
- Removed the artificial one-purchase-per-AI-club-per-window restriction. During each processed transfer-window gameweek, an AI club can complete multiple signings while it has genuine positional needs, enough transfer budget and fewer than 40 registered players. The market rechecks its squad, needs, available listings and remaining budget after every signing; the 40-player cap remains a hard registration limit.
- Gameweek idempotency records mean this tuning affects newly processed transfer-window rounds; already-processed rounds in an existing save are not automatically replayed.
- Manual test: in a fresh transfer window, verify several AI clubs list up to three surplus players, buyers select suitable targets across their different positional needs, and an AI club can complete multiple permanent purchases in the same window when it has further positional needs, sufficient budget and registration space. Confirm budgets and registrations update and the Transfer Hub shows only completed deals.
- AI-to-AI listings created during a completed-gameweek market run are immediately eligible for buyers in that same run. Listing generation completes for the clubs before the buyer pass begins, so clubs do not need to wait until the next gameweek to consider newly listed players.
- AI-to-AI fees now use a short, automatic negotiation resolved within that same gameweek: the buyer opens at 90% of asking, the seller counters at 98%, and the buyer makes a final counter at 94%. The seller's acceptance floor is 94% of asking; the buyer's ceiling is 102% of asking and is always limited by its available budget. If the two sides cannot reach an affordable fee, the listing stays active for a later market round.
- This AI-to-AI negotiation is resolved automatically in the market run; it does not create a player-facing pending offer or expose negotiation history in Squad Management. Manager-owned player offers continue to use the separate interactive accept/reject/counter/confirm flow in Phases 5D–5E.
- Manual test: in a fresh transfer window, verify AI clubs list up to three surplus players and can buy newly listed targets in the same completed gameweek. Check that completed fees reflect the negotiation (normally 94% of asking), a buyer with insufficient funds cannot complete the deal, unsuccessful listings remain available for later rounds, and a club can make multiple signings while it still has needs, budget and registration space. Confirm budgets, player registrations and Transfer Hub completed-deal entries update correctly.

### AI surplus-listing criteria adjustment (latest)

- AI permanent-transfer listings continue to use their own surplus-player criteria.
- AI loan eligibility uses two independent safeguards: exact primary-position ranking and the club's **formation-specific positional-role depth**.
- The loan market uses the club's saved formation and the shared role mapping (for example, centre-back, full-back, defensive midfield, central midfield, attacking midfield, wide and striker roles).
- Before listing any player, the market simulates removing that player and verifies that every role in the club's formation still has its required two-deep cover. Versatile players are assigned to at most one role, so they cannot be double-counted to fake squad depth.
- AI loan listings protect the two highest-rated players separately in each exact primary position (for example, ST is ranked against ST, LS against LS, and RS against RS). Alternative positions do not count towards this ranking.
- Youth alone is never a reason to loan a player. After the top two in the player's exact primary position are protected, lower-rated candidates are considered first, regardless of age. The separate formation-specific two-deep check still has to pass, and alternative positions continue to count for that depth calculation.
- AI clubs do not automatically place young prospects (age 21 or under) on the permanent transfer list. Permanent-transfer listings are restricted to older surplus players and still require the formation-specific two-deep check.
- Multiple players can be loan-listed by the same AI club in one window; role depth is recalculated after each listing.
- Transfer Hub diagnostics and the explicit **Backfill AI loan listings** action remain available. Backfill uses the same formation-role depth safeguard and does not register loans or bypass transfer-window rules.

## Loan finances — original design captured 23 December 2026

The following section records the original requirements that guided the loan-fee implementation. The one-off loan-fee accounting is now implemented; the final implementation status and exact calculation are recorded at the end of this document. Wage contributions remain non-financial legacy terms because there is no complete player-wage ledger.

### Recommended loan-fee behaviour

- A loan fee is a **one-off payment** from the borrowing club to the parent club, separate from wages and separate from any permanent-transfer fee.
- The fee is agreed as part of each individual loan offer and its negotiation. It must be stored on the offer so that different clubs can propose different fees without changing the shared loan listing or another club's offer.
- The final agreed fee is paid when the loan is accepted and the player is registered, not when the player is merely listed, approached or negotiating.
- The borrowing club's available transfer budget is debited; the parent club's transfer budget is credited. For a manager-controlled club this must update the same budget figures used by permanent transfers. AI clubs must also be prevented from accepting/ registering a loan they cannot afford.
- A zero-fee loan must remain valid, especially for youth development loans where the parent club's priority is first-team minutes. Fees should be realistic and responsive to player market value/quality, age and potential, loan duration, expected playing-time role, wage contribution, club needs and the borrowing club's finances. Do not use one flat fee for every player or invent fixed currency amounts.
- Validate affordability again at final registration, inside the same atomic transaction as the budget updates, agreement creation and player registration. Prevent negative budgets, duplicate charging and duplicate credit if a request is retried. Record the fee on the loan agreement and in the Transfer Hub/history so the transaction is auditable.
- Rejecting an offer, withdrawing a listing, an enquiry, or a negotiation/counteroffer must not move money. Negotiations may continue outside a transfer window, but final registration and payment remain subject to the existing Summer GW1–4 / January GW20–22 rules.

### Keep loan fees and wage contributions separate

- **Loan fee:** one-off transfer-budget transaction at registration, paid by borrower and received by parent club.
- **Wage contribution:** recurring share of the player's wages during the loan. The agreed percentage is already captured in loan terms, but it currently has no financial effect because there is no wage ledger.
- Once payroll exists, apply the contribution per gameweek (or the game's defined payroll period): the borrowing club pays its agreed share and the parent club remains responsible for the remainder. A 0% contribution means the parent club covers all wages; 100% means the borrower covers all wages. Do not also deduct the same wage amount from the transfer budget.
- The financial model should eventually show the one-off loan fee and the ongoing wage responsibility separately in the club finance view.

### Existing loan terms and workflow to preserve

- Loan duration choices: 4, 8, 12 gameweeks, or rest of season.
- Expected playing time: development prospect, squad player, regular starter, important first-team player.
- Wage contribution: 0–100%.
- Recall: anytime, transfer windows only, or no recall clause.
- Incoming offers have offer-specific terms; manager can accept, reject or counter duration, playing time, wage contribution and recall terms. Up to three manager counter rounds; an AI-agreed proposal requires explicit manager confirmation. Final registration uses the latest agreed offer terms.
- Both listed-player loan offers and unsolicited AI approaches use the same agreement/registration, expiry and recall workflow. Pending approaches do not move the player or money.
- Loan registration must continue to respect transfer windows, the parent club's minimum two-player positional-group safeguard, and the borrower's 40-player registration cap.
- The manager remains in control of whether a player is offered out. Assistant-coach loan recommendations are advice only, not automatic listings.
- Loan use cases remain development loans for young players who need minutes and surplus loans for players unlikely to feature. AI interest should reflect positional need, squad depth, player quality, age/development fit and finances; a listing does not guarantee an offer.

### Other recent transfer-centre decisions to preserve

- Scouting remains separate from the manager's shortlist and transfer administration.
- The manager can shortlist targets and submit permanent transfer bids, negotiate counteroffers (up to three manager counter rounds), confirm an agreed deal or walk away. The permanent-transfer shortlist bidding workflow is implemented. Managers can approach both listed and unlisted AI players for loans from the Transfer Hub; initiating a loan offer directly from the shortlist/player profile remains unimplemented.
- The career inbox is a persistent email-style workspace. It should include recruitment outcomes such as opening-bid responses, revised-bid responses, rejected/declined counteroffers, completed signings, and alerts when a shortlisted player moves clubs or joins the manager's club. Notifications must be deduplicated per career/event.
- Permanent transfer and loan negotiations are separate workflows. Do not imply that shortlist transfer bids already support loans.
- Current loan financial limitation: recurring wage contributions are stored only and have no financial effect. One-off loan fees are implemented; recurring wage contributions remain out of scope until a real payroll/wage ledger exists.

## Loan-fee implementation status (2026-12-23)

The one-off loan-fee system is now implemented on `feature/career-player-loans`.

- Each AI offer to a manager-owned loan listing receives its own calculated `loan_fee`; it is not stored on or shared through the listing.
- The starting fee uses the same dynamic market valuation function as scouting/transfer valuation, which already incorporates current ability, estimated potential and age. The loan calculation is:

  `loan fee = dynamic market value × 5% × duration multiplier × playing-time multiplier`

  Duration multipliers: 4 GWs = 0.50; 8 GWs = 0.75; 12 GWs = 1.00; rest of season (38 GWs) = 1.25.

  Playing-time multipliers: prospect = 0.80; squad player = 1.00; regular starter = 1.15; important first-team player = 1.30.

- The fee is independently editable during manager counteroffers. AI clubs assess the requested fee against their available transfer budget and their willingness to increase the original proposal. An agreed offer still requires explicit manager confirmation.
- At registration, the borrowing club is locked and checked for affordability; its transfer budget is debited and the parent club's budget is credited inside the same database transaction as agreement creation and player registration. The fee is stored on both the offer and agreement, and on the loan `Transfer` record for history. Repeated acceptance cannot charge twice.
- AI-to-AI loan registrations use the same fee calculation and atomic budget debit/credit. Their fee is retained on the AI loan listing for Transfer Hub history. An AI club will not register a loan it cannot afford.
- Zero-fee loans remain valid. No money moves when a listing is created, an offer is generated, negotiated, rejected or withdrawn.
- **Wages are out of scope for this implementation.** Existing wage-contribution fields remain legacy loan terms only; they do not affect the fee calculation, club budgets or payroll. No recurring wage payments or wage ledger have been added.
- New migrations: `0017_career_loan_fees` and `0018_ai_loan_fees`. Run `python manage.py migrate` before testing the updated branch.


### AI loan listing quality safeguard (23 December 2026)

- Fixed an AI loan-market selection issue where U21 prospects were eligible regardless of their ranking, and the listing pass did not explicitly protect the two strongest players in each exact position.
- All AI loan candidates are now ranked by dynamic overall rating within their exact position (CB against CB, RB against RB, CM against CM, and so on). The top two in each exact position are never automatically listed for loan.
- U21 players outside the top two in their exact position remain eligible as development prospects. Players aged 22+ must also belong to an exact position with at least four players before they can be considered surplus.
- The existing formation-aware two-deep squad check still runs after the ranking filter, and is rechecked as players are listed.


## Manager-initiated loan offers (2026-12-23)

- The Transfer Hub loan-market list now provides an **Offer to loan** action for AI clubs' available loan listings.
- The manager chooses duration (4, 8, 12 gameweeks or rest of season), expected playing time, wage contribution and recall terms.
- The one-off fee is calculated using the existing dynamic loan-fee formula and checked against the manager's available transfer budget before the proposal is created.
- Because the AI club has already listed the player as surplus, it accepts the proposed terms in principle. The player is not moved and no money changes hands until the manager explicitly confirms the agreement in Squad Management → loan offers & negotiations.
- The AI listing is reserved while the manager's offer is awaiting confirmation, preventing the AI market from loaning the same player elsewhere. Rejecting the offer releases the listing back to the market.
- On confirmation, the existing loan registration flow is reused: the borrowing club pays the one-off fee, the parent club receives it, the player moves, and the existing expiry/recall rules apply. The AI loan-market listing is marked active and later completed when the player returns.
- The offer is visible in the career inbox and in Squad Management. The Transfer Hub continues to show available listings and registered/completed activity, not pending negotiations.
- Wage contribution remains a stored term only and has no financial effect until a wage ledger exists.
- Migration: `0019_manager_loan_approaches`.

Manual testing still required: send an offer from a listed AI player, confirm the calculated fee and inbox message, confirm the offer in Squad Management, verify both club budgets and player registration, then test rejection and loan return.


## Cross-league market and loan ownership safeguards (23 December 2026)

- AI permanent-transfer buyers search active AI transfer listings across all leagues, not only their own league. Seller squads and player ratings are loaded for the listing's parent league; completed deals update the correct buyer/seller budgets, player registration and Transfer history.
- AI-to-AI loans also use a cross-league listing pool. Borrower decisions are processed on the borrowing club's completed league gameweek; loan expiry/return is processed against the relevant parent-club league round.
- A player registered at a borrowing club remains owned by the parent club. While any active Career Mode or AI-to-AI loan agreement exists, the borrower cannot list that player for permanent sale, generate or receive permanent-transfer approaches/offers for them, or complete a permanent transfer involving them.
- The active-loan restriction is enforced in manager bid submission, manager sale listing and final acceptance, AI permanent-transfer interest generation, AI permanent listing selection and AI permanent purchase registration. It is based on active loan agreements rather than transfer-status flags, since a registered loanee is otherwise marked available at the borrowing club.
- On completion or recall, the player returns to the parent club and the active-loan restriction ends. The parent club can then manage the player normally, subject to the usual transfer-window and squad rules.
- Permanent and loan markets share squad availability: players already committed to either market do not count as available depth when another player is selected for listing. Formation-specific two-deep cover and exact-primary-position top-two loan protection remain in force.

## Current transfer-system boundaries and verification

- Core manager and AI permanent-transfer workflows, cross-league AI buying, AI loan listings/registrations, manager loan approaches, negotiations, one-off loan fees, loan returns and recall are implemented on this branch.
- Loan performance tracking (appearances, starts, minutes, form and development feedback) remains a future enhancement, not a prerequisite for the current transfer workflows.
- Manager-initiated permanent purchases from the shortlist are not yet a complete dedicated purchase workflow; the existing manager permanent-sale and AI-offer workflows remain distinct.
- Wage contributions on loans are stored as agreed terms only. There is no payroll ledger, so no recurring wage payments are currently applied.
- Managers can approach listed or unlisted players at AI-controlled clubs from Transfer Hub. Direct loan offers from the shortlist/player profile remain unimplemented.
- Cross-league AI transfer and loan changes, and the borrowed-player sale restriction, require manual Career Mode testing. Apply all migrations on the branch before testing. Backend tests and frontend builds have not been run from this environment; do not treat this README as a claim of automated verification.


## Direct loan approaches for unlisted AI players (2026-12-23)

- The Transfer Hub now includes a searchable **Approach players not listed for loan** section for the selected league.
- It shows players registered at AI-controlled clubs who are not already transfer-listed, loan-listed, out on loan, or involved in an active loan approach.
- The manager can choose duration, expected playing time, wage contribution and recall terms, then submit an approach using the player's ID rather than an AI loan-listing ID.
- The AI parent club evaluates the request against its current squad: the two highest-rated players in each exact primary position are protected, and releasing the player must preserve the club's formation-specific two-deep positional cover. Players who fail either check are rejected with a reason.
- An eligible unlisted player is accepted in principle using the existing manager-loan offer workflow. The player is temporarily marked loan-listed while the manager confirms the agreement, preventing permanent-transfer listing or another loan-market process from taking the player.
- If the manager rejects the agreed approach, the player is returned to normal availability. If confirmed, the existing loan registration, one-off fee, budget, expiry and recall logic is reused.
- Listed-player approaches continue to use their existing AI listing reservation flow. Cross-league approaches remain supported.
- No migration is required; this reuses the existing loan listing and offer models.

Manual testing required: approach an unlisted player who is outside the club's protected top two and passes formation depth; verify the inbox and Squad Management offer; reject one proposal and confirm the player becomes available again; confirm another and verify registration, fee and loan return. Also test rejection of a protected player and a player whose release would break formation depth. Backend tests and frontend build have not been run from this environment.

## Club financial controls and next-season sanctions

The transfer market applies a hybrid annual financial control to every club:

- The annual gross transfer-spending allowance is 150% of the club's transfer budget at the start of that financial season.
- The net-spending allowance is 100% of that starting budget. Transfer income offsets spending for this calculation.
- A controlled 15% exception band sits above each allowance. A deal is blocked if its current-season payment would exceed either hard ceiling.
- Permanent transfers count the 65% upfront payment in the current season and the remaining 35% in the following season, matching the actual instalment schedule. Loan fees count in full in the season they are paid.
- Selling clubs receive transfer income on the same payment schedule as the buying club's expenditure.

Financial breaches are assessed only after all league fixtures for the relevant season have been completed. Any points deduction is stored against the next season and is never applied retrospectively:

| Breach above the normal allowance | Deduction in the following season |
| --- | ---: |
| Up to 5% | 3 points |
| More than 5%, up to 10% | 6 points |
| More than 10%, within the 15% exception band | 9 points |

The financial baseline is captured when a career starts and lazily for any club that has not yet received a financial-season record. The Transfer Hub displays the current club's allowance, spending, hard ceiling and assessed next-season deduction.

**Current limitation:** the player/contract data model does not yet store salaries or club revenue. Therefore this implementation enforces transfer gross-spend and net-spend controls; it does not claim to enforce a wage-to-revenue ratio. A wage rule should be added only alongside a proper player wage/contract model.
