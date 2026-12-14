"""Model policy (2026-12-14): every LLM call runs on Haiku, whatever the caller, tier or label."""
import asyncio

from app.core import model_policy as mp
from app.core.monitoring import tracked_messages_create


def test_every_request_becomes_haiku():
    for model in ("claude-sonnet-4-6", "claude-opus-4-5-20251101", "claude-fable-5-1", "claude-haiku-4-5-20251001", None):
        for tier in ("fast", "pro", None):
            for label in (None, "post", "report", "spawn:plan", "kg_extract", "probe:journey:retry"):
                assert mp.enforce(model, tier, label) == mp.HAIKU, (model, tier, label)


def test_tier_is_always_fast():
    assert mp.normalise("pro") == "fast"
    assert mp.normalise(None) == "fast"
    assert mp.TIERS == ("fast",)


def test_settings_ignore_mode_and_env_overrides():
    from app.core.config import Settings
    s = Settings(model_orchestration="claude-opus-4-5", model_agents="claude-sonnet-4-6")
    assert s.orchestration_model("pro") == mp.HAIKU
    assert s.agent_model("pro") == mp.HAIKU
    assert s.agent_model("fast") == mp.HAIKU
    assert s.sim_concurrency("pro") == s.sim_concurrency_fast


class _Msgs:
    def __init__(self):
        self.seen = []

    async def create(self, **kw):
        self.seen.append(kw["model"])
        return None


class _Client:
    def __init__(self):
        self.messages = _Msgs()


def test_tracked_create_always_sends_haiku():
    c = _Client()
    mp.remember("sess-a", "fast")
    mp.remember("sess-b", "pro")

    async def go():
        await tracked_messages_create(c, session_id="sess-a", model="claude-opus-4-5", max_tokens=1, messages=[])
        await tracked_messages_create(c, session_id="sess-b", label="post", model="claude-sonnet-4-6", max_tokens=1, messages=[])
        await tracked_messages_create(c, model="claude-opus-4-5-20251101", max_tokens=1, messages=[])

    asyncio.run(go())
    assert c.messages.seen == [mp.HAIKU, mp.HAIKU, mp.HAIKU]
