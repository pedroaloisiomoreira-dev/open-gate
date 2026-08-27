import json
from pathlib import Path


def test_plugin_has_name_and_no_mcp():
    data = json.loads(Path("plugin/.cursor-plugin/plugin.json").read_text())
    assert data["name"] == "open-gate"
    assert data["displayName"] == "Open Gate"
    assert isinstance(data["rules"], str)
    assert "mcpServers" not in data
    assert Path("plugin/rules/open-gate.mdc").is_file()
    assert Path("plugin/skills/open-gate/SKILL.md").is_file()
    assert Path("plugin/commands/pack.md").is_file()
    for name in (
        "open-gate",
        "search",
        "fts",
        "vec",
        "grep",
        "path",
        "tags",
        "read",
        "index",
        "stats",
        "help",
        "demo",
        "precise",
    ):
        assert Path(f"plugin/commands/{name}.md").is_file(), name
