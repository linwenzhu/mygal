# MyGal M22-R2 strict router

This Host-only Cordis bundle targets DSH `0.2.2-rc.5` and the isolated
`m22-router-test` profile. It registers `mygal_strict_delegate` as an
inspection tool and denies `llm/stream` while mounted. It has no paid dispatch
path or automatic metadata discovery. See MyGal's `R2_HANDOFF.md` for the
fixed installation, registration check and rollback steps.

The package adapts the control flow of `dsh-model-router` v0.4.0 at
`f97a824f8ad4c5d507762a6a46874cb32a5778a8`. The original MIT notice is
included in LICENSE. R1 supplies the route validation, exact live-Session
authorization checks, and offline router with the flat rc.5 activation
shape. The Host entry adds the supported Session observation, Cordis
registration and an unconditional inference veto. The shipped offline code
retains its permission requirements and cannot be entered through the
Host tool. The standalone R1 ledger remains the offline reconciliation
implementation.

From this directory run `sh build.sh --check` to verify the installed
module copies. `sh build.sh` regenerates them from R1 and `src/index.mjs`.
Use `sh tests/run-tests.sh` for the permission-scoped tests and
`sh tests/run-rc5-smoke.sh /absolute/path/to/dsh` for the real loader and
service check with an in-process synthetic adapter. Neither starts Web.
