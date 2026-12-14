# Security policy

## Scope

Version 0.1.2 is the current review candidate. HZC processes local JSON files and does not enforce provider limits or guarantee zero charges. It is not a production authorization system or security sandbox.

## Reporting

After publication, use GitHub private vulnerability reporting if enabled. If it is not available, request a private contact channel from the maintainer without posting vulnerability details. Do not publish secrets, real usage snapshots, or private HORAS infrastructure in public issues. Include a minimal synthetic reproducer, affected version, impact, and expected behavior. Avoid testing systems without authorization.

Reports are reviewed on a best-effort basis. No independent security audit or response-time commitment is claimed.

## Safe usage

Use trusted local snapshots, keep provider-side billing controls enabled, and do not treat ALLOW as a reservation of capacity. Error output can include input labels or local paths; review it before sharing.
