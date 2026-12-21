# Optional project profiles

Select only the rows that matter. Record supported versions and actual commands in workspace instructions. Verify ignored outputs for the chosen stack.

| Project | Possible additions under `workspace/` | Check before sharing |
| --- | --- | --- |
| Static TypeScript | `src/`, `public/`, `package.json`, `tsconfig.json` | In a full-library checkout, follow [web readiness](../../agents/skills/web-readiness/SKILL.md) and [security checks](../../agents/rules/security-watchouts.md). Validate runtime input and inspect public assets, source maps and embedded configuration. |
| Node.js | `src/`, `tests/`, `package.json` | Test the Command-Line Interface (CLI) or Application Programming Interface (API) and exclude dependencies, coverage and builds. |
| Electron or Tauri | `src/`, `electron/` or `src-tauri/` | Check native bridges and packaged startup. Keep installers local. |
| Godot | `project.godot`, `scenes/`, `scripts/`, `assets/` | Choose import metadata for the engine version. Exclude generated caches and exports. |
| C# | `src/`, `tests/`, solution and `global.json` | Run tests and exclude `bin/`, `obj/` and test output. |
| Compute Unified Device Architecture (CUDA) or TensorFlow | `src/`, `notebooks/`, `experiments/` | Record model and dataset provenance. Exclude data, weights and checkpoints. |
| Apple platforms | Xcode project, app and test targets | Share intended schemes. Exclude user state and DerivedData. |
| Game platforms | `game/`, `assets/`, `tools/` | Verify on target hardware. Keep Software Development Kit (SDK) secrets, restricted documentation and devkit settings private. |
