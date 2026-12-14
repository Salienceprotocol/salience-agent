"""Find and read Claude Code session transcripts (~/.claude/projects/<project>/<session>.jsonl)."""
import glob
import json
import os
import re

PROJECTS = os.path.expanduser(os.environ.get("CLAUDE_PROJECTS_DIR", "~/.claude/projects"))


def project_dir(cwd: str) -> str:
    """Claude Code stores a project's sessions in a folder named after its path, non-alphanumerics -> '-'."""
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(cwd))
    hit = os.path.join(PROJECTS, slug)
    if os.path.isdir(hit):
        return hit
    low = slug.lower()  # Windows drive letters can differ in case
    for d in glob.glob(os.path.join(PROJECTS, "*")):
        if os.path.basename(d).lower() == low:
            return d
    return hit


def sessions(cwd: str) -> list:
    """Session files for this project, newest first."""
    files = glob.glob(os.path.join(project_dir(cwd), "*.jsonl"))
    return sorted(files, key=os.path.getmtime, reverse=True)


def resolve(cwd: str, session: str = None) -> str:
    """A session id, a path, or None for the newest session of the project in cwd."""
    if session and os.path.isfile(session):
        return session
    files = sessions(cwd)
    if session:
        # A prefix only matches sessions of this project. Other projects are searched only for an exact
        # session id, so a short prefix can never pick up another project's conversation.
        files = [f for f in files if os.path.basename(f).startswith(session)]
        if not files and re.fullmatch(r"[A-Za-z0-9_-]+", session):
            files = [f for f in glob.glob(os.path.join(PROJECTS, "*", session + ".jsonl"))
                     if os.path.basename(f) == session + ".jsonl"]
    if not files:
        raise SystemExit(f"No Claude Code session found for {cwd}" + (f" matching {session!r}" if session else "")
                         + f"\n(looked in {project_dir(cwd)}; other projects are searched only for an exact session id)")
    return files[0]


def usage_calls(path: str) -> list:
    """One entry per main-thread API call: the tokens Claude Code actually sent and received.

    context = input + cache read + cache write (everything the model read for that call).
    Streamed replies repeat the same message id on several lines; each id is counted once.
    Sub-agent (sidechain) calls are skipped: they have their own context."""
    seen, calls = set(), []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if not isinstance(d, dict):
                continue
            m = d.get("message")
            m = m if isinstance(m, dict) else {}
            u = m.get("usage")
            u = u if isinstance(u, dict) else None
            if d.get("type") != "assistant" or not u or d.get("isSidechain") or m.get("id") in seen:
                continue
            seen.add(m.get("id"))
            fresh, read, write = u.get("input_tokens", 0), u.get("cache_read_input_tokens", 0), u.get("cache_creation_input_tokens", 0)
            calls.append({"fresh": fresh, "read": read, "write": write, "out": u.get("output_tokens", 0),
                          "context": fresh + read + write, "ts": d.get("timestamp"), "model": m.get("model")})
    return calls
