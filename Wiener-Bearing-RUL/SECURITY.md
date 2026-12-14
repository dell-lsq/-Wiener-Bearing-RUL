# Security and scope

The local CLI reads user-specified CSV files and prints numeric output to standard output. It does not invoke a shell, evaluate file contents, download recordings or use API credentials. It is not a sandbox.

- Work in an isolated directory. Use trusted parent paths and regular local files. Final-component symlinks are rejected, but parent links, Windows junctions, concurrent changes and filesystem races are outside this check.
- Inputs have per-file size and record limits. A large collection can still consume substantial CPU and I/O. The extractor checks file shape and the selected channel. Confirm units and provenance separately.
- Redirection is handled by the calling shell. Use a fresh destination. Never redirect to a source file.
- Proposed tests and Python changes run as code in CI. Review workflow and action updates carefully. The included workflow requests read-only contents, pins checkout to a commit and does not persist checkout credentials. Never give untrusted code secrets or a privileged runner.
- If AI-assisted triage is added, treat issue bodies, logs and diffs as untrusted text. Keep execution, publishing and merging under human control.

Report suspected security problems privately through the repository's Security tab if enabled. If unavailable, request a private contact through an issue without sharing exploit details, sensitive data or credentials. Include the affected revision and impact in the private report.
