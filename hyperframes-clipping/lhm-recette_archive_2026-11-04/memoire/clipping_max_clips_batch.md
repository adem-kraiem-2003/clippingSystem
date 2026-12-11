---
name: clipping-max-clips-batch
description: "User wants the maximum number of potentially viral clips per source and batch processing, not one best clip"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 322cbfae-adb3-4c01-bf47-70469447591f
  modified: 2026-09-30T18:49:44.051Z
---

The clipping pipeline should propose as many viable clips per source as it can find and let the user approve them in bulk. The user said: no need to choose a single clip, sometimes they edit all of them.

**Why:** the goal is volume of potentially viral Shorts per long video (the campaign pays per clip and views, see [[clipping-campaign-curious-mike]]).

**How to apply:** in clip-analyze, rank clips into quality tiers (A = 8 and up, B = 7, C = 6 and below) and present them by tier; approve by tier, by IDs or all; make batch commands run without per-clip prompts. The 2026-09-30 Trae Young plan was built this way (48 clips, tiers A+B approved). Not built yet: `approve --min-quality`, `plan show --by-quality`, an extract summary, and the clip-analyze max-mode rewrite (plan file `synthetic-honking-badger.md`). See [[clipping-system]].
