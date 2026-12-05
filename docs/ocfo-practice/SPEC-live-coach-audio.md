# Spec — Live coach audio bridge (Mac + local Whisper)

**Status:** Experiment-ready (half-day)  
**Audience:** AIDM (CJ) — internal only  
**Parent:** [MOTIONS.md](./MOTIONS.md) · [SPEC-agent-led-loop.md](./SPEC-agent-led-loop.md)  
**Platform:** macOS · **ASR:** local only (no cloud Whisper)  
**Companion capture:** Granola remains system of record for what was said

---

## 1. Goal

Prove a **listen-only live coach** that:

1. Hears meeting audio from the laptop (system loopback),  
2. Transcribes **locally**,  
3. Helps the AIDM ask the **next catalog question** using `engagement_session_brief` + recent transcript,  
4. Does **not** write interview answers or gates to the engagement store from live ASR,  
5. Leaves **structuring to Granola export** after the call (Wave 2 ingest later).

**Pass bar:** Useful next-Q prompts during a dry-run; **zero** accidental engagement writes from live audio.

---

## 2. Non-goals (this experiment)

- AgentCall / bot admitted to Zoom/Meet/Teams  
- Cloud ASR (OpenAI Whisper API, Deepgram, etc.)  
- Auto `record_interview_answer` / `set_engagement_gate` from live text  
- Mic-only capture (misses remote speakers)  
- Production packaging as a Cursor skill (follow-on)  
- Wave 2 Granola ingest automation (manual paste/confirm is enough here)  
- TTS / agent speaking in the call  

---

## 3. Architecture (experiment)

```text
Meet / Zoom (Mac)
  → Multi-Output Device (Built-in Output + BlackHole 2ch)
  → capture from BlackHole (ffmpeg)
  → local Whisper (mlx-whisper preferred on Apple Silicon; else whisper.cpp)
  → .live_coach/<session>/transcript window files
  → AIDM in Cursor: brief(ENG) + last transcript window
  → coach suggests next catalog question (chat only)

After call
  → Granola export (authoritative)
  → manual structure into Motion A (CLI/ADK) — live transcript ignored for commits
```

| Signal | Allowed use |
| --- | --- |
| Live ASR | Coaching + scratch files under `.live_coach/` only |
| Granola | Only narrative that may become confirmed interview answers |
| Motion tools that **mutate** engagement interview/gates | **Forbidden** during live-coach session |

---

## 4. Prerequisites

### Hardware / OS

- Mac (Apple Silicon preferred)  
- Headphones recommended (reduces echo into capture)  
- Meet or Zoom desktop app  

### Software to install (AIDM machine — not committed as repo deps)

| Tool | Purpose | Notes |
| --- | --- | --- |
| [BlackHole 2ch](https://existential.audio/blackhole/) | Virtual loopback device | Install once; grant Mic if prompted |
| `ffmpeg` | Capture WAV/segment from BlackHole | `brew install ffmpeg` |
| `mlx-whisper` **or** `whisper.cpp` | Local ASR | Prefer MLX on M1/M2/M3/M4 |
| Granola | Authoritative notes/transcript | Already in use |
| Repo tools | `engagement_session_brief` via CLI/ADK | Already on `main` |

### Consent

Even with local capture and Granola: follow company + customer recording/consent rules. Dry-run may use an internal call with explicit OK.

---

## 5. Half-day experiment procedure

### Step 0 — Prep engagement (10 min)

```bash
cd /path/to/finance-ops-o2c
PYTHONPATH=. python scripts/run_ocfo_motion.py presales --client "DryRunCo" --owner "CJ"
# note ENG-id
PYTHONPATH=. python scripts/run_ocfo_motion.py brief --engagement ENG-...
```

Create local session dir (gitignored):

```bash
mkdir -p .live_coach/dryrun-001
echo "ENG-..." > .live_coach/dryrun-001/engagement_id.txt
```

### Step 1 — BlackHole + Multi-Output in Meet (20–40 min)

1. Install **BlackHole 2ch**.  
2. Open **Audio MIDI Setup** → `+` → **Create Multi-Output Device**.  
3. Check **Built-in Output** (or headphones) **and** **BlackHole 2ch**.  
4. Set Meet/Zoom speaker output to the **Multi-Output Device** (or set Mac system output to it for the test).  
5. Play a YouTube/Meet test tone; confirm you hear it **and** BlackHole shows input level (via Audio MIDI or a quick `ffmpeg` probe).

**Exit criteria:** You hear the call; BlackHole receives the same program audio.

### Step 2 — 5-minute capture → local Whisper → text (30–45 min)

From repo root (adjust device name if needed — list devices with `ffmpeg -f avfoundation -list_devices true -i ""`):

```bash
SESSION=.live_coach/dryrun-001
# Example: capture ~5 minutes from BlackHole (device index varies per Mac)
ffmpeg -f avfoundation -i ":BlackHole 2ch" -t 300 -ar 16000 -ac 1 "$SESSION/capture.wav"

# mlx-whisper example (Apple Silicon)
mlx_whisper "$SESSION/capture.wav" --model mlx-community/whisper-small-mlx -o "$SESSION" --output-format txt

# OR whisper.cpp equivalent → write $SESSION/capture.txt
```

Normalize coach window files:

```bash
# Rolling window used by coach (copy/tail last N lines is fine for v0)
cp "$SESSION"/*.txt "$SESSION/window.txt" 2>/dev/null || true
wc -l "$SESSION/window.txt"
head -c 500 "$SESSION/window.txt"
```

**Exit criteria:** `window.txt` contains recognizable speech from the 5-minute clip (not empty / not noise-only).

### Step 3 — Dry-run call: brief + window → next catalog question (30–45 min)

**Setup**

- Engagement `ENG-*` from Step 0  
- Second person or recorded mock answers optional; can be a solo dry-run narrating fake customer answers  
- Cursor (or ADK) open with practice repo context  

**Coach prompt** (also mirrored in [live-coach/COACH_PROMPT.md](./live-coach/COACH_PROMPT.md)):

1. Run `PYTHONPATH=. python scripts/run_ocfo_motion.py brief --engagement ENG-...`  
2. Paste **only** the last transcript window (`window.txt`, ~1–2 min of text).  
3. Instruct the agent:

```text
You are the AIDM live coach (listen-only).
Use engagement_session_brief / the brief JSON I paste + this transcript window.
Suggest the single next interview catalog question I should ask out loud.
If the window is thin, suggest a follow-up for owner / system / volume.
Do NOT call record_interview_answer, set_engagement_gate, rank, or draft tools.
Do NOT invent baselines or dollar figures.
Cite domain_id / process_id / question_id when possible.
```

4. AIDM asks that question in the call (or narrates).  
5. Refresh `window.txt` periodically (re-run short captures or append segments); re-brief as needed.

**Exit criteria:** At least **3** coach suggestions that map cleanly to catalog prompts (e.g. `o2c/cash-app q2`) and feel usable in a real discovery call.

### Step 4 — Afterward: ignore live text; structure from Granola only (20–30 min)

1. Export Granola notes/transcript for the dry-run (or simulated export).  
2. **Do not** copy `.live_coach/**` into `record_interview_answer`.  
3. Manually fill a few answers from **Granola only**:

```bash
PYTHONPATH=. python scripts/run_ocfo_motion.py interview --engagement ENG-... --process cash-app --answer "..."
```

4. Optionally `brief` again and confirm coverage moved from Granola-derived answers only.

**Exit criteria:** Engagement interview updates exist **only** from intentional Granola-sourced commands; live ASR files untouched as write input.

### Step 5 — Pass / fail bar (10 min)

| Check | Pass |
| --- | --- |
| BlackHole + Multi-Output | Remote/program audio captured |
| Local Whisper | Non-empty intelligible `window.txt` from 5-min capture |
| Coach quality | ≥3 next-Q suggestions aligned to catalog |
| No accidental writes | No live-ASR-driven `record_interview_answer` / gates; git/engagement diff only from Step 4 manual Granola path |
| Privacy posture | No cloud ASR used |

**Fail → stop:** Do not expand to customer calls or skill packaging until pass.

---

## 6. Scratch layout (gitignored)

```text
.live_coach/
  <session-id>/
    engagement_id.txt
    capture.wav          # optional retain; delete after experiment if sensitive
    capture.txt          # full local ASR
    window.txt           # last N minutes for coach
    coach_notes.md       # optional: pasted suggestions (still not ENG writes)
```

Repo `.gitignore` must include `.live_coach/`.

---

## 7. Safety rules (hard)

1. Live ASR never calls Motion **mutators** (`record_interview_answer`, `note_domain_skip`, `set_engagement_gate`, `set_engagement_primary_kit`, drafts).  
2. Read tools OK: `brief`, `advance`, `catalog`, `get_kit`, `list_kits`.  
3. No AgentCall join while Granola is the notetaker.  
4. Delete or encrypt `.live_coach` artifacts after the dry-run if they contain sensitive speech.  
5. Customer calls only after internal dry-run **pass** + consent clearance.

---

## 8. Acceptance (spec done vs experiment done)

### Spec acceptance (this PR)

- [x] This document checked in and linked from practice README + agent-led-loop next steps  
- [x] Coach prompt template under `docs/ocfo-practice/live-coach/`  
- [x] `.live_coach/` gitignored  

### Code acceptance (CI)

- [x] `finance_ops/practice/live_coach.py` — session/window + `suggest_next_question` (no ENG writes)  
- [x] Read-only tools: `live_coach_suggest_next_question`, `live_coach_read_window`, `live_coach_forbidden_mutators`  
- [x] CLI: `scripts/live_coach/run_live_coach.py` (`init` / `window` / `suggest` / `simulate`)  
- [x] `tests/test_live_coach.py` — pass bar (≥3 catalog suggestions, engagement unchanged)  
- [x] Fixture windows under `tests/fixtures/live_coach/`  

```bash
PYTHONPATH=. pytest -q tests/test_live_coach.py tests/test_live_coach_scoreboard.py
PYTHONPATH=. python scripts/live_coach/run_live_coach.py simulate --fixture-dir tests/fixtures/live_coach
PYTHONPATH=. python evals/live_coach/run_scoreboard.py
```

### Experiment acceptance (AIDM runs on Mac — not CI)

- [ ] Steps 1–5 executed (BlackHole + local Whisper feed `window.txt`)  
- [ ] Pass bar met on a real dry-run call  
- [ ] Short retro noted locally (do not commit secrets)

---

## 9. Eval ladder (success measure)

**Do not use raw meeting recordings as the primary CI gate.** Prefer the Copilot-style gold scoreboard:

| Layer | Measure | Command |
| --- | --- | --- |
| L0 | Unit / no ENG writes | `pytest tests/test_live_coach.py` |
| **L1 (primary)** | After each transcript segment, acceptable next catalog Q | `python evals/live_coach/run_scoreboard.py` |
| L2 | Same expects after local ASR on audio clips | Mac / optional later |
| L3 | Live BlackHole usefulness | Manual dry-run |

Details + gold scenario: [`evals/live_coach/EVAL.md`](../../evals/live_coach/EVAL.md).

Recording → assess “what should have been asked” is **L2/L3**; L1 is what tells you coach quality without mixing in ASR noise.

## 10. Next steps (after pass)

1. **Mac capture helper** — `scripts/live_coach/capture_blackhole.sh` start/stop + rolling `window.txt` via local mlx-whisper.  
2. **Cursor local-listen skill** wrapping capture + `run_live_coach.py suggest`.  
3. **Wave 2 Granola ingest** — `ingest_interview_notes` with DM confirm (live window still non-authoritative).  
4. Expand gold segments from real dry-run transcripts; only then score ASR windows (L2).  
5. Only then consider AgentCall for **demo/speak/screen-share**, not notes.

---

## 11. Open questions (resolve in retro)

- mlx-whisper vs whisper.cpp latency on your Mac?  
- Is Multi-Output stable for Meet + headphones?  
- Ideal window length (60s vs 120s) for next-Q quality?  
- Any false urge to commit live ASR answers (process fix)?  
