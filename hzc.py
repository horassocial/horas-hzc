"""Offline quota decision engine. No cloud access or enforcement."""
import argparse
import json
import sys
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

VERSION = '0.1.2'
MAX_JSON_BYTES = 1024 * 1024
LEVEL = {'ALLOW': 0, 'DEGRADE': 1, 'HOLD': 2}


def integer(v, label, minimum=0):
    if type(v) is not int or v < minimum:
        raise ValueError(f'{label}: expected integer >= {minimum}')
    return v


def timestamp(v):
    if not isinstance(v, str):
        raise ValueError('timestamp must be an ISO-8601 string')
    t = datetime.fromisoformat(v.replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('timestamp requires timezone')
    return t.astimezone(timezone.utc)


def unique_object(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f'duplicate JSON key: {k}')
        out[k] = v
    return out


def reject_constant(value):
    raise ValueError('non-standard JSON numeric constant')


def bounded_int(value):
    # Bound conversion work consistently across supported Python versions.
    if len(value.lstrip('-')) > 30:
        raise ValueError('JSON integer exceeds 30 digits')
    return int(value)


def load_json(path):
    with path.open('rb') as f:
        raw = f.read(MAX_JSON_BYTES + 1)
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError('JSON input exceeds 1 MiB')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object,
                      parse_constant=reject_constant, parse_int=bounded_int)


def evaluate(policy, snapshot, now):
    """Evaluate one caller-supplied snapshot. HOLD on invalid/missing evidence."""
    try:
        if not isinstance(policy, dict) or not isinstance(snapshot, dict):
            raise ValueError('policy and snapshot must be objects')
        if not isinstance(now, datetime) or now.tzinfo is None:
            raise ValueError('evaluation time requires timezone')
        if type(policy.get('schema')) is not int or policy['schema'] != 1 or type(snapshot.get('schema')) is not int or snapshot['schema'] != 1:
            raise ValueError('unsupported schema')
        max_age = integer(policy['max_age_seconds'], 'max_age_seconds', 1)
        rules = policy['metrics']
        usage = snapshot['metrics']
        if not isinstance(rules, dict) or not rules or not isinstance(usage, dict):
            raise ValueError('nonempty policy metrics and snapshot metrics objects required')
        if any(not isinstance(name, str) or not name.strip() for name in rules):
            raise ValueError('metric identifiers must be nonblank strings')
        if any(not isinstance(name, str) or not name.strip() for name in usage):
            raise ValueError('snapshot metric identifiers must be nonblank strings')
        if set(usage) - set(rules):
            raise ValueError('unexpected snapshot metric')
        rows = []
        for name, rule in sorted(rules.items()):
            limit = integer(rule['limit'], f'{name}.limit', 1)
            if 'reserve' not in rule:
                raise ValueError(f'{name}: reserve is required (explicit zero is allowed)')
            reserve = integer(rule['reserve'], f'{name}.reserve')
            if reserve >= limit:
                raise ValueError(f'{name}: reserve must be below limit')
            threshold = integer(rule['degrade_percent'], f'{name}.degrade_percent', 1)
            if threshold >= 100:
                raise ValueError(f'{name}: degrade_percent must be below 100')
            if not isinstance(rule['window'], str) or not rule['window']:
                raise ValueError(f'{name}: window required')
            row = {'metric': name, 'usable_limit': limit - reserve}
            try:
                value = usage[name]
                if value['window'] != rule['window']:
                    raise ValueError('window mismatch')
                start = timestamp(value['period_start'])
                end = timestamp(value['period_end'])
                at = timestamp(value['observed_at'])
                if not start <= at <= now < end:
                    raise ValueError('future, expired or inconsistent period')
                if (now - at).total_seconds() > max_age:
                    raise ValueError('stale evidence')
                used = integer(value['used'], 'used')
                planned = integer(value['planned'], 'planned', 1)
                projected = used + planned
                percent = Fraction(projected * 100, limit - reserve)
                state = 'HOLD' if projected >= limit - reserve else ('DEGRADE' if percent >= threshold else 'ALLOW')
                row.update(state=state, used=used, planned=planned, projected=projected,
                           reason='usable ceiling reached' if state == 'HOLD' else 'warning threshold reached' if state == 'DEGRADE' else 'below warning threshold')
            except (KeyError, TypeError, ValueError, OverflowError) as exc:
                row.update(state='HOLD', reason=f'invalid or missing evidence: {exc}')
            rows.append(row)
        return {'schema': 1, 'state': max((r['state'] for r in rows), key=LEVEL.get), 'metrics': rows}
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return {'schema': 1, 'state': 'HOLD', 'metrics': [], 'reason': f'invalid policy or snapshot: {exc}'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--policy', required=True, type=Path)
    p.add_argument('--snapshot', required=True, type=Path)
    p.add_argument('--now', help='Explicit ISO-8601 clock for reproducible synthetic tests only')
    args = p.parse_args()
    try:
        result = evaluate(load_json(args.policy), load_json(args.snapshot), timestamp(args.now) if args.now else datetime.now(timezone.utc))
    except RecursionError:
        result = {'schema': 1, 'state': 'HOLD', 'metrics': [], 'reason': 'JSON nesting too deep'}
    except (OSError, ValueError, TypeError, OverflowError) as exc:
        result = {'schema': 1, 'state': 'HOLD', 'metrics': [], 'reason': str(exc)}
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return LEVEL[result['state']]


if __name__ == '__main__':
    sys.exit(main())
