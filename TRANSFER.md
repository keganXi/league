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

### Manager-led loan suggestions — decision confirmed

The user has decided that the **manager should proactively identify and suggest players for loan**. Suggestions must not depend on the user opening the squad screen.

The manager should assess factors such as:
- Expected playing time and likely role in the squad.
- Age and development needs.
- Squad depth and competition in the player's positions.
- Whether the player is a development prospect or surplus to requirements.

Treat this as an agreed product requirement when implementing loan recommendations. The manager recommends; the user retains control over whether to offer the player out, unless the user later specifies otherwise.

## Agreed implementation roadmap

The user approved this phased plan:

1. **Transfer centre UI and existing shortlist integration** — completed in the initial implementation.
2. **List players for permanent transfer and receive offers** — implemented; user should manually test this before moving on.
3. **Loan offers, acceptance and registration** — not started.
4. **Recall mechanics and loan monitoring** — not started.
5. **AI club transfer and loan activity** — not started.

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
5. Treat immediate offer generation as temporary until the user asks for the realistic time-based AI market.
6. Follow the confirmed manager-led loan suggestion behaviour: the manager proactively identifies suitable loan candidates using expected playing time, age, development needs and squad depth.
7. Enforce the confirmed transfer windows: summer lasts 4 gameweeks and January lasts 3 gameweeks, using Career Mode gameweek progression.
8. After code changes, report exactly what changed, the branch, commit SHA, and pull command. Clearly disclose any tests/builds that were not run.
9. Update this document when transfer-market architecture, phase status, branch names, key commits, or agreed behaviour changes. Keep it as the durable handoff source for future context windows.
