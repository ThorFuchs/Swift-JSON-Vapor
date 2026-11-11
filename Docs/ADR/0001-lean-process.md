# ADR 0001: Lean development and release process

Status: accepted for project workflow, 2026-11-11. Based on Swift-MCP-Server-Core ADR 0001.

Work on a branch, review a pull request, and merge to `main` only after relevant CI checks pass. Use short ADRs for changes to public API, dependencies, platform support, security, and release scope. Maintain the changelog and use SemVer prerelease tags for release candidates. Publishing, pushing, enabling hosted CI, and tagging remain maintainer-controlled actions.

CI and reproducible tests are the primary ongoing evidence; do not create a new dated dossier for every change. Preserve existing qualification records as historical evidence, with their original source and toolchain identities. They do not qualify a new dependency graph. A test plan or disabled job is not a pass. Summarize current release blockers in one current assessment.

Keep the existing RC1 technical decisions until explicitly changed: macOS ARM64 and Linux x86_64, full ASan on both and instrumented HTTP on at least one, a real TSan pass or a narrowly reviewed external-compiler exception, and no performance claim without measurements. Historical two-step approval and public-documentation expectations continue until the maintainer changes them. CI must run in an available, appropriately secured environment; the MCP project's self-hosted runner is not assumed available to this repository. Dependencies retain exact pins until the maintainer changes that policy.
