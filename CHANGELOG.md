# Coaster Manager v1.1.11 — changes since v1.1.5

## November compatibility work

| Version | Change |
| --- | --- |
| v1.1.6 | Mapped 11 native functions for the November 20 Windows update. Updated the ECPTrackRide closure aliases and preflight listener owner for the new IL2CPP metadata. |
| v1.1.7 | Replaced fixed instruction offsets with bounded verification of world-space Transform getter calls. Added scoped managed-signature discovery and a typed snapshot/revert fallback with the existing entity, queue and post-write checks. |
| v1.1.8 | Verified resolved indirect getter targets, including distinct slots that resolve to the same expected world getters. Local-space and ambiguous pairs still fail validation. |
| v1.1.9 | Extended orientation verification to one directly called helper, restoring the shared snapshot proof for Save Template and Build Template. |
| v1.1.10 | Restored guarded native AutoFinish on the November game build. |

## v1.1.11 — December compatibility release

- Updated the AutoFinish compatibility entry for the December beta and public builds. Automatic completion still requires the exact placed station. Right-click remains the manual fallback.
- Updated the native tint setter compatibility entry. Saved colours apply after track verification, which now begins one callback earlier to reduce the flash of default colour.
- Updated native entry and exit arrow cleanup so station arrows clear after successful import.
- The published queue fix allows exact DonationCollected, AnalysisRoom.Update and Exhibit.KnowledgeChanged notifications alongside MuseumEvent.StatChanged. Queue order and the existing track verification path are preserved.
- Updated the isolated preview track-section method guard so Save Template can identify the selected coaster's renderers and publish its layout, name and screenshot together.
- Removed temporary save-validation popup diagnostics and snapshot dumps from the release. Save validation still checks native support validity.
- Retained the v1.1.5 performance and shared UI asset caching changes.


## v1.1.5 — 20 November 2026
- Performance: throttled idle Save Template UI discovery and cached reusable UI icon/tooltip assets.
- Regression avoidance: reverted the experimental unordered discovery that broke Save Template buttons.
- Verified working Save Template, reduced perceived menu refresh hitches, and improved FPS in user testing.
- Kept all original coaster template, pricing, spline/statistics and Workshop behaviour.
- Release packaging uses the exact user-tested executable; no loader or game binaries included.

## v1.1.0 — 17 November 2026
- November game native compatibility maps and guards, automatic placement, post-build spline/statistic refresh, correct total prices including station, supports and decorations, and full-priced Workshop descriptions.
