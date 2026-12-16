# Agent tools

Run from the repository root with [Git and Python](../../README.md#prerequisites). Both tools use the Python standard library.

- `python agents/tools/start.py ../my-project` creates a new project from a fixed list of files and adds an empty private `_roadmap/`. The parent must exist and the destination must be new. See [startup instructions](../../README.md#start-a-project).
- `python agents/tools/privacy_preflight.py working` scans current files and identity. See [privacy checks](../rules/privacy-and-publication.md) for staged, push, history, reports and optional hooks.
- `python -m unittest discover -s agents/tools/tests -v` runs the scanner and fresh-project tests in temporary repositories.
