# HORAS Zero Cost (HZC)

**Version 0.1.2**

Created and maintained by Els Siagian.

An offline, dependency-free Python policy evaluator for developer-defined cloud resource budgets. It converts local usage snapshots into ALLOW, DEGRADE or HOLD decisions and explains each decision. It is intended for independent developers operating with constrained infrastructure budgets.

This is an independently authored prototype, not an export of the HORAS production system. It makes no network calls and needs no credentials. It is not affiliated with Firebase, Supabase or Cloudflare.

## Quick start

Requires Python 3.10+ (standard library only). From the extracted directory:

```powershell
python -m unittest discover -s tests -v
python hzc.py --policy examples/policy.json --snapshot examples/snapshot.json --now 2026-01-01T12:05:00Z
```

Use `py -3` instead of `python` on Windows if needed. The example intentionally returns DEGRADE (exit code 1). The explicit clock is for reproducible tests only; omit it for real local snapshots. All example numbers and timestamps are synthetic, **not provider plan limits**.

## Input contract

Policy and snapshot are JSON objects with integer `schema: 1` and a `metrics` object. Every policy metric defines an integer `limit`, nonnegative `reserve` smaller than limit, `degrade_percent` between 1 and 99, and a nonempty `window` label. Policy also defines `max_age_seconds`. Metric identifiers in both objects must be nonblank strings. The `reserve` field is mandatory, even when the intended reserve is zero. Omitting it or using an empty or whitespace-only metric identifier returns HOLD.

Each snapshot metric supplies matching `window`, timezone-aware `period_start`, `period_end`, `observed_at`, nonnegative integer `used`, and positive integer `planned`. Numbers must use the same units and accounting scope as the corresponding policy. The caller must obtain trustworthy observations, validate actual provider reset windows, and account for all other consumers of the resource. The engine checks timestamp consistency and staleness, but does not independently verify the provider or reset schedule.

The CLI accepts UTF-8 JSON files up to 1 MiB each, rejects duplicate keys, non-standard numeric constants, and integers longer than 30 digits. Invalid or excessively nested JSON returns HOLD when handled by the parser. These are local input limits, not a security sandbox or provider quotas.

## Decision model

Usable ceiling = limit minus reserve. Projected usage = used plus planned.

| Result | Condition | Exit code |
|---|---|---|
| ALLOW | Below warning threshold | 0 |
| DEGRADE | At/above warning threshold, below usable ceiling | 1 |
| HOLD | At/above usable ceiling, missing, stale or invalid evidence | 2 |

The most restrictive result wins. DEGRADE is a signal for the caller to reduce or defer optional work; it does not modify workloads. HOLD is not a real enforcement mechanism unless the caller implements one. No decision reserves capacity or guarantees that other requests cannot consume the same budget.

## Current limitations

- No provider API adapters, live monitoring, rate estimation, provider pricing data, authentication, shared reservations, distributed coordination, automatic traffic blocking or billing integration.
- No guarantee of zero charges: provider accounting can lag and other workloads can change usage. This tool supplements, not replaces, provider-side billing controls.
- Do not use as a production authorization or admission authority. This project remains isolated from the existing HORAS production HZC authority.
- No claim of real-world users, adoption, external contributions, or provider compatibility testing.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) for changes and tests, and [SECURITY.md](SECURITY.md) for reporting vulnerabilities. Use synthetic examples only. Do not submit credentials, production snapshots, or private HORAS code.

## License

[MIT](LICENSE). Copyright (c) 2026 Els Siagian. The license covers only the files in this standalone project, not other HORAS products or repositories.
