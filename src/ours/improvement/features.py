"""Turn one decision trace into calibration features.

Feature groups (used for the ablation; each group adds to the previous ones):

  G0  baseline      the reference system's own confidence score
  G1  signals       final sufficiency, chunk agreement, grounding, contradiction,
                    number of unsupported claims
  G2  process       how the system got there: retrieval rounds, recoveries, mode changes,
                    generator 'no evidence' rounds, sufficiency trajectory, ambiguity flag,
                    question language, latency
  G3  answer text   does the answer actually answer? hand-written hedge / non-answer
                    phrases, answer length, number of citations
  G4  self-check    one cheap LLM call per answer (no gold answer): "does this answer
                    actually answer the question?" yes / partly / no

G0-G3 are read from the saved trace (no extra calls). G4 needs selfcheck.json from the
run notebook; without it the feature is neutral (0.5).

The hedge list in G3 was written after looking at the Step 1 failures, so the ablation
also reports a ladder WITHOUT it (G0+G1+G2+G4) to show the result does not depend on it.
"""
from __future__ import annotations

import re

# Phrases that signal the 'answer' is really a non-answer (Step 1, Q10/Q12/Q20).
_HEDGES = [
    r"do(?:es)? not (?:contain|mention|provide|give|specify|state|include|say|identify|describe|cover)",
    r"no (?:specific |explicit |direct )?(?:information|mention|data|details|evidence)",
    r"not (?:clearly |explicitly )?(?:stated|mentioned|specified|provided|available|covered)",
    r"(?:cannot|can't|unable to) (?:determine|confirm|find|identify|answer)",
    r"(?:only )?partially (?:covers?|answer)",
    r"the (?:provided |available )?(?:chunks|evidence|context|sources) (?:do not|don't|does not)",
    r"unclear",
    r"insufficient",
]
_HEDGE_RE = [re.compile(p, re.I) for p in _HEDGES]

GROUPS = {
    "G0": ["base_conf"],
    "G1": ["suff", "agree", "ground", "contra", "n_unsupported"],
    "G2": ["n_retrieve", "n_recover", "mode_changed", "n_no_evidence", "suff_first",
           "suff_gain", "ambiguous", "lang_de", "latency_s"],
    "G3": ["n_hedges", "has_hedge", "answer_len_log", "n_citations"],
    "G4": ["selfcheck"],
}
G2 = GROUPS["G2"] + ["ret_jaccard", "cite_share"]
GROUPS["G2"] = G2
# Run consistency (baseline / extension, NOT part of the main mechanism): agreement of this
# answer with the answers of the other runs of the same question. Needs several runs per
# question at answer time, i.e. about 3x the cost. Filled in by step3.load_rows.
GROUPS["C"] = ["consistency"]

SELFCHECK_SCORE = {"yes": 1.0, "partly": 0.5, "no": 0.0}


def _steps(trace, name):
    return [s for s in trace.get("timeline", []) if s.get("step") == name]


def _jaccard(a, b):
    a, b = set(a or []), set(b or [])
    return len(a & b) / len(a | b) if (a or b) else 1.0


def features(trace: dict, selfcheck: dict | None = None) -> dict:
    fin = trace.get("final", {}) or {}
    sig = fin.get("signals") or {}
    analyses = [s.get("signals", {}) for s in _steps(trace, "analyze")]
    verifies = _steps(trace, "verify")
    gens = _steps(trace, "generate")
    rets = _steps(trace, "retrieve")
    prof = trace.get("profile", {}) or {}
    ans = fin.get("answer") or ""
    suff_series = [a.get("sufficiency", 0.0) or 0.0 for a in analyses] or [0.0]
    last_v = verifies[-1] if verifies else {}
    hedges = sum(len(r.findall(ans)) for r in _HEDGE_RE)
    t_ms = max([s.get("t_ms", 0) or 0 for s in trace.get("timeline", [])] + [0])
    import math

    return {
        "base_conf": float(fin.get("confidence") or 0.0),
        "suff": float(sig.get("sufficiency", suff_series[-1]) or 0.0),
        "agree": float(sig.get("chunk_agreement", 0.0) or 0.0),
        "ground": float(sig.get("grounding", last_v.get("grounding_score") or 0.0) or 0.0),
        "contra": float(sig.get("contradiction", last_v.get("contradiction_score") or 0.0) or 0.0),
        "n_unsupported": float(len(last_v.get("unsupported_claims") or [])),
        "n_retrieve": float(len(rets)),
        "n_recover": float(len(_steps(trace, "recover"))),
        "mode_changed": float(len({r.get("mode") for r in rets}) > 1),
        "n_no_evidence": float(sum(1 for g in gens if g.get("evidence_found") is False)),
        "suff_first": float(suff_series[0]),
        "suff_gain": float(suff_series[-1] - suff_series[0]),
        "ambiguous": float(bool(prof.get("ambiguity_flag"))),
        "lang_de": float(prof.get("lang") == "de"),
        "latency_s": float(t_ms) / 1000.0,
        "n_hedges": float(hedges),
        "has_hedge": float(hedges > 0),
        "answer_len_log": math.log1p(len(ans.split())),
        "n_citations": float(len(fin.get("citations") or [])),
        "ret_jaccard": _jaccard(rets[0].get("top_ids"), rets[-1].get("top_ids")) if rets else 1.0,
        "cite_share": (len(set(fin.get("citations") or []) & set(rets[-1].get("top_ids") or []))
                       / max(1, len(rets[-1].get("top_ids") or []))) if rets else 0.0,
        "selfcheck": SELFCHECK_SCORE.get((selfcheck or {}).get("answers_question"), 0.5),
    }


LADDERS = {
    "G1": ["G0", "G1"],
    "G2": ["G0", "G1", "G2"],
    "G3": ["G0", "G1", "G2", "G3"],
    "G4": ["G0", "G1", "G2", "G3", "G4"],
    "noHedge": ["G0", "G1", "G2", "G4"],      # without the hand-written hedge list
    "SC": ["G4"],                               # baseline: the self-check alone
    "CONS": ["C"],                              # baseline: run consistency alone
    "G4C": ["G0", "G1", "G2", "G3", "G4", "C"],  # extension: full mechanism + consistency
}


def token_jaccard(a: str, b: str) -> float:
    """Word-overlap similarity of two answers (lower-cased, punctuation stripped)."""
    ta = set(re.findall(r"\w+", (a or "").lower()))
    tb = set(re.findall(r"\w+", (b or "").lower()))
    return len(ta & tb) / len(ta | tb) if (ta or tb) else 0.0


def columns(ladder: str) -> list[str]:
    """Feature names for one rung of the ablation ladder (see LADDERS)."""
    out = []
    for g in LADDERS[ladder]:
        out += [c for c in GROUPS[g] if not (ladder == "noHedge" and c in ("n_hedges", "has_hedge"))]
    return out
