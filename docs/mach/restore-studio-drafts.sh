#!/usr/bin/env bash
# Recreates the Product Studio drafts (project, 5 epics, 16 draft slices with drafted answers)
# from docs/epics.md in a fresh session. Product Studio keeps drafts in a git-ignored folder,
# so a new cloud container starts without them. Safe to run once; it approves nothing.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
S="python3 .claude/skills/mach-product-studio/scripts/studio.py"
if $S status | grep -q '"slice_id": "SLICE-001"'; then echo "Drafts already exist; nothing to do."; exit 0; fi
$S project init --id feed --name "Feed" \
  --vision "A home-screen reading feed I open instead of Instagram or Reddit: the best and newest from sources I trust, reshuffled all day, with a clear bottom." \
  --outcome "The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days." \
  --outcome "The reader's combined Instagram and Reddit time drops by half within four weeks." \
  --outcome "Each visit leads with something new and ends naturally within a few minutes." >/dev/null
$S prd import docs/epics.md >/dev/null
$S prd map PRD-01 --from docs/mach/prd-01-map.json >/dev/null
R="Owner asked to convert docs/epics.md into MACH epics and slices"
$S prd settle PRD-01 --section 1 --as out-of-scope --reason "Document header and ordering notes; $R" >/dev/null
for pair in 2:M1 7:M5 11:M8 16:M12; do $S prd settle PRD-01 --section "${pair%%:*}" --as "slice:${pair##*:}" --reason "$R" >/dev/null; done
$S prd settle PRD-01 --section 23 --as later --reason "Phase 2 items are reserved, not scheduled" >/dev/null
$S prd apply PRD-01 >/dev/null
for i in $(seq 1 16); do $S prd draft "SLICE-$(printf %03d "$i")" --from "docs/mach/answers/M$i.draft.json" >/dev/null; done
echo "Restored: 5 epics, 16 draft slices with drafted answers. Next: /mach-product-studio continue SLICE-001"
