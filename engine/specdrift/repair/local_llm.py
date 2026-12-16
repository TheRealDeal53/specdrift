"""Repair proposer on a local model served by Ollama, orchestrated with LangChain.

Same contract as the Claude proposer (`run(toolbox) -> outcome`, `.usage`), so RepairAgent can use
either. Small local models often answer in prose instead of calling a tool, or call one with bad
arguments, so the loop has three recovery paths, each counted in the outcome:

  1. transport retry   - `.with_retry()` on the chat model (Ollama timeouts, connection resets)
  2. model fallback    - `.with_fallbacks()` to a second local model when the primary keeps erroring
  3. text fallback     - when a reply has no usable tool call, pull a ```python block out of the prose
                         and submit it through propose_patch, exactly as a tool call would

The verifier still decides; the model never judges its own patch.
"""
from __future__ import annotations

import json
import re
import time

from .llm import SYSTEM
from .tools import RepairToolbox, ToolBudgetExceeded

CODE_BLOCK = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.S)


def _openai_tools(schemas) -> list[dict]:
    return [{"type": "function", "function": {"name": s["name"], "description": s["description"],
                                              "parameters": s["input_schema"]}} for s in schemas]


class LangChainOllamaProposer:
    name = "local-llm"

    def __init__(self, model: str = "qwen2.5:7b", fallback_model: str | None = "qwen2.5-coder:1.5b",
                 max_turns: int = 4, base_url: str = "http://localhost:11434", recovery: bool = True):
        from langchain_ollama import ChatOllama

        def chat(m):
            return ChatOllama(model=m, base_url=base_url, temperature=0, num_ctx=8192, num_predict=1024)

        self.model_name, self.recovery, self.max_turns = model, recovery, max_turns
        tools = _openai_tools(RepairToolbox.SCHEMAS)
        primary = chat(model).bind_tools(tools)
        if recovery:
            primary = primary.with_retry(stop_after_attempt=2)
            if fallback_model:
                primary = primary.with_fallbacks([chat(fallback_model).bind_tools(tools).with_retry(stop_after_attempt=2)])
        self.chain = primary
        self.usage = {"input_tokens": 0, "output_tokens": 0, "requests": 0, "seconds": 0.0}

    def _invoke(self, messages):
        t0 = time.perf_counter()
        msg = self.chain.invoke(messages)
        self.usage["seconds"] += time.perf_counter() - t0
        self.usage["requests"] += 1
        um = getattr(msg, "usage_metadata", None) or {}
        self.usage["input_tokens"] += um.get("input_tokens", 0)
        self.usage["output_tokens"] += um.get("output_tokens", 0)
        return msg

    def run(self, toolbox: RepairToolbox) -> dict:
        from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

        ex, fail = toolbox.example, toolbox.new_failure
        messages = [SystemMessage(SYSTEM + "\nCall tools by name. Put the complete repaired example in propose_patch.code."),
                    HumanMessage(f"Example `{ex.id}`:\n```python\n{ex.code}```\n\nOn the NEW release it fails with "
                                 f"{fail.exc_type} at line {fail.exc_line}: {fail.exc_message}\nOn the OLD release it "
                                 f"printed {toolbox.old_reference.stdout[-800:]!r}.")]
        out = {"status": "no_accepted_patch", "turns": 0, "tool_patches": 0, "text_fallback_patches": 0,
               "bad_tool_calls": 0, "errors": []}
        for turn in range(self.max_turns):
            out["turns"] = turn + 1
            try:
                msg = self._invoke(messages)
            except Exception as exc:  # every retry and fallback model failed
                out["errors"].append(repr(exc)[:300])
                out["status"] = "model_error"
                break
            messages.append(msg)
            calls = list(getattr(msg, "tool_calls", []) or [])
            if calls:
                for call in calls:
                    args = call.get("args") or {}
                    if call["name"] == "propose_patch" and not isinstance(args.get("code"), str):
                        out["bad_tool_calls"] += 1
                        messages.append(ToolMessage("error: propose_patch needs a 'code' string with the full example",
                                                    tool_call_id=call["id"]))
                        continue
                    try:
                        res = toolbox.dispatch(call["name"], {k: v for k, v in args.items()
                                                              if k in ("symbol", "release", "query", "k", "code", "rationale")})
                        if call["name"] == "propose_patch":
                            out["tool_patches"] += 1
                    except ToolBudgetExceeded as exc:
                        out["status"] = "tool_budget_exhausted"
                        return out
                    except Exception as exc:
                        out["bad_tool_calls"] += 1
                        res = {"error": repr(exc)[:300]}
                    messages.append(ToolMessage(json.dumps(res, default=str)[:4000], tool_call_id=call["id"]))
            elif self.recovery and (m := CODE_BLOCK.search(str(msg.content))):
                # Text fallback: the model wrote the patch in prose instead of calling the tool.
                try:
                    res = toolbox.dispatch("propose_patch", {"code": m.group(1), "rationale": "text fallback"})
                except ToolBudgetExceeded:
                    out["status"] = "tool_budget_exhausted"
                    return out
                out["text_fallback_patches"] += 1
                messages.append(HumanMessage("Verifier result for that code: " + json.dumps(res, default=str)[:3000]
                                             + "\nIf it was rejected, fix it and try again."))
            else:
                messages.append(HumanMessage("Call a tool: inspect the API with list_api_changes/get_signature, "
                                             "or submit the full repaired example with propose_patch."))
            if any(chk.accepted for _, chk in toolbox.checks):
                out["status"] = "accepted"
                break
        return out
