"""Check out each open-source build's code at its pinned commit, and MAME's drivers for comparison.

Only code and documentation files are checked out (HDL, .md, .txt); the MiSTer framework (sys/)
and the release builds are skipped. Files are listed from the pinned commit first and checked out
by name, because a pattern that matches nothing (a core with no VHDL) makes git refuse the whole
checkout. Paths Windows cannot hold (names ending in a dot, reserved characters) are skipped.
"""
import concurrent.futures as cf
import json
import os
import re
import shutil

from .paths import MAME_REPO, MANIFEST, PINNED, REPO, jt_checkout
from .sources import git, hist_dir

KEEP = re.compile(r"\.(v|sv|vhd|vhdl|md|txt|qsf|qip)$", re.I)   # .qsf/.qip: which files the build compiles
SKIP = re.compile(r"^(sys|releases)/|[<>:\"|?*]|\.(/|$)")


def pin_repo(c):
    """A build whose repo and commit are known exactly (official, independent databases). Only files
    missing from an earlier checkout are fetched, so adding a file type (v0.5's .qsf/.qip) fills in
    existing checkouts without redoing them.

    That shortcut holds only for the SAME commit. The folder is named after the core, not the
    commit, so when a developer published a newer build, the files both builds share kept the old
    build's contents and only files new to the build arrived: the analysis read a mix of two
    versions. 73 local copies were mixed when this was found (2026-10-31; Escape's Oct 19 build
    was read as its Sep 2 one), and the weekly job restores work/ from its cache, so it had the
    same problem. The commit a folder holds is now recorded beside it, and a folder from any other
    commit, or one with no record, is checked out again from empty."""
    out = os.path.join(PINNED, c["db"], c["core"])
    mark = out + ".commit"
    held = open(mark).read().strip() if os.path.exists(mark) else None
    if held != c["build_commit"] and os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out, exist_ok=True)
    gd = hist_dir(c["repo"])
    sub = (c.get("subdir") or "").strip("/")
    files = [f for f in git(f"--git-dir={gd}", "ls-tree", "-r", "--name-only", c["build_commit"]).stdout.splitlines()
             if KEEP.search(f) and (not sub or f.startswith(sub + "/"))
             and not SKIP.search(f[len(sub) + 1:] if sub else f)]
    files = [f for f in files if not os.path.exists(os.path.join(out, f))]
    if not files:
        if held != c["build_commit"]:   # nothing to fetch (no HDL at all): still record the commit
            open(mark, "w").write(c["build_commit"] + "\n")
        return c["core"], "cached"
    env = dict(os.environ, GIT_INDEX_FILE=os.path.abspath(out + ".index"))
    if os.path.exists(out + ".index.lock"):   # left by a git that died; pin_all runs one per folder
        os.remove(out + ".index.lock")
    err = ""
    for i in range(0, len(files), 200):
        p = git(f"--git-dir={gd}", f"--work-tree={out}", "checkout", c["build_commit"], "--", *files[i:i + 200],
                env=env, timeout=900)
        err = err or (p.stderr.strip()[-200:] if p.returncode else "")
    if os.path.exists(out + ".index"):
        os.remove(out + ".index")
    if not err:
        open(mark, "w").write(c["build_commit"] + "\n")
    return c["core"], err or f"{len(files)} files"


JT_SPARSE = ("/cores/*/hdl/**", "/cores/*/README.md", "/cores/*/doc/*.md", "/cores/*/doc/*.txt",
             "/cores/*/custom/**", "/cores/*/pal/*.txt", "/README.md", "/cores/*/cfg/*.yaml")


def pin_jtcores(commit):
    """A sparse checkout of jtcores at one commit: each core's hdl/, docs, README, and cfg/*.yaml (which
    files a core is built from, fva/scope.py). One clone (work/pinned/jtcores) holds the objects; each
    commit JT builds are pinned to gets its own worktree, since builds from different releases differ."""
    base = os.path.join(PINNED, "jtcores")
    if not os.path.exists(base):
        git("clone", "-q", "--filter=blob:none", "--no-checkout", "https://github.com/jotego/jtcores.git", base, timeout=900)
    d = jt_checkout(commit)
    if not os.path.exists(d):
        git("-C", base, "fetch", "-q", "origin", commit, timeout=900)
        p = git("-C", base, "worktree", "add", "--detach", "--no-checkout", d, commit, timeout=900)
        if p.returncode:
            raise RuntimeError(p.stderr[-300:])
        git("-C", d, "sparse-checkout", "init", "--no-cone")
    git("-C", d, "sparse-checkout", "set", "--no-cone", *JT_SPARSE)
    p = git("-C", d, "checkout", "-q", commit, timeout=900)
    if p.returncode:
        raise RuntimeError(p.stderr[-300:])
    return d


MAME_PIN = os.path.join(REPO, "data", "mame_commit.txt")


def mame():
    """MAME's game drivers (src/mame), plus the video and sound devices that hold its models of
    custom chips (analyze.driver_files, v0.14), at the commit in data/mame_commit.txt.

    Pinned, not master: the weekly run starts from a fresh checkout, and following master would
    move scores whenever MAME's text changed rather than a core's. The pin is moved on purpose,
    for a MAME release that adds many supported games, with a line in RULES.md's history."""
    want = open(MAME_PIN, encoding="utf-8").read().split()[0]
    if not os.path.exists(MAME_REPO):
        os.makedirs(MAME_REPO)
        git("-C", MAME_REPO, "init", "-q")
        git("-C", MAME_REPO, "remote", "add", "origin", "https://github.com/mamedev/mame.git")
    # set on every run, not only at init: the weekly job's cached clone predates src/devices
    git("-C", MAME_REPO, "sparse-checkout", "set", "src/mame", "src/devices/video", "src/devices/sound",
        timeout=1800)
    if git("-C", MAME_REPO, "rev-parse", "HEAD").stdout.strip() != want:
        git("-C", MAME_REPO, "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", want, timeout=1800)
        git("-C", MAME_REPO, "checkout", "-q", "--detach", want, timeout=1800)
    return git("-C", MAME_REPO, "rev-parse", "HEAD").stdout.strip()


def pin_all(pinned):
    """pin_repo for every record, in parallel across folders but one at a time within a folder.

    The folder is named after the core, and a core can have two builds in the manifest. That never
    met until v0.16, because the only databases listing a core's older builds were closed ones with
    nothing to check out. BAZSET's adjacent-source pairs changed it: both builds of a core are read
    from the same folder at the same commit, two threads checked it out into one folder at once,
    and on the first published run (2026-12-15) they fought over the index lock for Chack'n Pop
    and Sega System 1, while for Kaneko Family one emptied the folder under the other and both
    builds came out "source not checked out". Run in turn, the second finds the first's files and
    answers "cached"."""
    groups = {}
    for c in pinned:
        groups.setdefault((c["db"], c["core"]), []).append(c)
    with cf.ThreadPoolExecutor(8) as ex:
        return [r for rs in ex.map(lambda cs: [pin_repo(c) for c in cs], groups.values()) for r in rs]


def run():
    m = json.load(open(MANIFEST, encoding="utf-8"))
    pinned = [c for c in m["cores"] if c["db"] != "jt" and c.get("repo") and c.get("build_commit")]
    res = pin_all(pinned)
    bad = [r for r in res if not (r[1] == "cached" or r[1].endswith("files"))]
    for commit in sorted({c["build_commit"] for c in m["cores"] if c["db"] == "jt" and c.get("build_commit")}):
        pin_jtcores(commit)
    sha = mame()
    print(f"pinned {len(res) - len(bad)}/{len(res)} cores (official + independent databases); problems: {bad[:5]}; MAME {sha[:10]}")
    return sha
