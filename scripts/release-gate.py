#!/usr/bin/env python3
"""Offline release gate for a measured Crimson Agent run. Exit 0 only on a complete pass."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median, mean
import re
import sys

# Freeze inputs independently from the submitted result bundle.
PINS = {
    'web.json': '05bd9881091748a5c2e22810810911cba3fd69cac6f728705b0fd41aa718c045',
    'assets.json': 'da6ce5ada9c95ac34f1c5498f91184a7cc10a0d56b87695cf95d31fb84ff6d45',
    'flows.json': '446fd79bdc310cef868408d873b377f754fd1c3631d5ffd01f620b68aa79a8b4',
    'references.json': 'cc53c2b7ce3c676f1b69982781017cde4811fcf051239db92c548735510897fb',
}
WARM_ANSWERS = 'ac4a136072555a503fd6dc129448785c71d37a27ab6b809c05439f97d31f24a7'
ROLES = ('previous', 'current')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'duplicate JSON key')
    return obj


def read(path):
    def finite(s):
        n = float(s)
        require(math.isfinite(n), 'non-finite JSON number')
        return n

    def parse(s):
        return json.loads(s, object_pairs_hook=unique, parse_constant=finite, parse_float=finite)
    data = path.read_bytes()
    if path.suffix == '.jsonl':
        return [parse(line) for line in data.splitlines()]
    return parse(data)


def positive(n, zero=False):
    require(type(n) in (int, float) and math.isfinite(n) and (n >= 0 if zero else n > 0),
            'invalid measurement ' + repr(n))
    return n


def percentile95(values):
    return sorted(values)[math.ceil(len(values)*.95)-1]


def cpu(folder, prefix, expected):
    rounds = []
    for block in range(1, 4):
        data = read(folder / f'cpu-{prefix}-{block}.json')
        rows = data['rounds']
        require(data['browsers'] == 20 and len(rows) == 6 and data['verified'] == 960,
                f'{prefix} block {block} requires 6 rounds of 20 × 8')
        for row in rows:
            require(row['sha256'] == expected and row['verified'] == 160, 'wrong CPU build or edit count')
            require(len(row['startup_cpu_ms']) == 20 and all(positive(n) for n in row['startup_cpu_ms']),
                    'missing startup CPU')
            for phase in ('load', 'edit', 'idle'):
                p = row[phase]
                times = [positive(n, phase == 'idle') for n in p['cpu_ms']]
                require(len(times) == 20, 'CPU requires exactly 20 processes')
                pct = 100 * sum(times) / (20 * positive(p['wall_ms']))
                require(math.isclose(pct, positive(p['percent_one_core'], True)), f'{phase} CPU total mismatch')
        for phase in ('load', 'edit', 'idle'):
            require(math.isclose(data['percent_one_core'][phase], median(r[phase]['percent_one_core'] for r in rows)),
                    f'{phase} CPU summary mismatch')
            if phase != 'idle':
                cost = median(n/(8 if phase == 'edit' else 1) for r in rows for n in r[phase]['cpu_ms'])
                require(math.isclose(cost, data['median_cpu_ms'][phase]), f'{phase} CPU cost mismatch')
        rounds.extend(rows)
    result = {}
    for phase in ('edit', 'load'):
        costs = [t/(8 if phase == 'edit' else 1) for row in rounds for t in row[phase]['cpu_ms']]
        result[phase+'_cpu_ms'] = median(costs)
        result['mean_'+phase+'_cpu_ms'] = mean(costs)
        result[phase+'_cpu_pct'] = median(r[phase]['percent_one_core'] for r in rounds)
        result['cpu_batch_'+phase+'_ms'] = median(r[phase]['wall_ms'] for r in rounds)
    return result


def trial(r, expected):
    require(r['sha256'] == expected, 'wrong binary hash')
    require(r['app'] == '/playwright/todos.html' and r['clock'] == 'monotonic wall ms', 'wrong app or clock')
    require(r['sessions'] == r['correct'] == r['peak_processes'] == len(r['results']) == 20
            and r['edits_per_session'] == 8 and r['verified_edits'] == 160, 'expected 20 × 8 complete edits')
    pids, edits = set(), []
    for i, s in enumerate(r['results'], 1):
        require(s['session'] == i and s['status'] == 'ok' and s['calls'] == 26, f'incomplete session {i}')
        require(s['labels'] == [f'Session {i:02d} task {j:02d}' for j in range(1, 9)], f'labels in session {i}')
        require(type(s['pid']) is int and s['pid'] > 0, 'invalid process ID')
        pids.add(str(s['pid']))
        times = [positive(n) for n in s['edit_ms']]
        require(len(times) == 8 and sum(times) <= positive(s['batch_ms']) + .005
                and s['batch_ms'] <= positive(r['batch_edit_ms']) + .005
                and positive(s['load_ms']) <= positive(r['batch_load_ms']) + .005,
                f'inconsistent timings for session {i}')
        edits.extend(times)
    require(len(pids) == 20 and median(edits) == r['median_edit_ms'], 'duplicate process or wrong median')
    peaks = []
    for stage in ('loaded', 'finished'):
        info = r[stage]['by_pid']
        require(set(info) == pids and r[stage]['processes'] == 20, f'{stage} PID mismatch')
        total = sum(positive(x['footprint_mib']) for x in info.values())
        require(math.isclose(total, r[stage]['footprint_mib']), f'{stage} memory total')
    for pid, p in r['finished']['by_pid'].items():
        peak = positive(p['lifetime_mib'])
        require(peak >= max(p['footprint_mib'], r['loaded']['by_pid'][pid]['footprint_mib']),
                f'peak below sampled memory for {pid}')
        peaks.append(peak)
    samples = [r['loaded'], *r['editing_samples'], r['finished']]
    require(all(s['processes'] == 20 for s in samples), 'changed process count')
    sampled = max(positive(s['footprint_mib']) for s in samples)
    require(sampled == r['observed_peak_footprint_mib'] and sampled <= sum(peaks), 'sampled peak mismatch')
    return edits, peaks


def concurrent(rows, role, expected):
    require(len(rows) == 24, 'expected 24 paired rounds')
    edits, peaks, runs = [], [], []
    for i, pair in enumerate(rows):
        require(pair['round'] == i and list(pair)[1:] == list(ROLES)[::1 if i%2 == 0 else -1],
                f'round {i} order mismatch')
        r = pair[role]
        times, maxima = trial(r, expected)
        edits.extend(times)
        peaks.extend(maxima)
        runs.append(r)
    return dict(edit_p50_ms=median(edits), edit_p95_ms=percentile95(edits),
                batch_load_ms=median(r['batch_load_ms'] for r in runs),
                batch_edit_ms=median(r['batch_edit_ms'] for r in runs),
                loaded_mib=median(r['loaded']['footprint_mib']/20 for r in runs),
                sampled_peak_mib=median(r['observed_peak_footprint_mib']/20 for r in runs),
                peak_p50_mib=median(peaks), peak_p95_mib=percentile95(peaks), peak_max_mib=max(peaks),
                peaks_at_or_over_20=sum(n >= 20 for n in peaks))


def throughput(folder, hashes):
    stats, rows = read(folder/'steady.json'), read(folder/'steady.jsonl')
    names = {s['sha256']: k for k, s in stats.items()}
    require(len(names) == len(stats) == 3 and set(hashes.values()) <= names.keys(), 'steady build hashes')
    require(all(re.fullmatch('[0-9a-f]{64}', h) for h in names), 'invalid steady hashes')
    ids = {r['id'] for r in rows}
    require(len(ids) == 729 and len(rows) == len({(r['round'], r['id']) for r in rows}) == 2187,
            'expected 729 unique reads × 3')
    answers = {}
    for r in rows:
        require(r['round'] in range(3) and sorted(r['order']) == sorted(stats), 'steady round or builds')
        for k in stats:
            v = r[k]
            require(v['status'] == 'ok' and answers.setdefault(r['id'], v['digest']) == v['digest'],
                    'steady answer mismatch')
    signature = json.dumps(answers, sort_keys=True, separators=(',', ':')).encode()
    require(digest(signature) == WARM_ANSWERS, 'steady workload or answers changed')
    warm = {}
    for role, h in hashes.items():
        k = names[h]
        by_task = {uid:[] for uid in ids}
        rss = []
        for row in rows:
            by_task[row['id']].append(positive(row[k]['ms']))
            if 'rss_kib' in row[k]:
                rss.append(positive(row[k]['rss_kib']) / 1024)
        require(len(rss) == 90, f'{role} warm RSS coverage')
        samples = [median(v) for v in by_task.values()]
        rate = 1000 * len(rows) / sum(r[k]['ms'] for r in rows)
        metrics = dict(median_ms=median(samples), p95_ms=percentile95(samples),
                       rss_mib=median(rss), correct_per_second=rate)
        require(stats[k]['passed'] == 729 and all(math.isclose(v, stats[k][key]) for key,v in metrics.items()),
                f'{role} warm summary mismatch')
        warm[role] = dict(warm_p50_ms=metrics['median_ms'], warm_p95_ms=metrics['p95_ms'],
                          warm_rss_mib=metrics['rss_mib'], reads_per_second=rate)
    return warm


def accuracy(folder, results, base_hash, summary):
    def index(rows):
        return unique([(r['id'], r) for r in rows])

    def answers(name):
        return {uid: row['results']['crimson'] for uid, row in index(read(results/name)).items()}

    tasks = index(read(results.parent/'web.json'))
    saved = read(results/'saved.jsonl')
    require(len(saved) == 1800 and {(s['id'], s['round']) for s in saved}
            == {(uid, i) for uid in tasks for i in range(3)}, 'saved cohort mismatch')
    for s in saved:
        v = s['results']['crimson']
        require(v['status'] == 'ok' and v['digest'] == tasks[s['id']]['expected'], 'saved DOM regression')

    actions, refs = answers('actions.jsonl'), read(results/'references.json')
    flows = index(read(results/'flows.json'))
    require(actions.keys() == flows.keys() == refs.keys(), 'interactive cohort mismatch')
    for uid, v in actions.items():
        require(v['status'] == 'ok' and v['digest'] in {digest(x.encode()) for x in refs[uid].values()},
                f'{uid} wrong interactive answer')
        if flows[uid]['category'] == 'auth':
            require(v['verified'] is True and v['grants'] >= 1, f'{uid} missing session proof')

    baseline, parity = read(folder/'baseline.json'), read(folder/'parity.json')
    fresh, observed = read(results/'current.json'), answers('isolated.jsonl')
    require(fresh.keys() == observed.keys() == tasks.keys(), 'incomplete same-input replay')
    require(baseline['previous'] == parity['previous'] == base_hash, 'parity baseline mismatch')
    require(baseline['answers'].keys() == (tasks.keys() | flows.keys()), 'wrong baseline workload')
    transfers = unique([(r['page'], r) for r in read(results/'transfers.jsonl')])
    require(transfers.keys() == {t['page'] for t in tasks.values()} and
            all(x['status'] == 'ok' and re.fullmatch('[0-9a-f]{64}', x['sha256']) for x in transfers.values()),
            'incomplete transfer cohort for same-input replay')
    for uid, v in {**observed, **actions}.items():
        require(baseline['answers'][uid] == {k:v.get(k) for k in ('status', 'digest', 'answer_bytes')},
                f'{uid} changed on identical input')
    exact = sum(v.get('digest') == fresh[uid]['expected'] for uid, v in observed.items() if fresh[uid])
    require(exact > 0, 'no exact fresh references')
    require(parity['differences'] == {} and parity['stats'] == dict(
        fresh_checked=600, fresh_matched=600, current_fresh_exact=exact, previous_fresh_exact=exact,
        interactive_checked=400, interactive_matched=400), 'parity totals mismatch')

    for group, n in [('saved', 600), ('spa', 300), ('auth', 100)]:
        result = summary[group]
        require(result['n'] == result['crimson']['correct'] == n, group+' score')
    require(summary['saved']['crimson']['strict'] == 600, 'saved strict score')
    return dict(saved=600, interactive=400, same_input=1000, fresh_exact=exact)


def live(folder, results, summary):
    tasks = read(results.parent/'web.json')
    rows = unique([(r['id'], r['results']['crimson']) for r in read(results/'live.jsonl')])
    require(len(tasks) == len(rows) == 600, 'live cohort mismatch')
    # Judge the current page against the same bytes. A network failure
    # cannot be waived as content drift just because local replay passed.
    wire = read(folder / 'wire.json')
    for name in ('web.json', 'live.jsonl'):
        require(wire['hashes'][name] == summary['hashes'][name], f'stale wire audit for {name}')
    require(wire['details'].keys() == rows.keys(), 'incomplete live audit')
    correct = exact = 0
    for t in tasks:
        uid = t['id']
        v, w = rows[uid], wire['details'][uid]
        answer = v.get('digest')
        accepted = answer is not None and answer in (t['expected'], t['inner'])
        require(accepted == (v['status'] in ('ok', 'visible')), 'live status and answer disagree')
        correct += accepted
        require(re.fullmatch('[0-9a-f]{64}', v.get('source_sha256', ''))
                and w.get('body') == v['source_sha256'] and w['live_answer'] == answer
                and w['frozen_status'] == v['status'], f'{uid} missing or mismatched live capture')
        if w['rows'] == 0:
            require(v['status'] == 'no_match' and answer is None and w['dom'] is None
                    and w['outcome'] == 'selector_absent', f'{uid} invalid missing selector')
        else:
            require(positive(w['rows']) and w['outcome'] == 'exact' and answer is not None
                    and answer == w['dom'], f'{uid} live answer differs on identical HTML')
            exact += 1
    require(exact >= 599 and wire['stats']['exact'] == exact, 'live exact coverage below 599/600 or misreported')
    require(summary['web']['n'] == 600 and summary['web']['crimson']['correct'] == correct
            and summary['total']['n'] == 1000 and summary['total']['crimson']['correct'] == correct+400,
            'invalid live totals')
    return dict(same_response_exact=exact, public_correct=correct, public_total=600, overall_correct=correct+400, total=1000)


def evaluate(root, base, candidate):
    root = root.resolve()
    if root.name == 'evidence':
        root = root.parent
    folder, results = root/'evidence', root/'benchmark/results'
    failures = []
    metrics = {k:{} for k in ROLES}
    hashes = {}
    output = dict(hashes=hashes, metrics=metrics, failures=failures)

    def check(label, fn):
        try:
            return fn()
        except (OSError, ValueError, LookupError, TypeError, ArithmeticError, AttributeError, RecursionError) as err:
            failures.append(f'{label}: {err}')
            return None

    for role, binary in zip(ROLES, (base, candidate)):
        def binary_hash():
            b = binary.read_bytes()
            require(len(b) > 0, 'empty executable')
            return digest(b)
        hashes[role] = check(role, binary_hash)
    if hashes['previous'] == hashes['current']:
        failures.append('base and candidate binaries must be distinct')
    def identity():
        meta = read(results/'environment.json')['crimson']
        require(meta['sha256'] == hashes['current'] and meta['bytes'] == candidate.stat().st_size,
                'environment does not match candidate')
    check('environment', identity)
    summary = check('benchmark', lambda:read(results/'summary.json')) or {}
    for name in [*PINS, 'saved.jsonl', 'actions.jsonl', 'isolated.jsonl',
                 'live.jsonl', 'transfers.jsonl', 'current.json']:
        def verify():
            file = (results.parent if name == 'web.json' else results)/name
            h = digest(file.read_bytes())
            require(h == summary['hashes'][name] and h == PINS.get(name, h), 'SHA-256 mismatch')
        check(name, verify)
    output['accuracy'] = check('accuracy', lambda:accuracy(folder, results, hashes['previous'], summary))
    output['live'] = check('live', lambda:live(folder, results, summary))
    warm = check('steady', lambda:throughput(folder, hashes))
    pairs = check('paired', lambda:read(folder/'peak20.jsonl'))
    for role, prefix in zip(ROLES, ('BASE', 'CB')):
        if warm:
            metrics[role].update(warm[role])
        metrics[role].update(check(prefix+' CPU', lambda:cpu(folder, prefix, hashes[role])) or {})
        if pairs is not None:
            metrics[role].update(check(prefix+' React', lambda:concurrent(pairs, role, hashes[role])) or {})

    old, new = metrics['previous'], metrics['current']
    for name, limit in [('edit_cpu_pct',18), ('load_cpu_pct',20), ('edit_cpu_ms',1.8),
                        ('mean_edit_cpu_ms',1.8), ('edit_p50_ms',10), ('edit_p95_ms',10), ('peak_max_mib',20)]:
        strict = name in ('edit_p50_ms', 'edit_p95_ms', 'peak_max_mib')
        if name in new and (new[name] >= limit if strict else new[name] > limit):
            failures.append(f"{name} {new[name]:.6g} must be {'<' if strict else '<='} {limit}")
    for name, now in new.items():
        if name not in old or name.endswith('_pct') or name == 'peaks_at_or_over_20':
            continue
        regressed = now < old[name] if name == 'reads_per_second' else now > old[name]
        if regressed:
            failures.append(f'{name} regressed from {old[name]:.6g} to {now:.6g}')
    output['passed'] = not failures
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='run folder containing evidence/ and benchmark/')
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    result = evaluate(args.root, args.base, args.candidate)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        print('PASS' if result['passed'] else 'BLOCKED')
        for section in ('accuracy', 'live'):
            print(section, result[section])
        for role, stats in result['metrics'].items():
            print(role, ' '.join(f'{k}={v:.5g}' for k,v in stats.items()))
        for problem in result['failures']:
            print('-', problem)
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
