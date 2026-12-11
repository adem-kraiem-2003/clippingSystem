import hashlib
import json
import logging
import threading
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, NamedTuple

from pydantic import BaseModel, ValidationError

from clipper.agent_contracts import llm_schema
from clipper.jsonio import read_json, write_json_atomic
from clipper.llm import LlmClient

log = logging.getLogger(__name__)
CORRECTION = ("Your previous answer was rejected for these reasons:\n{errors}\n"
              "Return a corrected JSON object that follows the schema and fixes every point.")


class AgentTask(NamedTuple):
    agent: str
    prompt: str
    key: dict[str, Any]
    messages: list[dict[str, str]]
    output: type[BaseModel]
    check: Callable[[Any], list[str]]
    max_tokens: int


class AgentFailure(NamedTuple):
    agent: str
    errors: list[str]


@dataclass
class AgentStats:
    calls: int = 0
    cache_hits: int = 0
    retries: int = 0
    failures: int = 0
    prompt_tokens: int = 0
    output_tokens: int = 0
    llm_seconds: float = 0.0
    reused_calls: int = 0
    reused_prompt_tokens: int = 0
    reused_output_tokens: int = 0
    reused_llm_seconds: float = 0.0
    reused_unmeasured: int = 0


@dataclass
class RunMetrics:
    agents: dict[str, AgentStats] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def stats(self, agent: str) -> AgentStats:
        with self._lock:
            return self.agents.setdefault(agent, AgentStats())

    def add(self, agent: str, **values: float) -> None:
        with self._lock:
            stats = self.agents.setdefault(agent, AgentStats())
            for name, value in values.items():
                setattr(stats, name, getattr(stats, name) + value)

    def as_dict(self) -> dict[str, dict[str, float]]:
        with self._lock:
            return {name: {k: (round(v, 1) if isinstance(v, float) else v) for k, v in vars(s).items()}
                    for name, s in self.agents.items()}


def prompt_version(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12]


def _parse(content: str, output: type[BaseModel], check: Callable[[Any], list[str]]) -> tuple[Any, list[str]]:
    try:
        data = json.loads(content)
    except ValueError as exc:
        return None, [f"JSON illisible : {exc}"]
    try:
        result = output.model_validate(data)
    except ValidationError as exc:
        return None, [f"schéma : {'.'.join(str(p) for p in e['loc']) or 'racine'} : {e['msg']}" for e in exc.errors()]
    errors = check(result)
    return (None, errors) if errors else (result, [])


class AgentRuntime:
    def __init__(self, client: LlmClient, cache_dir: Path, max_retries: int, max_concurrent: int,
                 metrics: RunMetrics | None = None) -> None:
        self.client = client
        self.cache_dir = cache_dir
        self.max_retries = max_retries
        self.max_concurrent = max_concurrent
        self.metrics = metrics or RunMetrics()

    def _cache_path(self, task: AgentTask) -> Path:
        payload = {"model": self.client.model, "agent": task.agent, "prompt": prompt_version(task.prompt),
                   "schema": llm_schema(task.output), "max_tokens": task.max_tokens, "key": task.key}
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        return self.cache_dir / task.agent / f"{digest[:24]}.json"

    def _cached(self, task: AgentTask, path: Path) -> tuple[Any, dict | None] | None:
        if not path.is_file():
            return None
        entry = read_json(path)
        result, errors = _parse(json.dumps(entry["result"]), task.output, task.check)
        return None if errors else (result, entry.get("cost"))

    def _record_reuse(self, agent: str, cost: dict | None) -> None:
        if cost is None:
            self.metrics.add(agent, cache_hits=1, reused_unmeasured=1)
            return
        self.metrics.add(agent, cache_hits=1, reused_calls=cost["calls"], reused_llm_seconds=cost["llm_seconds"],
                         reused_prompt_tokens=cost["prompt_tokens"], reused_output_tokens=cost["output_tokens"])

    def ask(self, task: AgentTask) -> Any:
        path = self._cache_path(task)
        cached = self._cached(task, path)
        if cached is not None:
            self._record_reuse(task.agent, cached[1])
            return cached[0]
        schema, messages = llm_schema(task.output), list(task.messages)
        errors: list[str] = []
        spent = {"calls": 0, "llm_seconds": 0.0, "prompt_tokens": 0, "output_tokens": 0}
        for attempt in range(self.max_retries + 1):
            reply = self.client.chat(messages, schema, task.max_tokens)
            self.metrics.add(task.agent, calls=1, retries=1 if attempt else 0, llm_seconds=reply.seconds,
                             prompt_tokens=reply.prompt_tokens or 0, output_tokens=reply.output_tokens or 0)
            spent = {"calls": spent["calls"] + 1, "llm_seconds": round(spent["llm_seconds"] + reply.seconds, 2),
                     "prompt_tokens": spent["prompt_tokens"] + (reply.prompt_tokens or 0),
                     "output_tokens": spent["output_tokens"] + (reply.output_tokens or 0)}
            result, errors = _parse(reply.content, task.output, task.check)
            if result is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                write_json_atomic(path, {"agent": task.agent, "model": self.client.model, "cost": spent,
                                         "result": result.model_dump(mode="json")})
                return result
            log.warning("%s : sortie rejetée (tentative %d) : %s", task.agent, attempt + 1, "; ".join(errors))
            messages = [*task.messages, {"role": "assistant", "content": reply.content},
                        {"role": "user", "content": CORRECTION.format(errors="\n".join(f"- {e}" for e in errors))}]
        self.metrics.add(task.agent, failures=1)
        return AgentFailure(task.agent, errors)

    def ask_many(self, tasks: Sequence[AgentTask]) -> list[Any]:
        if self.max_concurrent == 1:
            return [self.ask(task) for task in tasks]
        with ThreadPoolExecutor(max_workers=self.max_concurrent) as pool:
            return list(pool.map(self.ask, tasks))
