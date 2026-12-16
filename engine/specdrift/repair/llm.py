"""Claude-backed repair proposer (optional; needs `pip install specdrift[llm]` and credentials).

A manual tool-use loop rather than the SDK's beta tool runner, because the loop must
enforce a hard tool-call budget, stop the moment the verifier accepts a patch, and keep
a full trace for cost-per-accepted-repair accounting. The model never decides whether
a repair is good: `propose_patch` runs the verifier and reports its verdict back.
"""

from __future__ import annotations

import json
import os

from .tools import RepairToolbox, ToolBudgetExceeded

SYSTEM = """You repair documentation code examples that broke after a library upgrade.

You are given an example that ran on the OLD release and fails on the NEW release.
Find the smallest change that makes it run on the NEW release while producing exactly
the same printed output and the same top-level values as it did on the OLD release.

Rules:
- Never add, remove or edit an `assert` statement. A repair that touches assertions is rejected.
- Preserve semantics, not just "it runs": keyword arguments such as index handling matter.
- Use list_api_changes and get_signature before guessing. Submit candidates with propose_patch
  and read its verdict; if rejected, use the reasons to try again.
- When a patch is accepted, stop and reply with one sentence summarising the fix."""


class LLMProposer:
    name = "llm"

    def __init__(self, model: str = "claude-opus-5-5", max_turns: int = 8, effort: str = "high",
                 use_fallbacks: bool = True):
        import anthropic  # optional dependency

        self.client = anthropic.Anthropic()
        self.anthropic = anthropic
        self.model, self.max_turns, self.effort, self.use_fallbacks = model, max_turns, effort, use_fallbacks
        self.usage = {"input_tokens": 0, "output_tokens": 0, "requests": 0}

    @staticmethod
    def available() -> bool:
        try:
            import anthropic  # noqa: F401
        except ImportError:
            return False
        return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                    or os.path.isdir(os.path.expanduser("~/.config/anthropic")))

    def run(self, toolbox: RepairToolbox) -> dict:
        ex, fail = toolbox.example, toolbox.new_failure
        tools = [dict(s, strict=True) for s in toolbox.SCHEMAS]
        messages: list[dict] = [{"role": "user", "content": (
            f"Example `{ex.id}` (section: {ex.heading or 'n/a'}):\n```python\n{ex.code}```\n\n"
            f"On the NEW release it fails with {fail.exc_type} at line {fail.exc_line}: {fail.exc_message}\n"
            f"On the OLD release it printed {toolbox.old_reference.stdout!r} and produced top-level values "
            f"{[o[1] for o in toolbox.old_reference.observations]}.")}]
        outcome = {"status": "no_accepted_patch", "turns": 0}
        extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"} if self.use_fallbacks else {}
        for turn in range(self.max_turns):
            outcome["turns"] = turn + 1
            try:
                response = self.client.beta.messages.create(
                    model=self.model, max_tokens=16000, system=SYSTEM, tools=tools, messages=messages,
                    output_config={"effort": self.effort}, **extra)
            except self.anthropic.RateLimitError as exc:
                return {**outcome, "status": "rate_limited", "error": str(exc)}
            except self.anthropic.APIStatusError as exc:
                return {**outcome, "status": "api_error", "error": f"{exc.status_code}: {exc.message}"}
            except self.anthropic.APIConnectionError as exc:
                return {**outcome, "status": "connection_error", "error": str(exc)}
            self.usage["requests"] += 1
            self.usage["input_tokens"] += response.usage.input_tokens
            self.usage["output_tokens"] += response.usage.output_tokens

            if response.stop_reason == "refusal":
                return {**outcome, "status": "refused"}
            if response.stop_reason == "max_tokens":
                return {**outcome, "status": "max_tokens"}
            # Pass content back unchanged (thinking blocks included).
            messages.append({"role": "assistant", "content": response.content})
            if response.stop_reason == "pause_turn":
                continue
            calls = [b for b in response.content if b.type == "tool_use"]
            if not calls:
                break
            results = []
            for call in calls:
                try:
                    out = toolbox.dispatch(call.name, dict(call.input))
                    results.append({"type": "tool_result", "tool_use_id": call.id,
                                    "content": json.dumps(out, default=str)})
                except ToolBudgetExceeded as exc:
                    results.append({"type": "tool_result", "tool_use_id": call.id, "content": str(exc),
                                    "is_error": True})
                    messages.append({"role": "user", "content": results})
                    return {**outcome, "status": "tool_budget_exhausted"}
                except Exception as exc:  # report tool errors to the model; it can recover
                    results.append({"type": "tool_result", "tool_use_id": call.id, "content": repr(exc),
                                    "is_error": True})
            messages.append({"role": "user", "content": results})
            if any(chk.accepted for _, chk in toolbox.checks):
                outcome["status"] = "accepted"
                break
        return outcome
