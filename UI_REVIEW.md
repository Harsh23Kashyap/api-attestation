# Application verification

Native Chrome checks covered all 192 cases across all four policies: 768 explicitly asserted case-title and decision views. One-call existence control reveals exactly one saved call. The two-call review replay terminates at 2/2 with Next disabled. Notes save locally; an actual downloaded JSON for `itertools.comprese` exactly matches the saved case, all three source calls, cohort hash, selected review policy and note (private export proof retained).

Six native lookup edge cases and empty-filter recovery were checked during the inputs-only stage. The completed result chart and four-policy controls were visually checked. A stale pending-data cache was observed and fixed with a no-store request. Native repeated checks then showed the completed finding.

Scoped axe audit of the completed default page: zero violations, 44 passing rules, eight contrast nodes needing manual inspection. The theme-toggle audit returned the same numbers, but the private iframe's expected Light-view label was not observed; do not treat that attempt as a proven dark-mode audit. A later responsive viewport request reported 1200px rather than the requested 390px; that completed-page attempt is inconclusive. Earlier inputs-only 320/390px large-text checks are historical, not final-result responsive certification. Temporary viewport and text settings were reset.

Remaining manual gaps: spoken screen reader, OS reduced-motion emulation, browser 200% zoom, final-result phone/tablet viewport, exhaustive color/contrast study, and real missing-data recovery. Automated rules are not a spoken screen-reader audit. The finite saved-call animation does not imply live inference.
