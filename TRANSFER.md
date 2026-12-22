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

## Agreed transfer-market roadmap

The user approved this phased plan:

1. **Career shortlist screen** — completed.
2. **Permanent player sales** — implemented; user should manually test this before moving on.
3. **Outgoing loans** — offer a player for loan, negotiate/accept, and register the loan.
4. **Loan recalls and monitoring** — recall mechanics and monitoring of active loans.
5. **AI transfer market** — other clubs buy, sell, loan, and recall players.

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
3. Offers should arrive over subsequent in-game days.
4. The user should be able to accept, reject, or negotiate/counter the fee.
5. Transfers should complete only during appropriate transfer windows.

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

Latest recorded branch head: `92f5d9328464c5d8aa38517ad90bea635fdf180e`

Pull commands:
```bash
git checkout feature/career-permanent-player-sales
git pull origin feature/career-permanent-player-sales
```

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
6. After code changes, report exactly what changed, the branch, commit SHA, and pull command. Clearly disclose any tests/builds that were not run.
7. Update this document when transfer-market architecture, phase status, branch names, key commits, or agreed behaviour changes. Keep it as the durable handoff source for future context windows.
