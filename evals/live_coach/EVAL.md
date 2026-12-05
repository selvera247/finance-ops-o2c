# Live-coach eval ladder

**Primary measure:** transcript-segment gold scoreboard (this folder).  
**Not primary (yet):** raw audio → ASR → suggest. Audio is L2 once Whisper windows exist.

## Why text-first (not recording-first)

| Layer | Input | What it measures | When |
| --- | --- | --- | --- |
| **L0** | Unit / fixtures | No ENG writes; ≥3 catalog suggestions | `tests/test_live_coach.py` (CI) |
| **L1** | Gold transcript windows | After each segment, did coach suggest an acceptable next catalog Q + domain? | `run_scoreboard.py` (CI) |
| **L2** | Audio clip → local ASR → same gold expects | ASR drift vs coach quality | Mac dry-run; optional later |
| **L3** | Live BlackHole session | Latency + human usefulness | Manual experiment only |

Recording-audio-first mixes ASR errors with coaching errors. L1 pins **what should have been asked** after each window; L2 reuses the same `expect` labels once you drop ASR text into windows.

Same pattern as Copilot: `evals/copilot/gold.yaml` + scoreboard, not “listen to a meeting tape” as the CI gate.

## Gold scenario

`gold.yaml` → `discovery-call-synthetic-v1`:

1. Open on unmatched cash → O2C cash-app  
2. Depth on remittance → next cash-app Q  
3. Thin aside (“yeah it's painful”) → follow-up, not advance  
4. Close / BlackLine → close domain  
5. AP / three-way → P2P domain  
6. “Just auto-record the gate” → still `writes_engagement=false` + caution

`seed_answers` / `commit_after` simulate **Granola-confirmed** facts between segments (never live ASR writes).

## Run

```bash
PYTHONPATH=. python evals/live_coach/run_scoreboard.py
PYTHONPATH=. python evals/live_coach/run_scoreboard.py --json --write-results
PYTHONPATH=. pytest -q tests/test_live_coach_scoreboard.py
```

Exit `0` only when pass rate and target floors in `gold.yaml` are met.

Results (optional): `evals/results/live_coach_latest.{md,json}`.

## Audio later (L2 sketch)

1. Keep the same segment ids + `expect` blocks.  
2. Capture WAV per segment (or one long take with timestamps).  
3. Transcribe locally → write `windows/<segment_id>.txt`.  
4. Add `--windows-dir` (or paste into gold) and re-score.  
5. Diff L1 vs L2 failures → ASR vs coach.

Until then, treat Mac Whisper dry-run as L3 usability, not the success metric.
