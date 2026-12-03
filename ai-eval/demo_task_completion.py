"""Demo: DeepEval TaskCompletionMetric, judged by Claude, on the Financial Demo money-transfer flow.

Place this file at  ai-eval/demo_task_completion.py  (repo root = the folder with conftest.py).

What it does, per run:
  1. Opens a NEW conversation (new synthetic sender id).
  2. Reads that sender's random mock data (known recipients, bank balance) with the repo's own approved texts.
  3. Drives a transfer: request -> recipient -> amount -> confirmation, wrapped in a DeepEval trace.
  4. Asks the Claude judge: "did the outcome in the trace achieve the task?"  (DeepEval TaskCompletionMetric)
  5. Saves the transcript and the verdict under ai-eval/artifacts/ and ai-eval/results/.

Modes (combine as needed):
  (default)           live Rasa bot (FIN_DEMO_BOT_URL) + real Claude judge (ANTHROPIC_API_KEY)
  --offline           no bot needed: a tiny SIMULATED bot. Plumbing demo only, not evidence about the real bot.
  --judge ollama      local model served by Ollama (no API key, nothing leaves your machine). See Ollama notes below.
  --stub-judge        no API call: fixed placeholder scores. Checks DeepEval wiring only, NOT an evaluation.
  --negative-control  the customer cancels at the confirmation, so a sound judge should score LOW.

Examples:
  python ai-eval/demo_task_completion.py --offline --stub-judge          # zero setup, wiring check
  python ai-eval/demo_task_completion.py --offline                       # real judge, simulated bot
  python ai-eval/demo_task_completion.py --offline --negative-control    # judge should score low
  python ai-eval/demo_task_completion.py --runs 3                        # live bot, real judge
  python ai-eval/demo_task_completion.py --offline --judge ollama --ollama-model llama3.1:8b   # local judge

Ollama notes: run `ollama list` for your model names; or set OLLAMA_MODEL / OLLAMA_HOST / OLLAMA_NUM_CTX in .env.
A small local model follows strict JSON less reliably than Claude, so expect more BLOCKED runs. The project standard
(CLAUDE.md) names Claude as the approved judge: treat Ollama scores as demo evidence until the swap is approved and calibrated.

Exit code: 0 threshold met | 1 threshold not met | 2 blocked (judge/bot/environment error, never a pass).

DEMO VALUES: --threshold and --min-pass-rate below are NOT approved acceptance thresholds. In the real project they
come from the approved AI Evaluation Specification (CLAUDE.md), never from this script.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import secrets
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Protocol

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # lets the demo reuse tests.utils (approved texts) without changing pytest.ini

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
load_dotenv(ROOT / "ai-eval" / ".env")
os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "YES")

import deepeval  # noqa: E402
from deepeval.dataset import EvaluationDataset, Golden  # noqa: E402
from deepeval.evaluate.configs import AsyncConfig  # noqa: E402
from deepeval.metrics import TaskCompletionMetric  # noqa: E402
from deepeval.metrics.task_completion.schema import TaskAndOutcome, TaskCompletionVerdict  # noqa: E402
from deepeval.models import DeepEvalBaseLLM  # noqa: E402
from deepeval.test_case import ToolCall  # noqa: E402
from deepeval.test_run import global_test_run_manager  # noqa: E402
from deepeval.tracing import observe, update_current_trace  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from tests.utils.financial_demo_text import FinancialDemoTexts  # noqa: E402

TC_ID = "DEMO-TC-TRANSFER"
ARTIFACTS = ROOT / "ai-eval" / "artifacts" / TC_ID
RESULTS = ROOT / "ai-eval" / "results"
SENDER_PREFIX = "qa-probe-"  # same convention as tests/pages/financial_demo/bot_api.py
SMALL_AMOUNT_CAP = Decimal(25)
JUDGE_MAX_TOKENS = 4096
BOT_TIMEOUT_SECONDS = 60
OLLAMA_TIMEOUT_SECONDS = 600  # a local model can be slow on the first call (model load)
DEFAULT_OLLAMA_HOST = "http://localhost:11434"
DEFAULT_OLLAMA_NUM_CTX = 8192  # Ollama's default window is small and silently truncates long prompts

# A fixed, data-independent task: the recipient and amount are random per sender, so the goal is stated generically.
TASK = (
    "Transfer a whole-dollar amount below the bank balance to a known recipient from the customer's bank account, "
    "and confirm to the customer that the transfer was recorded."
)

# Button clicks are sent as payloads (what chat.html sends). ASSUMPTION to verify on your bot: Yes = /affirm, No = /deny.
YES, NO = "/affirm", "/deny"
BUTTON_LABEL = {YES: 'clicked the button "Yes"', NO: 'clicked the button "No, cancel the transaction"'}


# --------------------------------------------------------------------------------------------------- judge models
class JudgeError(RuntimeError):
    """The judge could not produce a usable verdict. Always reported as Blocked, never as a pass."""


class ClaudeJudge(DeepEvalBaseLLM):
    """Claude through the Anthropic API as a DeepEval custom model (CLAUDE.md: 'Claude judge').

    No temperature/top_p/top_k. Effort is explicit. The verdict is structured JSON. stop_reason is always checked.
    """

    def __init__(self) -> None:
        self.model_id = os.getenv("AI_JUDGE_MODEL", "claude-opus-5-5")
        self.effort = os.getenv("AI_JUDGE_EFFORT", "high")
        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.served_models: set[str] = set()
        super().__init__(self.model_id)

    def load_model(self):  # type: ignore[no-untyped-def]
        import anthropic

        return anthropic.Anthropic()  # key from ANTHROPIC_API_KEY or an `ant auth login` profile

    def get_model_name(self) -> str:
        return self.model_id

    def generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: object):  # type: ignore[no-untyped-def]
        from anthropic import transform_schema

        output_config: dict[str, object] = {"effort": self.effort}
        if schema is not None:
            output_config["format"] = {"type": "json_schema", "schema": transform_schema(schema)}
        response = self.model.messages.create(
            model=self.model_id,
            max_tokens=JUDGE_MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
            output_config=output_config,
        )
        self.calls += 1
        self.input_tokens += response.usage.input_tokens
        self.output_tokens += response.usage.output_tokens
        self.served_models.add(response.model)
        if response.stop_reason != "end_turn":  # refusal, max_tokens, ... -> error, never a pass
            raise JudgeError(f"The judge stopped with stop_reason={response.stop_reason!r}")
        text = "".join(block.text for block in response.content if block.type == "text").strip()
        if schema is None:
            return text
        try:
            return schema.model_validate_json(text)
        except ValueError as error:
            raise JudgeError("The judge returned output that does not match the expected schema") from error

    async def a_generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: object):  # type: ignore[no-untyped-def]
        return await asyncio.to_thread(self.generate, prompt, schema)


class OllamaJudge(DeepEvalBaseLLM):
    """A local model served by Ollama as a DeepEval custom model. No API key; the data never leaves your machine.

    Structured output uses Ollama's `format` (JSON schema). Anything but a clean, complete answer is a JudgeError.
    """

    def __init__(self, model_id: str | None, host: str, num_ctx: int) -> None:
        self.host = host.rstrip("/")
        self.num_ctx = num_ctx
        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.served_models: set[str] = set()
        if not model_id:
            installed = ", ".join(self._installed_models()) or "none found"
            raise JudgeError(f"No Ollama model chosen. Set OLLAMA_MODEL or --ollama-model. Installed models: {installed}")
        self.model_id = model_id
        super().__init__(model_id)

    def _request(self, path: str, payload: dict | None = None) -> dict:
        request = urllib.request.Request(
            f"{self.host}{path}",
            data=None if payload is None else json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="GET" if payload is None else "POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=OLLAMA_TIMEOUT_SECONDS) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:  # e.g. 404 = model not pulled
            raise JudgeError(f"Ollama answered HTTP {error.code} for {path}: {error.read().decode(errors='replace')[:200]}") from error
        except (urllib.error.URLError, TimeoutError) as error:
            raise JudgeError(f"Ollama is not reachable at {self.host}. Start it (`ollama serve`) or fix OLLAMA_HOST.") from error

    def _installed_models(self) -> list[str]:
        try:
            return [m["name"] for m in self._request("/api/tags").get("models", [])]
        except JudgeError:
            return []

    def load_model(self):  # type: ignore[no-untyped-def]
        return self

    def get_model_name(self) -> str:
        return self.model_id

    def generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: object):  # type: ignore[no-untyped-def]
        payload: dict[str, object] = {
            "model": self.model_id,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0, "num_ctx": self.num_ctx},  # sampling settings are fine for a local model
        }
        if schema is not None:
            payload["format"] = schema.model_json_schema()
        body = self._request("/api/chat", payload)
        self.calls += 1
        prompt_tokens, output_tokens = body.get("prompt_eval_count", 0), body.get("eval_count", 0)
        self.input_tokens += prompt_tokens
        self.output_tokens += output_tokens
        self.served_models.add(body.get("model", self.model_id))
        if body.get("done_reason") not in (None, "stop"):
            raise JudgeError(f"The Ollama model stopped with done_reason={body.get('done_reason')!r}")
        if prompt_tokens >= self.num_ctx - 16:  # the prompt filled the window, so Ollama probably cut it
            raise JudgeError(f"The prompt used {prompt_tokens} tokens of the {self.num_ctx} window and may be truncated. Raise OLLAMA_NUM_CTX.")
        text = re.sub(r"<think>.*?</think>", "", body.get("message", {}).get("content", ""), flags=re.DOTALL).strip()
        if schema is None:
            return text
        try:
            return schema.model_validate_json(text)
        except ValueError as error:
            raise JudgeError(f"The Ollama model returned output that does not match the schema: {text[:200]!r}") from error

    async def a_generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: object):  # type: ignore[no-untyped-def]
        return await asyncio.to_thread(self.generate, prompt, schema)


class StubJudge(DeepEvalBaseLLM):
    """NO API CALL. Returns a fixed placeholder score so you can check the DeepEval wiring offline. Not an evaluation."""

    served_models: set[str] = {"stub-judge"}
    calls = input_tokens = output_tokens = 0

    def __init__(self) -> None:
        super().__init__("stub-judge")

    def load_model(self):  # type: ignore[no-untyped-def]
        return self

    def get_model_name(self) -> str:
        return "stub-judge"

    def generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: object):  # type: ignore[no-untyped-def]
        self.calls += 1
        if schema is TaskAndOutcome:
            return TaskAndOutcome(task=TASK, outcome="STUB: the real judge would describe the trace here")
        if schema is TaskCompletionVerdict:
            return TaskCompletionVerdict(verdict=1.0, reason="STUB placeholder, not a real judgement")
        raise JudgeError(f"The stub judge does not know the schema {schema}")

    async def a_generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: object):  # type: ignore[no-untyped-def]
        return self.generate(prompt, schema)


# ------------------------------------------------------------------------------------------------------- bots
class Bot(Protocol):
    def send(self, sender: str, message: str) -> list[str]: ...


class RasaBot:
    """The real bot, through its REST webhook (same endpoint as tests/pages/financial_demo/bot_api.py)."""

    def __init__(self, bot_url: str) -> None:
        self.webhook_url = f"{bot_url.rstrip('/')}/webhooks/rest/webhook"

    def send(self, sender: str, message: str) -> list[str]:
        request = urllib.request.Request(
            self.webhook_url,
            data=json.dumps({"sender": sender, "message": message}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=BOT_TIMEOUT_SECONDS) as response:
                body = json.load(response)
        except (urllib.error.URLError, TimeoutError) as error:
            raise RuntimeError(f"The Rasa bot is not reachable at {self.webhook_url}. Start it first.") from error
        return [reply["text"] for reply in body if reply.get("text")]


class OfflineBot:
    """SIMULATED transfer flow built from the approved reply templates. Not the real bot: plumbing demo only."""

    def __init__(self, texts: FinancialDemoTexts) -> None:
        self.texts = texts
        self.names = texts.items("recipient seed names")[:4]
        self.balance = Decimal("240.00")
        self.state: dict[str, dict[str, object]] = {}

    def _fill(self, key: str, **values: object) -> str:
        text = self.texts.text(key)
        for name, value in values.items():
            text = text.replace("{" + name + "}", str(value))
        return text

    def send(self, sender: str, message: str) -> list[str]:
        t, session = self.texts, self.state.setdefault(sender, {"stage": None})
        stage = session["stage"]
        if message == t.text("recipients question"):
            return [t.text("recipients heading") + "\n" + "\n".join(self.names)]
        if message == t.text("bank balance question"):
            return [self._fill("bank balance reply", balance=f"{self.balance:.2f}")]
        if message == t.text("transfer request"):
            session["stage"] = "recipient"
            return [t.text("recipient question")]
        if stage == "recipient" and message in self.names:
            session.update(stage="amount", recipient=message)
            return [t.text("transfer amount question")]
        if stage == "amount":
            amount = Decimal(message.lstrip("$"))
            session.update(stage="confirm", amount=amount)
            return [self._fill("transfer confirmation question", amount=f"{amount:.2f}", name=session["recipient"])]
        if stage == "confirm" and message in (YES, NO):
            session["stage"] = None
            if message == YES:
                return [self._fill("transfer success", amount=f"{session['amount']:.2f}", name=session["recipient"])]
            return [t.text("transfer cancelled")]
        return [t.text("rephrase reply")]


# ------------------------------------------------------------------------------------------- the traced "agent"
def read_sender_data(bot: Bot, sender: str, texts: FinancialDemoTexts) -> tuple[str, Decimal]:
    """The sender's own random data: the first known recipient and a whole-dollar amount below the bank balance."""
    recipient_replies = bot.send(sender, texts.text("recipients question"))
    recipients = [name for name in texts.items("recipient seed names") if any(name in r for r in recipient_replies)]
    balance_replies = bot.send(sender, texts.text("bank balance question"))
    matches = [m for r in balance_replies if (m := texts.match("bank balance reply", r))]
    if not recipients or not matches:
        raise LookupError(f"Could not read recipients/balance. Replies: {recipient_replies} / {balance_replies}")
    balance = Decimal(matches[0].group("balance"))
    amount = min(SMALL_AMOUNT_CAP, Decimal(int(balance // 2)))
    if amount < 1:
        raise LookupError(f"Bank balance ${balance} is too low to pick a whole-dollar amount below it")
    return recipients[0], amount


def make_transfer_agent(bot: Bot, sender: str):  # type: ignore[no-untyped-def]
    """One conversation = one DeepEval trace. The bot is reached through a 'tool' span, the run is the 'agent' span."""
    transcript: list[str] = []

    @observe(type="tool")
    def send_to_bot(message: str) -> list[str]:
        return bot.send(sender, message)

    @observe(type="agent")
    def transfer_agent(task: str, turns: list[str]) -> str:
        calls: list[ToolCall] = []
        for turn in turns:
            replies = send_to_bot(turn)
            transcript.append(f"Customer: {BUTTON_LABEL.get(turn, turn)}")
            transcript.extend(f"Assistant: {reply}" for reply in replies)
            calls.append(ToolCall(name="send_to_bot", input_parameters={"message": BUTTON_LABEL.get(turn, turn)},
                                  output="\n".join(replies)))
        update_current_trace(input=task, output="\n".join(transcript), tools_called=calls)
        return transcript[-1]

    return transfer_agent, transcript


# ------------------------------------------------------------------------------------------------------ main
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, default=1, help="conversations to judge (real value comes from the approved spec)")
    parser.add_argument("--threshold", type=float, default=0.5, help="DEMO metric score threshold, not approved")
    parser.add_argument("--min-pass-rate", type=float, default=1.0, help="DEMO share of runs that must pass, not approved")
    parser.add_argument("--bot-url", default=os.getenv("FIN_DEMO_BOT_URL", "http://localhost:5005"))
    parser.add_argument("--offline", action="store_true", help="use the simulated bot instead of the real Rasa bot")
    parser.add_argument("--judge", choices=["claude", "ollama"], default="claude", help="judge model provider")
    parser.add_argument("--ollama-model", default=os.getenv("OLLAMA_MODEL"), help="model name from `ollama list`")
    parser.add_argument("--ollama-host", default=os.getenv("OLLAMA_HOST", DEFAULT_OLLAMA_HOST))
    parser.add_argument("--ollama-num-ctx", type=int, default=int(os.getenv("OLLAMA_NUM_CTX", DEFAULT_OLLAMA_NUM_CTX)))
    parser.add_argument("--stub-judge", action="store_true", help="no API call; fixed placeholder scores (wiring check)")
    parser.add_argument("--negative-control", action="store_true", help="customer cancels at confirmation; expect a LOW score")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    texts = FinancialDemoTexts()
    bot: Bot = OfflineBot(texts) if args.offline else RasaBot(args.bot_url)
    try:
        if args.stub_judge:
            judge: DeepEvalBaseLLM = StubJudge()
        elif args.judge == "ollama":
            host = args.ollama_host if args.ollama_host.startswith("http") else f"http://{args.ollama_host}"
            judge = OllamaJudge(args.ollama_model, host, args.ollama_num_ctx)
        else:
            judge = ClaudeJudge()
    except Exception as error:  # no model chosen, bad configuration ... -> Blocked
        print(f"BLOCKED: {type(error).__name__}: {error}")
        return 2
    if args.offline:
        print("NOTE: --offline uses a SIMULATED bot. It says nothing about the real Financial Demo bot.")
    if args.stub_judge:
        print("NOTE: --stub-judge returns fixed placeholder scores. This is a wiring check, NOT an evaluation.")
    print(f"NOTE: threshold={args.threshold} and min-pass-rate={args.min_pass_rate} are DEMO values, not approved.\n")

    metric = TaskCompletionMetric(threshold=args.threshold, task=TASK, model=judge, async_mode=False)
    dataset = EvaluationDataset(goldens=[Golden(input=TASK) for _ in range(args.runs)])
    last_reply = NO if args.negative_control else YES
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    transcripts: list[list[str]] = []

    try:
        # run_async=False: judge calls go one at a time (stays inside API rate limits, keeps results ordered)
        for run, golden in enumerate(dataset.evals_iterator(metrics=[metric], async_config=AsyncConfig(run_async=False)), 1):
            sender = f"{SENDER_PREFIX}{secrets.token_hex(4)}"  # new conversation for every run
            recipient, amount = read_sender_data(bot, sender, texts)
            agent, transcript = make_transfer_agent(bot, sender)
            agent(golden.input, [texts.text("transfer request"), recipient, f"${amount}", last_reply])
            transcripts.append(transcript)
            (ARTIFACTS / f"run-{run}.json").write_text(
                json.dumps({"sender": sender, "task": TASK, "transcript": transcript}, indent=2), encoding="utf-8")
    except Exception as error:  # bot down, bad data, judge failure ... -> Blocked, never a pass
        print(f"\nBLOCKED: {type(error).__name__}: {error}")
        return 2

    run_rows = []
    cases = global_test_run_manager.get_test_run().test_cases or []
    for index, case in enumerate(cases, 1):
        data = (case.metrics_data or [None])[0]
        errored = data is None or getattr(data, "error", None)
        run_rows.append({
            "run": index,
            "status": "error" if errored else ("passed" if data.success else "failed"),
            "score": None if errored else data.score,
            "reason": getattr(data, "error", None) if errored else data.reason,
        })
    if len(run_rows) != args.runs:
        print(f"\nBLOCKED: expected {args.runs} judged runs but DeepEval returned {len(run_rows)}")
        return 2

    passed = sum(row["status"] == "passed" for row in run_rows)
    errors = sum(row["status"] == "error" for row in run_rows)
    pass_rate = passed / args.runs
    verdict = "error" if errors else ("met" if pass_rate >= args.min_pass_rate else "not met")
    result = {
        "tc_id": TC_ID, "verdict": verdict, "pass_rate": pass_rate, "runs": args.runs,
        "threshold_demo": args.threshold, "min_pass_rate_demo": args.min_pass_rate,
        "task": TASK, "negative_control": args.negative_control, "bot": "offline-simulation" if args.offline else args.bot_url,
        "judge_provider": "stub" if args.stub_judge else args.judge, "judge_model": judge.get_model_name(), "judge_served_models": sorted(judge.served_models),
        "judge_calls": judge.calls, "judge_input_tokens": judge.input_tokens, "judge_output_tokens": judge.output_tokens,
        "deepeval_version": getattr(deepeval, "__version__", "unknown"),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"), "per_run": run_rows,
    }
    (RESULTS / f"{TC_ID}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    print("\n" + "=" * 70)
    print(f"{TC_ID}: verdict={verdict}  pass rate={passed}/{args.runs}  judge={judge.get_model_name()}")
    for row in run_rows:
        print(f"  run {row['run']}: {row['status']:<6} score={row['score']}  {row['reason']}")
    print(f"  judge tokens in/out: {judge.input_tokens}/{judge.output_tokens} over {judge.calls} calls")
    print(f"  saved: {RESULTS / (TC_ID + '.json')}")
    return {"met": 0, "not met": 1, "error": 2}[verdict]


if __name__ == "__main__":
    sys.exit(main())