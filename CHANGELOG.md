# Changelog

## 0.2.0 (unreleased)

Security and robustness fixes before a first public release.

- **Fixed:** an end tag before a start tag in a pasted handoff made handoff stripping loop forever.
  An unclosed start tag now drops the rest of that message.
- **Security:** `/fresh` no longer puts the task into a shell command. Claude saves the task with its
  Write tool to `.salience/task.txt`, then runs one fixed, exactly pre-approved command
  (`salience-agent handoff --task-file .salience/task.txt --append-request`). No wildcard permission.
- **Security:** tool output (files, command output, web pages) in a handoff is quoted and labelled as
  untrusted data; the handoff tells the next session not to follow instructions inside it. Web
  fetch/search output is cut to 600 characters. Handoff marker tags are neutralised in every role, and
  tool output can no longer pose as a tool call.
- **Security:** obvious secrets (API keys such as `sk-…`, `ghp_…`, `AKIA…`, private-key blocks,
  `key/token/secret/password = <long value>`) are replaced with `[REDACTED]`.
- **Privacy:** `.salience/` gets its own `.gitignore` (`*`) so handoffs are never committed;
  `handoff-stats.json` stores the session id, not the transcript's absolute path.
- **Fixed:** `-s PREFIX` only matches this project's sessions; other projects are searched for an
  exact session id only.
- **Fixed:** `fresh --run` / `--print-mode` and the printed command never carry the user's prompt on
  the command line (it is in the handoff file, or sent through stdin), so `&`, `|`, `%`, quotes or
  `$(…)` in a prompt are never interpreted by `cmd.exe` or a shell.
- **Fixed:** `install --hook` reports a non-strict-JSON settings file and changes nothing; settings are
  written atomically; an existing `.claude/commands/fresh.md` is kept unless `--force`.
- **Fixed:** transcripts with invalid UTF-8 or JSONL lines that are not objects no longer crash.
- **Packaging:** depends on `salience-management>=0.2.1`; LICENSE, NOTICE and metadata added.
- New: `handoff --task-file FILE|-` and `--append-request`; `install --force`.

## 0.1.0

- First internal MVP: `status`, `sessions`, `handoff`, `fresh`, `savings`, `install`, `hook`.
