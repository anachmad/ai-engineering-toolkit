# Phase 3 M1: read-only Manager initial review

Status: draft; the owner approved starting with project scope and read-only `plan`/`doctor`. This is not Phase 3 sign-off, a complete installation plan, or approval to install anything.

## Implemented and tested

- `python3 -B -m manager doctor` and `python3 -B -m manager.cli doctor` read the canonical orchestration policy and selected project-local path metadata; they do not invoke a host or vendor. Registry configuration is distinguished from project configuration, and installation, loadability, invocation, hook trust, workflow testing and compatibility remain `NOT_VERIFIED`.
- `plan` reports `BLOCKED` and exit 1, with commands, file changes, network and hooks explicitly `NOT_VERIFIED`. Empty lists mean unknown effects, not no effects; `installation_authorized` is false. Neither command creates state or a lockfile.
- Project paths are inspected using directory descriptors and no-follow flags where the platform supports them. Unsupported path APIs produce `NOT_VERIFIED`; static symlinks and a simulated path-swap conflict are not followed. The selected profile is user-supplied and not verified against a project manifest.
- Invalid profile, host, duplicate host, global scope, and missing project are rejected. Existing project files are not changed; test fixtures include an unread secret and a conflicting file.

## Verification evidence

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q` — **176 tests passed**, including eight Manager tests and existing Phase 1/2 regressions.
- `python3 -m unittest tests.test_manager_readonly -q` — eight tests passed; both CLI entry points agree, and a project-local path swap is rejected.
- Separate commands against a temporary project: `doctor` exit 0 / `REVIEW_REQUIRED`; `plan` exit 1 / `BLOCKED`; both reported `installation_authorized: false` and candidates as `NOT_VERIFIED`.
- Independent review found ambiguous registry/project status and an intermediate path-swap risk; both were addressed and retested. It did not validate actual vendor install, source authenticity, native host execution, or production use.

## Limits and follow-up

AC-08 is **PARTIAL**: actual proposed vendor commands, diffs, destinations, dependencies, hooks and network effects remain unknown until an immutable provider revision and host-specific adapter are reviewed. Superpowers and GStack are selected for initial assessment but are not pinned or approved for installation. `install`, lock/state, update, rollback, uninstall, global scope, and automatic project snapshot updates are not implemented. Root-path ancestor races and unsupported OS behavior are not proven safe against a hostile concurrent actor; no writes are performed. Linux was tested, not macOS or Windows/WSL. Manager is currently run from the toolkit checkout and is not included in project `share` snapshots.

Before implementing mutation, define and approve M0's state/lock, transaction, backup and approval model; independently review actual vendor versions, licensing/dependencies and host effects. Preserve the router's canonical policy and evidence boundaries.
