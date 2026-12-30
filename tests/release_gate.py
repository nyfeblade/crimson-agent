"""Synthetic offline tests. No compiler, browsers, benchmark downloads or shared cache."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main, mock
import importlib.util
import json
import subprocess
import sys

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/release-gate.py'
spec = importlib.util.spec_from_file_location('gate', SCRIPT)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
BASE, CB = gate.digest(b'base'), gate.digest(b'candidate')


def write(path, obj):
    if path.suffix == '.jsonl':
        path.write_text(''.join(json.dumps(r)+'\n' for r in obj))
    else:
        path.write_text(json.dumps(obj))
    return gate.digest(path.read_bytes())


def react(h):
    per_pid = {str(i): dict(footprint_mib=15, lifetime_mib=18) for i in range(1, 21)}
    memory = dict(by_pid=per_pid, processes=20, footprint_mib=300)
    sessions = [dict(session=i, pid=i, status='ok', calls=26, edit_ms=[6]*8, load_ms=80,
                     batch_ms=50, labels=[f'Session {i:02d} task {j:02d}' for j in range(1, 9)])
                for i in range(1, 21)]
    return dict(sha256=h, correct=20, sessions=20, peak_processes=20, edits_per_session=8, verified_edits=160,
                app='/playwright/todos.html', clock='monotonic wall ms', median_edit_ms=6, results=sessions,
                loaded=memory, finished=memory, editing_samples=[], observed_peak_footprint_mib=300,
                batch_edit_ms=60, batch_load_ms=100)


def cpu(h):
    def phase(n, wall):
        return dict(cpu_ms=[n]*20, percent_one_core=n*100/wall, wall_ms=wall)
    row = dict(sha256=h, startup_cpu_ms=[2]*20, verified=160, edit=phase(8, 50),
               load=phase(20, 100), idle=phase(0, 500))
    return dict(browsers=20, rounds=[row]*6, verified=960, median_cpu_ms=dict(load=20, edit=1),
                percent_one_core=dict(load=20, edit=16, idle=0))


class ReleaseGate(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.e = self.root/'evidence'
        self.e.mkdir()
        self.r = self.root/'benchmark/results'
        self.r.mkdir(parents=True)
        (self.root/'base').write_bytes(b'base')
        (self.root/'cb').write_bytes(b'candidate')

    def evaluate(self):
        return gate.evaluate(self.root, self.root/'base', self.root/'cb')

    def test_missing_evidence_fails_even_optimized(self):
        proc = subprocess.run([sys.executable, '-O', str(SCRIPT), str(self.root), '--base',
                               str(self.root/'base'), '--candidate', str(self.root/'cb'), '--json'],
                              capture_output=True)
        self.assertEqual(proc.returncode, 1)
        self.assertIn('peak20.jsonl', str(json.loads(proc.stdout)['failures']))

    def test_corrupt_cpu(self):
        for i in range(1, 4):
            write(self.e/f'cpu-CB-{i}.json', cpu(CB))
        self.assertEqual(gate.cpu(self.e, 'CB', CB)['edit_cpu_pct'], 16)
        for key, value in [('cpu_ms', [1]*19), ('percent_one_core', 0), ('wall_ms', 0),
                           ('cpu_ms', [float('nan')]*20)]:
            record = cpu(CB)
            record['rounds'][0]['edit'][key] = value
            write(self.e/'cpu-CB-1.json', record)
            with self.subTest(key=key), self.assertRaises(ValueError):
                gate.cpu(self.e, 'CB', CB)

    def test_reject_changed_sessions(self):
        for change in [dict(pid=2), dict(calls=25), dict(labels=['fake']*8), dict(edit_ms=[1]*7),
                       dict(status='timeout'), dict(edit_ms=[False]*8)]:
            trial = react(CB)
            trial['results'][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                gate.trial(trial, CB)
        with self.assertRaises(ValueError):
            gate.trial(react(BASE), CB)

    def cohorts(self):
        # Small local values, full sample counts. Only input pins change.
        h = gate.digest(b'synthetic')
        ok = dict(status='ok', digest=h, answer_bytes=9)
        refs = {f'action{i}': {'dom':'synthetic'} for i in range(400)}
        flows = [dict(id=k, category='spa' if n < 300 else 'auth') for n,k in enumerate(refs)]
        pages = [dict(id=f'web{i}', page=f'id{i%378}', expected=h, inner=h) for i in range(600)]
        def observations(ids, result):
            return [dict(id=k, results={'crimson':result}) for k in ids]
        public = observations([t['id'] for t in pages], ok)
        counts = {k:dict(n=n, crimson=dict(correct=n, strict=n)) for k,n in
                  dict(total=400, web=0, auth=100, spa=300, saved=600).items()}
        counts['total']['n'], counts['web']['n'] = 1000, 600
        records = {
            'web.json': pages, 'assets.json': {}, 'references.json': refs, 'flows.json': flows,
            'saved.jsonl': [dict(x, round=i) for i in range(3) for x in public],
            'actions.jsonl': observations(refs, dict(ok, verified=True, grants=1)),
            'isolated.jsonl': public, 'current.json': {r['id']:{'expected':h} for r in public},
            'transfers.jsonl': [dict(page=f'id{i}', status='ok', sha256=h) for i in range(378)],
            'live.jsonl': observations([t['id'] for t in pages], dict(status='mismatch', digest=CB, source_sha256=h)),
        }
        hashes = {k:write((self.r.parent if k=='web.json' else self.r)/k, rows) for k,rows in records.items()}
        write(self.r/'summary.json', dict(counts, hashes=hashes))
        wire = {t['id']: dict(rows=1, outcome='exact', live_answer=CB, dom=CB,
                              frozen_status='mismatch', body=h) for t in pages}
        write(self.e/'wire.json', dict(details=wire, hashes=hashes, stats=dict(exact=600)))
        write(self.e/'baseline.json', dict(previous=BASE, answers={k:ok for k in [*refs, *records['current.json']]}))
        write(self.e/'parity.json', dict(previous=BASE, differences={}, stats=dict(
            fresh_checked=600, fresh_matched=600, previous_fresh_exact=600, current_fresh_exact=600,
            interactive_checked=400, interactive_matched=400)))
        programs = {'previous':BASE,'current':CB,'third':h}
        tasks = {f'task{i}':h for i in range(729)}
        write(self.e/'steady.json', {k:dict(sha256=v, passed=729, correct_per_second=100,
                                            median_ms=10, p95_ms=10, rss_mib=2)
                                     for k,v in programs.items()})
        write(self.e/'steady.jsonl', [dict(id=k, round=i, order=list(programs),
            **{p:dict(ok, ms=10, **({'rss_kib':2048} if n%25==0 else {})) for p in programs})
            for n,k in enumerate(tasks) for i in range(3)])
        with_pins = mock.patch.dict(gate.PINS, {k:hashes[k] for k in gate.PINS})
        with_answers = mock.patch.object(gate, 'WARM_ANSWERS', gate.digest(
            json.dumps(tasks, sort_keys=True, separators=(',', ':')).encode()))
        for patch in (with_pins, with_answers):
            patch.start()
            self.addCleanup(patch.stop)

    def test_targets_and_direction(self):
        self.cohorts()
        for i in range(1, 4):
            write(self.e/f'cpu-BASE-{i}.json', cpu(BASE))
            write(self.e/f'cpu-CB-{i}.json', cpu(CB))
        old, new = react(BASE), react(CB)
        pairs = [dict(round=i, **dict([('previous', old), ('current', new)][::1 if i%2 == 0 else -1]))
                 for i in range(24)]
        write(self.e/'peak20.jsonl', pairs)
        write(self.r/'environment.json', dict(crimson=dict(sha256=CB, bytes=9)))
        result = self.evaluate()
        self.assertTrue(result['passed'], result['failures'])
        self.assertEqual(result['live']['public_correct'], 0)
        stats = gate.read(self.e/'steady.json')
        stats['current'].update(correct_per_second=50, median_ms=20, p95_ms=20, rss_mib=4)
        write(self.e/'steady.json', stats)
        rows = gate.read(self.e/'steady.jsonl')
        for row in rows:
            row['current']['ms'] = 20
            if 'rss_kib' in row['current']:
                row['current']['rss_kib'] = 4096
        write(self.e/'steady.jsonl', rows)
        new['finished']['by_pid']['1']['lifetime_mib'] = 20
        new['batch_edit_ms'] = 110
        for s in new['results'][:2]:
            s.update(edit_ms=[10]*8, batch_ms=85)
        write(self.e/'peak20.jsonl', pairs)
        (self.r/'flows.json').write_text('{}')
        (self.root/'base').write_bytes(b'wrong')
        failures = ' '.join(self.evaluate()['failures'])
        for issue in ['flows.json', 'wrong CPU build', 'edit_p95_ms', 'peak_max_mib']:
            self.assertIn(issue, failures)
        (self.root/'base').write_bytes(b'base')
        failures = ' '.join(self.evaluate()['failures'])
        for issue in ['batch_edit_ms regressed', 'reads_per_second regressed', 'warm_p50_ms', 'warm_p95_ms', 'warm_rss_mib']:
            self.assertIn(issue, failures)

    def test_cpu_and_load_thresholds(self):
        self.cohorts()
        for i in range(1, 4):
            write(self.e/f'cpu-BASE-{i}.json', cpu(BASE))
            block = cpu(CB)
            row = block['rounds'][0]
            row['edit'].update(cpu_ms=[16]*20, percent_one_core=32)
            row['load'].update(cpu_ms=[25]*20, percent_one_core=25)
            block['percent_one_core'].update(edit=32, load=25)
            block['median_cpu_ms'].update(edit=2, load=25)
            write(self.e/f'cpu-CB-{i}.json', block)
        failures = ' '.join(self.evaluate()['failures'])
        for issue in ('edit_cpu_pct', 'load_cpu_pct', 'mean_edit_cpu_ms', 'edit_cpu_ms',
                      'mean_load_cpu_ms regressed', 'load_cpu_ms regressed'):
            self.assertIn(issue, failures)

    def test_unverified_live_read(self):
        self.cohorts()
        audit = gate.read(self.e/'wire.json')
        item = audit['details']['web0']
        for change in [dict(body='other'), dict(dom=BASE), dict(rows=0), dict(outcome='capture_missing')]:
            with self.subTest(change=change):
                audit['details']['web0'] = dict(item, **change)
                write(self.e/'wire.json', audit)
                self.assertIn('live: web0', str(self.evaluate()['failures']))

    def test_accuracy(self):
        self.cohorts()
        for file, message in [('baseline.json','changed on identical input'),('parity.json','parity totals')]:
            p = self.e/file
            data = gate.read(p)
            original = p.read_bytes()
            if file == 'baseline.json':
                data['answers']['web1']['digest'] = 'wrong'
            else:
                data['stats']['interactive_checked'] = 399
            write(p, data)
            self.assertIn(message, str(self.evaluate()['failures']))
            p.write_bytes(original)
        saved = gate.read(self.r/'saved.jsonl')
        saved[0]['results']['crimson']['status'] = 'mismatch'
        write(self.r/'saved.jsonl', saved)
        self.assertIn('saved DOM regression', str(self.evaluate()['failures']))


if __name__ == '__main__':
    main()
