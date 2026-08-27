import os
import subprocess
import sys


def _og(*args: str, env: dict | None = None) -> subprocess.CompletedProcess[str]:
    run_env = os.environ.copy()
    if env:
        run_env.update(env)
    return subprocess.run(
        [sys.executable, "-m", "opengate", *args],
        capture_output=True,
        text=True,
        check=False,
        env=run_env,
    )


def test_help_lists_search():
    p = _og("--help")
    assert p.returncode == 0
    assert "search" in p.stdout


def test_help_lists_precise():
    p = _og("--help")
    assert p.returncode == 0
    assert "precise" in p.stdout or "--precise" in p.stdout


def test_help_lists_pack():
    p = _og("--help")
    assert p.returncode == 0
    assert "pack" in p.stdout


def test_help_lists_demo():
    p = _og("--help")
    assert p.returncode == 0
    assert "demo" in p.stdout


def test_no_args_prints_open_gate_banner():
    p = _og()
    assert p.returncode == 0
    assert "OPEN GATE" in p.stdout
    assert "opengate demo" in p.stdout


def test_demo_indexes_and_finds_fixture():
    p = _og("demo")
    assert p.returncode == 0, p.stderr
    assert "OPEN GATE" in p.stdout
    assert "gamma.md" in p.stdout
    assert "demo ok" in p.stdout


def test_config_env_overrides(tmp_path, monkeypatch):
    from opengate.config import load_config

    lib = tmp_path / "library"
    idx = tmp_path / "index.db"
    lib.mkdir()
    monkeypatch.setenv("OPEN_GATE_LIBRARY_ROOT", str(lib))
    monkeypatch.setenv("OPEN_GATE_INDEX_PATH", str(idx))
    monkeypatch.delenv("OPEN_GATE_CONFIG", raising=False)
    c = load_config()
    assert c.library_root == lib.resolve()
    assert c.index_path == idx.resolve()


def test_config_default_library_is_package_relative(tmp_path, monkeypatch):
    from pathlib import Path

    import opengate.config as cfgmod
    from opengate.config import load_config

    monkeypatch.delenv("OPEN_GATE_LIBRARY_ROOT", raising=False)
    monkeypatch.delenv("OPEN_GATE_INDEX_PATH", raising=False)
    monkeypatch.delenv("OPEN_GATE_CONFIG", raising=False)
    monkeypatch.setattr(cfgmod, "DEFAULT_CONFIG", tmp_path / "missing.json")
    src = Path(cfgmod.__file__).read_text(encoding="utf-8")
    assert "/Users/pedroaloisio" not in src
    expected = (Path(cfgmod.__file__).resolve().parent / ".." / ".." / "library").resolve()
    c = load_config()
    assert c.library_root == expected


def test_config_missing_env_file_does_not_fallthrough(tmp_path, monkeypatch):
    import json
    from pathlib import Path

    import opengate.config as cfgmod
    from opengate.config import load_config

    decoy = tmp_path / "from-default"
    decoy.mkdir()
    user_cfg = tmp_path / "user-config.json"
    user_cfg.write_text(json.dumps({"libraryRoot": str(decoy)}))
    monkeypatch.setattr(cfgmod, "DEFAULT_CONFIG", user_cfg)
    monkeypatch.setenv("OPEN_GATE_CONFIG", str(tmp_path / "missing.json"))
    monkeypatch.delenv("OPEN_GATE_LIBRARY_ROOT", raising=False)
    monkeypatch.delenv("OPEN_GATE_INDEX_PATH", raising=False)
    c = load_config()
    assert c.library_root != decoy.resolve()
    expected = (Path(cfgmod.__file__).resolve().parent / ".." / ".." / "library").resolve()
    assert c.library_root == expected


def test_schema_has_fts_and_vec(tmp_path):
    from opengate.db import connect, init_schema

    conn = connect(tmp_path / "t.db")
    init_schema(conn)
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master").fetchall()}
    assert "chunks_fts" in names
    assert "chunk_vec" in names


def test_chunk_splits_on_heading():
    from opengate.chunk import chunk_markdown

    parts = chunk_markdown("# A\nhello\n## B\nworld")
    assert [h for h, _ in parts] == ["A", "B"]


def test_index_then_skip(og_env):
    from opengate.config import load_config
    from opengate.index import index_library

    a = index_library(load_config())
    b = index_library(load_config())
    assert a[0] >= 1
    assert b[1] >= 1


def test_fts_finds_unique_token(og_env):
    from opengate.config import load_config
    from opengate.db import connect
    from opengate.index import index_library
    from opengate.search import fts_search

    cfg = load_config()
    index_library(cfg)
    conn = connect(cfg.index_path)
    rows = fts_search(conn, "xylophone-unique-token-9241", limit=5)
    assert any("gamma.md" in p for _, p, _ in rows)


def test_fts_cli(og_env):
    assert _og("index").returncode == 0
    p = _og("fts", "xylophone-unique-token-9241")
    assert p.returncode == 0
    assert "gamma.md" in p.stdout


def test_vec_finds_cosine_phrase(og_env):
    from opengate.config import load_config
    from opengate.db import connect
    from opengate.index import index_library
    from opengate.search import vec_search

    cfg = load_config()
    index_library(cfg)
    conn = connect(cfg.index_path)
    rows = vec_search(conn, "knn cosine", limit=5)
    assert any("beta.md" in p for _, p, _ in rows)


def test_hybrid_finds_unique_token(og_env):
    assert _og("index").returncode == 0
    p = _og("search", "xylophone-unique-token-9241")
    assert p.returncode == 0
    ranks = [ln for ln in p.stdout.splitlines() if ln[:1].isdigit()]
    assert ranks, p.stdout
    assert "gamma.md" in ranks[0]
    assert "alpha.md" not in p.stdout
    assert "beta.md" not in p.stdout


def test_search_unknown_token_is_zero_hits(og_env):
    assert _og("index").returncode == 0
    missing = "xyzzy-no-such-token-9999"
    search = _og("search", missing)
    fts = _og("fts", missing)
    assert search.returncode == 0, search.stderr
    assert fts.returncode == 0, fts.stderr
    assert "0 hits" in search.stdout
    assert "0 hits" in fts.stdout
    assert "alpha.md" not in search.stdout
    assert "beta.md" not in search.stdout
    assert "gamma.md" not in search.stdout
    assert "related\t" not in search.stdout


def test_search_question_without_term_is_zero_hits(og_env):
    for path in og_env["library"].glob("*.md"):
        path.write_text("# Meter md nesta pasta. Depois: opengate index\n")
    assert _og("index").returncode == 0
    search = _og("search", "o que é bronze")
    fts = _og("fts", "o que é bronze")
    assert search.returncode == 0, search.stderr
    assert fts.returncode == 0, fts.stderr
    assert "0 hits" in fts.stdout
    assert "0 hits" in search.stdout
    assert "related\t" not in search.stdout


def test_config_missing_library_root_falls_back(tmp_path, monkeypatch):
    import json
    from pathlib import Path

    import opengate.config as cfgmod
    from opengate.config import load_config

    gone = tmp_path / "deleted-library"
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"libraryRoot": str(gone)}))
    monkeypatch.setenv("OPEN_GATE_CONFIG", str(cfg))
    monkeypatch.delenv("OPEN_GATE_LIBRARY_ROOT", raising=False)
    c = load_config()
    expected = (Path(cfgmod.__file__).resolve().parent / ".." / ".." / "library").resolve()
    assert c.library_root == expected


def test_search_default_limit_five(og_env):
    lib = og_env["library"]
    for i in range(6):
        (lib / f"hit{i}.md").write_text(f"shared-token-zzzz body {i}\n")
    assert _og("index").returncode == 0
    p = _og("search", "shared-token-zzzz")
    assert p.returncode == 0
    ranks = [ln for ln in p.stdout.splitlines() if ln[:1].isdigit()]
    assert len(ranks) == 5
    for i, line in enumerate(p.stdout.splitlines()):
        if line.startswith("  "):
            assert len(line.strip()) <= 200


def test_grep_path_tags(og_env):
    assert _og("index").returncode == 0
    g = _og("grep", "bronze")
    assert g.returncode == 0
    assert "alpha.md" in g.stdout
    p = _og("path", "*gamma*")
    assert p.returncode == 0
    assert "gamma.md" in p.stdout
    t = _og("tags", "metal")
    assert t.returncode == 0
    assert "alpha.md" in t.stdout


def test_read_refuses_outside(og_env):
    p = _og("read", "../etc/passwd")
    assert p.returncode == 1
    assert "path outside library" in p.stderr


def test_read_truncates(og_env):
    (og_env["library"] / "big.md").write_text("a" * 80)
    p = _og("read", "big.md", "--chars", "50")
    assert p.returncode == 0
    assert "truncated" in p.stdout
    assert len(p.stdout.replace("\n… truncated\n", "").replace("… truncated\n", "")) <= 50


def test_stats_after_index(og_env):
    assert _og("index").returncode == 0
    p = _og("stats")
    assert p.returncode == 0
    assert "files" in p.stdout


def test_pack_includes_unique_file(og_env):
    assert _og("index").returncode == 0
    p = _og("pack", "xylophone-unique-token-9241")
    assert p.returncode == 0
    assert "gamma.md" in p.stdout
    assert "xylophone-unique-token-9241" in p.stdout
    assert p.stdout.startswith("# opengate pack")


def test_pack_respects_token_budget(og_env):
    (og_env["library"] / "huge.md").write_text("word " * 400)
    p = _og("pack", "--tokens", "40")
    assert p.returncode == 0
    from opengate.pack import estimate_tokens

    used = estimate_tokens(p.stdout)
    assert used <= 40
    assert "truncated=1" in p.stdout.splitlines()[0] or used <= 40


def test_fts_unicode_acao(og_env):
    (og_env["library"] / "pt.md").write_text("palavra ação na nota\n", encoding="utf-8")
    assert _og("index").returncode == 0
    fts = _og("fts", "ação")
    assert fts.returncode == 0, fts.stderr
    assert "pt.md" in fts.stdout
    search = _og("search", "ação")
    assert search.returncode == 0, search.stderr
    assert "pt.md" in search.stdout


def test_fts_and_does_not_or_fallback(og_env):
    assert _og("index").returncode == 0
    both = _og("fts", "bronze", "unicornio-inexistente")
    assert both.returncode == 0, both.stderr
    assert "0 hits" in both.stdout
    one = _og("fts", "bronze")
    assert one.returncode == 0, one.stderr
    assert "alpha.md" in one.stdout


def test_search_operators_and_empty_do_not_crash(og_env):
    assert _og("index").returncode == 0
    for q in ("AND", "OR"):
        p = _og("search", q)
        assert "Traceback" not in p.stderr
        assert "Traceback" not in p.stdout
        assert p.returncode in (0, 1)
    empty = _og("search", "")
    assert empty.returncode == 1
    assert empty.stderr.startswith("opengate:")
    assert "Traceback" not in empty.stderr
    none = _og("search")
    assert none.returncode == 1
    assert none.stderr.startswith("opengate:")


def test_search_one_hit_per_path(og_env):
    parts = [f"## H{i}\nshared-chunk-token-aaaa body {i}\n" for i in range(6)]
    (og_env["library"] / "many.md").write_text("\n".join(parts))
    assert _og("index").returncode == 0
    p = _og("search", "shared-chunk-token-aaaa")
    assert p.returncode == 0, p.stderr
    ranks = [ln for ln in p.stdout.splitlines() if ln[:1].isdigit()]
    many = [ln for ln in ranks if "many.md" in ln]
    assert len(many) == 1, p.stdout


def test_snippet_windows_around_late_match(og_env):
    token = "late-match-token-zzzz"
    (og_env["library"] / "late.md").write_text("x" * 1000 + " " + token + " tail\n")
    assert _og("index").returncode == 0
    p = _og("search", token)
    assert p.returncode == 0, p.stderr
    snippets = [ln for ln in p.stdout.splitlines() if ln.startswith("  ")]
    assert snippets, p.stdout
    assert any(token in ln for ln in snippets)
    for line in snippets:
        assert len(line.strip()) <= 200


def test_pack_query_without_index_errors(og_env):
    p = _og("pack", "anything")
    assert p.returncode == 1
    assert "index missing" in p.stderr
    assert "Traceback" not in p.stderr


def test_read_missing_inside_library(og_env):
    p = _og("read", "nope.md")
    assert p.returncode == 1
    assert "not found" in p.stderr
    assert "path outside library" not in p.stderr


def test_grep_invalid_regex_errors(og_env):
    p = _og("grep", "[")
    assert p.returncode == 1
    assert p.stderr.startswith("opengate:")
    assert "Traceback" not in p.stderr
    assert "invalid regex" in p.stderr


def test_grep_ignorecase(og_env):
    p = _og("grep", "BRONZE")
    assert p.returncode == 0, p.stderr
    assert "alpha.md" in p.stdout


def test_precise_finds_unique_token(og_env):
    assert _og("index").returncode == 0
    p = _og("search", "--precise", "xylophone-unique-token-9241")
    assert p.returncode == 0, p.stderr
    ranks = [ln for ln in p.stdout.splitlines() if ln[:1].isdigit()]
    assert ranks, p.stdout
    assert "gamma.md" in ranks[0]
    assert "alpha.md" not in p.stdout
    assert "beta.md" not in p.stdout


def test_precise_alias_finds_unique_token(og_env):
    assert _og("index").returncode == 0
    p = _og("precise", "xylophone-unique-token-9241")
    assert p.returncode == 0, p.stderr
    ranks = [ln for ln in p.stdout.splitlines() if ln[:1].isdigit()]
    assert ranks, p.stdout
    assert "gamma.md" in ranks[0]


def test_precise_unicode_acao(og_env):
    (og_env["library"] / "pt.md").write_text("palavra ação na nota\n", encoding="utf-8")
    assert _og("index").returncode == 0
    p = _og("search", "--precise", "ação")
    assert p.returncode == 0, p.stderr
    assert "pt.md" in p.stdout


def test_precise_hash_does_not_load_cross_encoder(og_env, monkeypatch):
    from opengate.config import load_config
    from opengate.db import connect
    from opengate.index import index_library
    from opengate.search import precise_search

    def boom(*_a, **_k):
        raise AssertionError("cross-encoder should not load under hash")

    monkeypatch.setattr("opengate.rerank._onnx_rerank", boom)
    cfg = load_config()
    index_library(cfg)
    conn = connect(cfg.index_path)
    rows = precise_search(conn, "xylophone-unique-token-9241", limit=5)
    assert any("gamma.md" in p for _, p, _ in rows)


def test_precise_scores_discriminate(og_env):
    lib = og_env["library"]
    token = "rerank-disc-token-q9"
    (lib / "target.md").write_text(f"{token} {token} {token} {token} match\n")
    for i in range(4):
        (lib / f"noise{i}.md").write_text(f"unrelated fluff {i} mentions {token} once\n")
    assert _og("index").returncode == 0
    p = _og("search", "--precise", token)
    assert p.returncode == 0, p.stderr
    ranks = [ln for ln in p.stdout.splitlines() if ln[:1].isdigit()]
    assert any("target.md" in ln for ln in ranks), p.stdout
    scores = [float(ln.split("\t")[1]) for ln in ranks]
    assert len(scores) >= 2, p.stdout
    assert scores[0] != scores[-1] or len(set(scores)) > 1


def test_precise_empty_query_errors(og_env):
    empty = _og("search", "--precise", "")
    assert empty.returncode == 1
    assert empty.stderr.startswith("opengate:")
    none = _og("precise")
    assert none.returncode == 1
    assert none.stderr.startswith("opengate:")


def test_precise_requires_index(og_env):
    p = _og("search", "--precise", "anything")
    assert p.returncode == 1
    assert "index missing" in p.stderr
    assert "Traceback" not in p.stderr


def test_search_question_prints_extractive_answer(og_env):
    (og_env["library"] / "liga.md").write_text(
        "Bronze é uma liga de cobre e estanho usada em escultura.\n",
        encoding="utf-8",
    )
    assert _og("index").returncode == 0
    p = _og("search", "o que é bronze")
    assert p.returncode == 0, p.stderr
    lines = p.stdout.splitlines()
    assert lines[0].startswith("answer\t"), p.stdout
    assert "liga.md" in lines[0]
    body = " ".join(ln.strip() for ln in lines[1:] if ln.startswith("  "))
    assert "liga de cobre" in body
    assert "estanho" in body
    ranks = [ln for ln in lines if ln[:1].isdigit()]
    assert ranks


def test_search_prefers_definitional_answer(og_env):
    (og_env["library"] / "noise.md").write_text(
        "bronze bronze bronze aparece neste parágrafo comprido sobre metal e fundição sem definir o termo.\n",
        encoding="utf-8",
    )
    (og_env["library"] / "liga.md").write_text(
        "Bronze é uma liga de cobre e estanho usada em escultura.\n",
        encoding="utf-8",
    )
    assert _og("index").returncode == 0
    p = _og("search", "o que é bronze")
    assert p.returncode == 0, p.stderr
    lines = p.stdout.splitlines()
    assert lines[0].startswith("answer\t"), p.stdout
    assert "liga.md" in lines[0]
    answer_lines = []
    for ln in lines[1:]:
        if ln[:1].isdigit():
            break
        if ln.startswith("  "):
            answer_lines.append(ln.strip())
    body = " ".join(answer_lines)
    assert "liga de cobre" in body
    assert "fundição" not in body


def test_answer_can_come_from_beyond_display_limit(og_env):
    for i in range(12):
        (og_env["library"] / f"noise{i}.md").write_text(
            f"bronze bronze bronze filler paragraph {i} about metal without a definition here.\n"
        )
    (og_env["library"] / "liga.md").write_text(
        "Bronze é uma liga de cobre e estanho usada em escultura.\n",
        encoding="utf-8",
    )
    assert _og("index").returncode == 0
    p = _og("search", "o que é bronze")
    assert p.returncode == 0, p.stderr
    lines = p.stdout.splitlines()
    assert lines[0].startswith("answer\t"), p.stdout
    assert "liga.md" in lines[0]
    ranks = [ln for ln in lines if ln[:1].isdigit()]
    assert len(ranks) == 5


def test_search_keyword_has_no_answer_box(og_env):
    assert _og("index").returncode == 0
    p = _og("search", "xylophone-unique-token-9241")
    assert p.returncode == 0, p.stderr
    assert not any(ln.startswith("answer\t") for ln in p.stdout.splitlines()), p.stdout
    assert "gamma.md" in p.stdout


def test_search_related_has_tag_or_sibling(og_env):
    assert _og("index").returncode == 0
    p = _og("search", "bronze")
    assert p.returncode == 0, p.stderr
    rel = [ln for ln in p.stdout.splitlines() if ln.startswith("related\t")]
    assert rel, p.stdout
    assert "tag:metal" in rel[0] or "alpha.md" in rel[0] or ".md" in rel[0]


def test_search_json_has_answer_hits_related(og_env):
    import json

    (og_env["library"] / "liga.md").write_text(
        "Bronze é uma liga de cobre e estanho usada em escultura.\n",
        encoding="utf-8",
    )
    assert _og("index").returncode == 0
    q = _og("search", "--json", "o que é bronze")
    assert q.returncode == 0, q.stderr
    data = json.loads(q.stdout)
    assert data["answer"] is not None
    assert "liga.md" in data["answer"]["path"]
    assert "liga de cobre" in data["answer"]["text"]
    assert data["hits"]
    assert isinstance(data["related"], list)
    k = _og("search", "--json", "xylophone-unique-token-9241")
    assert k.returncode == 0, k.stderr
    kn = json.loads(k.stdout)
    assert kn["answer"] is None
    assert kn["hits"]
    assert "related" in kn


def test_tags_skips_non_dict_frontmatter(og_env):
    (og_env["library"] / "listfm.md").write_text("---\n- a\n- b\n---\nno tags here\n")
    p = _og("tags", "metal")
    assert p.returncode == 0, p.stderr
    assert "Traceback" not in p.stderr
    assert "alpha.md" in p.stdout
    assert "listfm.md" not in p.stdout


def test_version_flag():
    from opengate import __version__

    p = _og("--version")
    assert p.returncode == 0
    assert __version__ in p.stdout
    assert "Traceback" not in p.stderr


def test_fts_matches_without_accents(og_env):
    (og_env["library"] / "pt.md").write_text(
        "palavra ação na nota\n", encoding="utf-8"
    )
    assert _og("index").returncode == 0
    fts = _og("fts", "acao")
    assert fts.returncode == 0, fts.stderr
    assert "pt.md" in fts.stdout
    search = _og("search", "acao")
    assert search.returncode == 0, search.stderr
    assert "pt.md" in search.stdout


def test_invalid_config_json_errors(tmp_path, monkeypatch):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    monkeypatch.setenv("OPEN_GATE_CONFIG", str(bad))
    monkeypatch.delenv("OPEN_GATE_LIBRARY_ROOT", raising=False)
    p = _og("stats")
    assert p.returncode == 1
    assert "Traceback" not in p.stderr
    assert "invalid config" in p.stderr.lower()


def test_read_directory_is_not_found(og_env):
    (og_env["library"] / "sub").mkdir()
    p = _og("read", "sub")
    assert p.returncode == 1
    assert "Traceback" not in p.stderr
    assert "not found" in p.stderr


def test_path_empty_query_errors(og_env):
    p = _og("path")
    assert p.returncode == 1
    assert "empty query" in p.stderr
    assert "Traceback" not in p.stderr


def test_install_script_copies_without_rsync():
    from pathlib import Path

    text = Path("scripts/install.sh").read_text(encoding="utf-8")
    assert "command -v rsync" in text
    assert "cp -a" in text
    assert "~/.local/bin" in text or "$HOME/.local/bin" in text
    assert "PATH" in text
