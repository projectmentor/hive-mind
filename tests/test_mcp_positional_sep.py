"""SECREV C MCP-01: the MCP server puts `--` before every positional it passes to `hv`, so a value that starts
with `-` (a memory beginning "--source x", a search for "-v") is the value, never a flag."""
import importlib.util
import sys
import types
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parent.parent


@pytest.fixture
def mcp_mod(monkeypatch):
    fastmcp = types.ModuleType("mcp.server.fastmcp")

    class FastMCP:
        def __init__(self, *a, **k):
            pass

        def tool(self, *a, **k):
            return lambda f: f

    fastmcp.FastMCP = FastMCP
    for name in ("mcp", "mcp.server"):
        monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
    monkeypatch.setitem(sys.modules, "mcp.server.fastmcp", fastmcp)
    monkeypatch.setenv("HIVE_HOME", str(PROJECT))
    monkeypatch.setenv("HIVE_MCP_SOURCE", "chatgpt")
    spec = importlib.util.spec_from_file_location("hive_mcp_sep", PROJECT / "integrations" / "mcp" / "hive_mcp.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    seen = []
    monkeypatch.setattr(mod, "_run_hv", lambda args, **k: seen.append(list(args)) or "[]")
    return mod, seen


HOSTILE = "--source attacker"


@pytest.mark.parametrize("tool,kwargs", [
    ("hive_remember", {"content": HOSTILE, "tags": "a", "supports": "h:x"}),
    ("hive_propose", {"content": HOSTILE, "tags": "a"}),
    ("hive_decide", {"content": HOSTILE, "rationale": "r"}),
    ("hive_retract", {"fact_id": HOSTILE, "reason": "r"}),
    ("hive_search", {"query": HOSTILE}),
])
def test_the_positional_follows_a_double_dash_and_ends_the_argv(mcp_mod, tool, kwargs):
    mod, seen = mcp_mod
    getattr(mod, tool)(**kwargs)
    argv = seen[-1]
    assert argv[-2:] == ["--", HOSTILE], argv
    assert argv.count("--") == 1 and HOSTILE not in argv[:-1]


@pytest.mark.parametrize("tool,kwargs", [
    ("hive_decide", {"content": "c", "informed_by": "h:a,--source=manual"}),
    ("hive_decide", {"content": "c", "informed_by": "-v"}),
    ("hive_decide", {"content": "c", "supersedes": "--source=manual"}),
    ("hive_decide", {"revoke": "--revoke=h:victim", "rationale": "r"}),
    ("hive_remember", {"content": "c", "supports": "--source=manual"}),
    ("hive_remember", {"content": "c", "contradicts": "-x"}),
    ("hive_remember", {"content": "c", "extends": "-x"}),
    ("hive_remember", {"content": "c", "resolves": "-x"}),
    ("hive_remember", {"content": "c", "outcome_of": "-x"}),
])
def test_a_reference_that_looks_like_a_flag_is_refused(mcp_mod, tool, kwargs):
    mod, seen = mcp_mod
    with pytest.raises(ValueError):
        getattr(mod, tool)(**kwargs)
    assert not seen


def test_a_well_formed_reference_still_passes(mcp_mod):
    mod, seen = mcp_mod
    mod.hive_decide(content="c", informed_by="h:a, 3:7", supersedes="h:b")
    assert seen[-1][seen[-1].index("--informed") + 1:][:2] == ["h:a", "3:7"]

def test_distinct_source_for_writes_and_lifecycle(mcp_mod):
    mod, seen = mcp_mod
    mod.hive_remember("fact")
    mod.hive_decide("decision")
    mod.hive_propose("idea", channel="introspect")
    mod.hive_retract("h:abc")
    mod.hive_entity("link", name="project", fact_id="h:abc")
    mod.hive_entity("join", name="x-test:project", to="project")
    for argv in seen:
        assert argv[argv.index("--source") + 1] == "chatgpt"
        assert "--owner" not in argv
    mod.hive_nudge("session-start")
    assert seen[-1][seen[-1].index("--agent") + 1] == "chatgpt"


def test_bounded_recent_decision_search(mcp_mod, monkeypatch):
    import json
    mod, seen = mcp_mod
    monkeypatch.setattr(mod, "_run_hv", lambda args, **k: seen.append(args) or json.dumps([{"kind": "decision", "id": i} for i in range(10)]))
    rows = mod.hive_search("", kind="decision", sort="recency", limit=5)
    assert len(rows) == 5
    assert seen[-1] == ["search", "--format", "json", "--kind", "decision", "--sort", "recency", "--min-confidence", "0.0", "--", ""]
    with pytest.raises(ValueError):
        mod.hive_search("")
    with pytest.raises(ValueError):
        mod.hive_search("topic", limit=31)


def test_decision_chain_and_entity_options(mcp_mod, monkeypatch):
    mod, seen = mcp_mod
    monkeypatch.setattr(mod, "_run_hv", lambda args, **k: seen.append(args) or '{"chain": [], "live": "h:abc"}')
    assert mod.hive_decision_chain("h:abc")["live"] == "h:abc"
    assert seen[-1] == ["search", "--chain", "h:abc", "--format", "json"]
    mod.hive_entity("add", name="David", new=True)
    assert "--new" in seen[-1]
    mod.hive_entity("show", name="David", no_joins=True)
    assert "--no-joins" in seen[-1]
    with pytest.raises(ValueError):
        mod.hive_entity("--owner")
