"""Guard the evaluator names that agent and skill bodies command (KIT-0122).

The evaluator library never changes a published evaluator in place. A new
model ships under a new name (``code-reviewer`` -> ``code-reviewer-v2``) and
the old name is marked ``status: deprecated``. Up to and including
adversarial-workflow 1.0.1 the CLI runs a deprecated evaluator without a
word, so a stale name in a body means a review gate that runs on a
superseded model, or on one the provider has shut down, with nothing to
show for it. That happened: a Gate 5 pass ran end to end on deprecated
``code-reviewer-fast`` and was only noticed in retro metrics (2026-09-14).

A "prefer -v2" note was already in the bodies and did not help. So the
names are pinned here, in two layers:

1. **Offline, always** (this is the layer CI runs). The kit declares the
   evaluators it commands in ``COMMANDED_EVALUATORS``. No instruction
   surface may invoke the predecessor of one of them.
2. **Against the installed library** (runs where ``.adversarial/evaluators/``
   is populated; evaluators are gitignored, so CI skips it). No surface
   invokes a name the library marks deprecated. When the install matches
   the pin, every commanded evaluator exists and is live.

Only command forms count: ``adversarial <name>``, ``--evaluator <name>`` and
the provider-qualified ``<provider>/<name>`` that ``adversarial library
install`` takes. A bare mention in prose is not a command, and
``code-reviewer`` is also the name of an agent.

To move to a newer evaluator: change the name in the bodies and in
``COMMANDED_EVALUATORS`` in the same commit, and bump the library pin if the
new evaluator needs a newer release.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

# The evaluators the kit's bodies command, by the phase that calls them.
COMMANDED_EVALUATORS = (
    "arch-review-fast-v2",  # spec time: default gate
    "arch-review-v2",  # spec time: deep tier
    "claude-arch",  # spec time: structural view
    "code-reviewer-fast-v2",  # code time: fast gate, every PR
    "code-reviewer-v2",  # code time: deep tier, logic-shaped changes
    "claude-code",  # code time: security and data handling
)

# Files that tell an agent which evaluator to run. The packaged copies under
# agentive_kit/door/data/ are byte-identical to their sources
# (test_door_data_sync.py), so they are not listed again.
INSTRUCTION_GLOBS = (
    ".claude/agents/*.md",
    ".claude/commands/*.md",
    ".claude/skills/*/SKILL.md",
    ".kit/context/workflows/*.md",
    ".kit/docs/KIT-MIGRATION-PLAYBOOK.md",
    "docs/CROSS-REPO-PATTERN.md",
    "packages/agentive-kit/src/agentive_kit/review_input.py",
)

SUPERSEDED_STATUSES = frozenset({"deprecated", "retired"})

_VERSIONED = re.compile(r"(?P<base>.+)-v(?P<number>\d+)")


def predecessors(name: str) -> list[str]:
    """Names an evaluator replaced: ``x-v3`` -> ``["x", "x-v2"]``."""
    match = _VERSIONED.fullmatch(name)
    if match is None:
        return []
    base = match.group("base")
    return [base] + [f"{base}-v{n}" for n in range(2, int(match.group("number")))]


# Provider directories of the evaluator library.
PROVIDERS = ("anthropic", "google", "mistral", "openai")


def invocation_pattern(name: str) -> re.Pattern[str]:
    """Match the command forms of ``name``, whole name only.

    ``adversarial <name>``, ``--evaluator <name>`` and ``<provider>/<name>``.
    """
    providers = "|".join(PROVIDERS)
    return re.compile(
        rf"(?:\badversarial[ \t]+|--evaluator(?:=|[ \t]+)|\b(?:{providers})/)"
        + re.escape(name)
        + r"(?![\w-])"
    )


def find_invocations(text: str, names) -> list[tuple[int, str]]:
    """Return ``(line_number, name)`` for each command form of ``names``."""
    hits = []
    for name in sorted(names):
        pattern = invocation_pattern(name)
        for number, line in enumerate(text.splitlines(), start=1):
            if pattern.search(line):
                hits.append((number, name))
    return sorted(hits)


def instruction_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for glob in INSTRUCTION_GLOBS:
        files.extend(sorted(root.glob(glob)))
    return files


def scan(root: Path, names) -> list[str]:
    """``path:line: name`` for each invocation of ``names`` under ``root``."""
    found = []
    for path in instruction_files(root):
        text = path.read_text(encoding="utf-8")
        for number, name in find_invocations(text, names):
            found.append(f"{path.relative_to(root)}:{number}: {name}")
    return found


def installed_evaluators(root: Path) -> dict[str, dict]:
    """Read ``name -> evaluator.yml fields`` from an installed library.

    Covers both layouts: the kit's nested ``<provider>/<name>/evaluator.yml``
    and the CLI's flat ``<provider>-<name>.yml``.
    """
    yaml = pytest.importorskip("yaml")
    evaluators_dir = root / ".adversarial" / "evaluators"
    found: dict[str, dict] = {}
    if not evaluators_dir.is_dir():
        return found
    candidates = [
        *evaluators_dir.glob("*/*/evaluator.yml"),
        *evaluators_dir.glob("*.yml"),
    ]
    for path in sorted(candidates):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("name"), str):
            found[data["name"]] = data
    return found


def superseded(evaluators: dict[str, dict]) -> dict[str, str]:
    """``name -> replacement`` for evaluators the library has superseded."""
    result = {}
    for name, data in evaluators.items():
        status = str(data.get("status") or "").strip().lower()
        if status in SUPERSEDED_STATUSES:
            result[name] = str(data.get("replaced_by") or "no replacement named")
    return result


def installed_tag(root: Path) -> str | None:
    """The library tag the install was made from, e.g. ``v0.11.0``."""
    stamp = root / ".adversarial" / "evaluators" / ".installed-version"
    if not stamp.is_file():
        return None
    words = stamp.read_text(encoding="utf-8").split()
    return words[0] if words else None


def pinned_tag(root: Path) -> str | None:
    """The library tag the project pins: config.yml first, pyproject mirror."""
    sources = (
        (
            root / ".adversarial" / "config.yml",
            r'^\s*evaluator_library_version\s*:\s*["\']?([^"\'\s#]+)',
        ),
        (root / "pyproject.toml", r'^\s*library_version\s*=\s*"([^"]+)"'),
    )
    for path, pattern in sources:
        if path.is_file():
            match = re.search(pattern, path.read_text(encoding="utf-8"), re.MULTILINE)
            if match:
                return match.group(1)
    return None


# --- the helpers themselves --------------------------------------------------


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("claude-code", []),
        ("code-reviewer-v2", ["code-reviewer"]),
        ("code-reviewer-fast-v2", ["code-reviewer-fast"]),
        ("arch-review-v4", ["arch-review", "arch-review-v2", "arch-review-v3"]),
    ],
)
def test_predecessors(name, expected):
    assert predecessors(name) == expected


@pytest.mark.parametrize(
    "line",
    [
        "adversarial code-reviewer .adversarial/inputs/X.md",
        "bash -c 'set -a; . ./.env; set +a; adversarial code-reviewer X.md'",
        "| `adversarial code-reviewer` | OpenAI o3 |",
        "adversarial evaluate --evaluator code-reviewer X.md",
        "adversarial evaluate --evaluator=code-reviewer X.md",
        "adversarial  code-reviewer",
        "adversarial library install openai/code-reviewer --yes",
        "ls .adversarial/evaluators/openai/code-reviewer/",
    ],
)
def test_command_forms_are_caught(line):
    assert find_invocations(line, ["code-reviewer"]) == [(1, "code-reviewer")]


@pytest.mark.parametrize(
    "line",
    [
        "adversarial code-reviewer-v2 X.md",
        "adversarial code-reviewer-fast X.md",
        "adversarial library install openai/code-reviewer-v2 --yes",
        "see .claude/agents/code-reviewer.md",
        "adversarial evaluate --evaluator code-reviewer-v2 X.md",
        "Spawn the `code-reviewer` agent for a read-only pass.",
        "The `code-reviewer` evaluator is deprecated; never invoke it.",
        "the adversarial code-review evaluator",
        "cat .adversarial/logs/X--code-reviewer.md",
    ],
)
def test_other_names_and_prose_are_not_caught(line):
    assert find_invocations(line, ["code-reviewer"]) == []


def test_find_invocations_reports_line_numbers():
    text = "intro\nadversarial arch-review a.md\n\nadversarial arch-review-fast b.md\n"
    assert find_invocations(text, ["arch-review", "arch-review-fast"]) == [
        (2, "arch-review"),
        (4, "arch-review-fast"),
    ]


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _evaluator_yml(name: str, extra: str = "") -> str:
    return (
        f"name: {name}\ndescription: d\nmodel: m\napi_key_env: K\n"
        f"output_suffix: -{name}.md\n{extra}prompt: p\n"
    )


def test_installed_evaluators_reads_both_layouts(tmp_path):
    base = tmp_path / ".adversarial" / "evaluators"
    _write(
        base / "google" / "old-fast" / "evaluator.yml",
        _evaluator_yml("old-fast", "status: deprecated\nreplaced_by: old-fast-v2\n"),
    )
    _write(base / "openai-flat.yml", _evaluator_yml("flat"))
    _write(base / "notes.yml", "- just\n- a list\n")
    _write(base / ".installed-version", "v9.9.9 (abc1234)\n")

    evaluators = installed_evaluators(tmp_path)

    assert sorted(evaluators) == ["flat", "old-fast"]
    assert superseded(evaluators) == {"old-fast": "old-fast-v2"}
    assert installed_tag(tmp_path) == "v9.9.9"


def test_nothing_installed_reads_as_empty(tmp_path):
    assert installed_evaluators(tmp_path) == {}
    assert installed_tag(tmp_path) is None
    assert pinned_tag(tmp_path) is None


def test_superseded_handles_retired_and_missing_replacement():
    evaluators = {
        "a": {"status": "retired"},
        "b": {"status": " Deprecated ", "replaced_by": "b-v2"},
        "c": {"status": "active"},
        "d": {},
        "e": {"status": None},
    }
    assert superseded(evaluators) == {"a": "no replacement named", "b": "b-v2"}


def test_pinned_tag_prefers_config_yml(tmp_path):
    _write(
        tmp_path / "pyproject.toml", '[tool.adversarial]\nlibrary_version = "v1.0.0"\n'
    )
    assert pinned_tag(tmp_path) == "v1.0.0"
    _write(
        tmp_path / ".adversarial" / "config.yml",
        'evaluator_library_version: "v2.0.0"    # git tag\n',
    )
    assert pinned_tag(tmp_path) == "v2.0.0"


def test_scan_finds_a_stale_name_in_a_body(tmp_path):
    _write(
        tmp_path / ".claude" / "agents" / "planner.md",
        "# Planner\n\n```bash\nadversarial arch-review-fast task.md\n```\n",
    )
    _write(
        tmp_path / ".claude" / "skills" / "x" / "SKILL.md",
        "adversarial claude-code a.md\n",
    )
    _write(tmp_path / "notes.md", "adversarial arch-review-fast is out of scope here\n")

    assert scan(tmp_path, ["arch-review-fast"]) == [
        ".claude/agents/planner.md:4: arch-review-fast"
    ]


# --- layer 1: offline, runs in CI ---------------------------------------------


def test_bodies_do_not_invoke_a_superseded_name():
    forbidden = {old for name in COMMANDED_EVALUATORS for old in predecessors(name)}
    assert forbidden, "COMMANDED_EVALUATORS names no versioned evaluator"

    stale = scan(REPO, forbidden)

    assert not stale, (
        "These lines invoke an evaluator that has a successor in "
        "COMMANDED_EVALUATORS. The CLI runs the old name without warning, on "
        "a superseded model. Use the current name:\n  " + "\n  ".join(stale)
    )


@pytest.mark.parametrize("name", COMMANDED_EVALUATORS)
def test_each_commanded_evaluator_is_invoked_somewhere(name):
    """A name nobody invokes does not belong in the roster."""
    assert scan(REPO, [name]), (
        f"{name} is in COMMANDED_EVALUATORS but no instruction surface runs it. "
        "Remove it from the roster, or restore the command."
    )


def test_instruction_surfaces_exist():
    """A renamed directory must not turn the guard into a no-op."""
    for glob in INSTRUCTION_GLOBS:
        assert list(REPO.glob(glob)), f"no files match {glob}"


# --- layer 2: against the installed library -----------------------------------


@pytest.fixture(scope="module")
def library():
    evaluators = installed_evaluators(REPO)
    if not evaluators:
        pytest.skip(
            "no evaluators installed under .adversarial/evaluators/ "
            "(gitignored; run `agentive install-evaluators`)"
        )
    return evaluators


def test_bodies_do_not_invoke_a_name_the_library_deprecates(library):
    replaced = superseded(library)

    stale = scan(REPO, replaced)

    assert not stale, (
        "These lines invoke an evaluator the installed library marks "
        "deprecated:\n  "
        + "\n  ".join(
            f"{hit} (use {replaced[hit.rsplit(': ', 1)[1]]})" for hit in stale
        )
    )


def test_commanded_evaluators_are_live_in_the_pinned_install(library):
    installed, pinned = installed_tag(REPO), pinned_tag(REPO)
    if installed != pinned:
        pytest.skip(
            f"installed library is {installed}, the pin is {pinned}: "
            "run `agentive install-evaluators --force`, then re-run"
        )
    replaced = superseded(library)
    missing = [name for name in COMMANDED_EVALUATORS if name not in library]
    dead = [name for name in COMMANDED_EVALUATORS if name in replaced]

    assert not missing, f"library {pinned} does not ship: {', '.join(missing)}"
    assert not dead, "library {} deprecates: {}".format(
        pinned, ", ".join(f"{name} (use {replaced[name]})" for name in dead)
    )
