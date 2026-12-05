"""Live-coach segment eval scoreboard (transcript-first; audio later)."""

from evals.live_coach.checkers import summarize_scoreboard
from evals.live_coach.gold import load_gold

__all__ = ["load_gold", "summarize_scoreboard"]
