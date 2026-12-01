"""The workflow the public tree carries, and the owner's steps to publish.

`.github/workflows/pages.yml` builds the site in the public repository and
deploys it to GitHub Pages. These tests read it as text, because the
standard library reads no YAML. The file is written in one fixed layout, and
the tests hold it to that layout.

They hold four things: that each action is pinned to the full commit the
orchestrator session read from GitHub's API on 2026-11-28, with its version
beside it; that the workflow runs on a push to `main` and on nothing else;
that it asks for no permission but the ones a Pages deployment needs; and
that its commands are the ones the README gives, which install no package
and fetch nothing. They also hold the README's steps for publishing.

Written by an AI builder session (Claude) in step E8.
"""

from __future__ import annotations

import re

from support import REPO_ROOT

WORKFLOW = REPO_ROOT / ".github" / "workflows" / "pages.yml"

# Each action, the full commit it is pinned to, and its version, as the
# orchestrator session read them from GitHub's API on 2026-11-28.
PINS = {
    "actions/checkout": ("3d3c42e5aac5ba805825da76410c181273ba90b1", "v7.0.1"),
    "actions/setup-python": ("6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", "v7.1.0"),
    "actions/configure-pages": ("45bfe0192ca1faeb007ade9deae92b16b8254a0d", "v6.0.0"),
    "actions/upload-pages-artifact": ("fc324d3547104276b827a68afc52ff2a11cc49c9", "v5.0.0"),
    "actions/deploy-pages": ("368f82528645a54fb793d4d04e342629a3f51346", "v5.0.1"),
}

USES = re.compile(r"^\s*(?:- )?(?:uses):\s*(\S+)(.*)$")
RUN = re.compile(r"^\s*(?:- )?run:\s*(.+?)\s*$")


def workflow() -> str:
    return WORKFLOW.read_text(encoding="utf-8")


def readme() -> str:
    return (REPO_ROOT / "README.md").read_text(encoding="utf-8")


def uses() -> list[tuple[str, str]]:
    return [
        (found.group(1), found.group(2).strip())
        for found in map(USES.match, workflow().splitlines())
        if found
    ]


def runs() -> list[str]:
    return [found.group(1) for found in map(RUN.match, workflow().splitlines()) if found]


def job(name: str) -> str:
    """The lines of one job, from its name to the next job or the end."""
    text = workflow()
    start = text.index(f"\n  {name}:\n")
    following = re.search(r"\n  [a-z][a-z-]*:\n", text[start + 1 :])
    return text[start : start + 1 + following.start()] if following else text[start:]


def readme_block_after(marker: str) -> list[str]:
    """The lines of the first fenced block in the README after a marker."""
    text = readme()
    start = text.index(marker)
    opening = text.index("```\n", start) + 4
    return text[opening : text.index("```", opening)].strip().splitlines()


def test_each_action_is_pinned_to_its_full_commit_with_its_version_beside_it() -> None:
    used = uses()
    assert sorted(action.split("@")[0] for action, _ in used) == sorted(PINS)
    for action, comment in used:
        name, _, commit = action.partition("@")
        assert re.fullmatch(r"[0-9a-f]{40}", commit), action
        assert (commit, comment) == (PINS[name][0], f"# {PINS[name][1]}"), action


def test_no_action_is_named_by_a_branch_or_a_tag() -> None:
    for line in workflow().splitlines():
        if "uses:" in line:
            assert re.search(r"@[0-9a-f]{40} # v\d+\.\d+\.\d+$", line), line


def test_it_runs_on_a_push_to_main_and_on_nothing_else() -> None:
    text = workflow()
    # The block under `on:` names one event and one branch, and nothing else.
    triggers = text.split("\non:\n", 1)[1].split("\n\n", 1)[0]
    assert triggers == "  push:\n    branches: [main]"
    assert text.count("\non:") == 1


def test_it_asks_for_no_permission_but_the_ones_a_pages_deployment_needs() -> None:
    text = workflow()
    # The workflow gives none of its own, and each job gives its own few.
    assert "\npermissions: {}\n" in text
    assert re.findall(r"^  [a-z][a-z-]*:$", text.split("\njobs:\n", 1)[1], flags=re.MULTILINE) == [
        "  build:",
        "  deploy:",
    ]

    def given(name: str) -> list[str]:
        block = job(name).split("    permissions:\n", 1)[1]
        return [line.strip() for line in block.splitlines() if line.startswith("      ") and ": " in line][:2]

    assert given("build")[:1] == ["contents: read"]
    assert given("deploy") == ["pages: write", "id-token: write"]
    assert text.count("permissions:") == 3
    assert "write-all" not in text and "read-all" not in text
    # The build job writes nowhere, and the checkout keeps no token.
    settings = [
        line
        for line in job("build").split("    steps:", 1)[0].splitlines()
        if not line.lstrip().startswith("#")
    ]
    assert not [line for line in settings if "write" in line]
    assert "persist-credentials: false" in job("build")
    # The job that deploys runs none of the study's code.
    assert "run:" not in job("deploy") and "actions/checkout" not in job("deploy")
    assert "needs: build" in job("deploy")
    assert "name: github-pages" in job("deploy")


def test_its_commands_are_the_ones_the_readme_gives_in_the_same_order() -> None:
    given = readme_block_after("It sets up Python 3.13 and runs these three commands:")
    assert runs() == given
    assert runs() == [
        "python -m fleetrecord validate --release",
        "python -m fleetrecord build --out _site",
        "python -m fleetrecord sitecheck _site",
    ]
    # It deploys the folder that the build wrote and the site check read.
    assert "\n          path: _site\n" in job("build")
    assert 'python-version: "3.13"' in job("build")


def test_it_installs_no_package_and_fetches_nothing() -> None:
    text = workflow()
    for word in ("pip", "install", "requirements", "fetch ", "curl", "wget", "cache"):
        assert word not in "\n".join(runs()), word
    assert "pip install" not in text
    assert "fleetrecord fetch" not in text


def test_the_readme_gives_the_owners_steps_to_publish_in_order() -> None:
    text = readme()
    steps = text[text.index("### Publishing the public tree") : text.index("## Tests")]
    assert "Publishing is the owner's act. No session publishes, pushes or creates an account." in steps
    order = [
        ".venv\\Scripts\\python -m fleetrecord export --out <folder>",
        "create a new public repository named `ai-security-incidents`",
        "git init -b main",
        'git config user.name "11thNomad"',
        # Put together here, so that the README alone holds the placeholder.
        'git config user.email "<id>+11thNomad' + '@users.noreply.github.com"',
        "git commit -m",
        "git push -u origin main",
        "turn on GitHub Pages with GitHub Actions as its source",
    ]
    places = [steps.index(words) for words in order]
    assert places == sorted(places)
    # The author is set for that repository only.
    assert "--global" not in steps.replace("so give no `--global`", "")
    assert "The owner finds the id in their GitHub email settings" in steps
    # No number stands in the place of the id.
    assert not re.search(r"\d+\+11thNomad@", steps)
    # The first commit states the AI involvement, as SPEC.md asks.
    commit = next(line for line in steps.splitlines() if "git commit -m" in line)
    assert "AI sessions (Claude) drafted the files" in commit and "the owner reviewed them" in commit
    assert "git remote add origin https://github.com/11thNomad/ai-security-incidents.git" in steps
