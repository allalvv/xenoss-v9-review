"""Read-only integrity checks. Does not execute submission, task, or reviewer code."""
import hashlib
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_files(base, recorded):
    for name, digest in recorded.items():
        assert sha(base / name) == digest, base / name


def trial(base, tag):
    job = base / 'jobs' / tag
    [run] = job.glob(tag + '__*')
    data = read(run / 'result.json')
    assert data['exception_info'] is None and data['agent_info']['name'] == 'oracle', run
    assert data['verifier_result']['rewards']['reward'] == float((run / 'verifier/reward.txt').read_text()), run
    return run, data


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so integrity assertions are enabled.')
    reviews = screens = links = 0
    for report in [root / 'README.md', *root.rglob('Comparison.md')]:
        for link in re.findall(r'\]\(([^)]+)\)', report.read_text()):
            assert (report.parent / link).exists(), (report, link)
            links += 1
    for source in root.rglob('source.json'):
        check_files(source.parent / 'frozen', read(source)['hashes'])
    for index in root.rglob('review-map.json'):
        base = index.parent
        manifest = read(base / 'manifest.json')
        assert manifest['source_record_sha256'] == sha(base / 'source.json'), base
        assert set(manifest['results']) == set(read(index)), base
        for tag, meta in read(index).items():
            check_files(base / 'views' / tag, meta['view'])
            check_files(base / 'tasks' / tag, meta['inputs'])
            run, data = trial(base, tag)
            row = manifest['results'][tag]
            assert data['id'] == row['trial_id'] and data['task_checksum'] == row['task_checksum'], run
            assert read(run.parent / 'result.json')['id'] == row['job_id'], run
            assert data['verifier_result']['rewards']['reward'] == 1, run
            ballot = base / 'ballots' / (tag + '.json')
            assert sha(ballot) == row['ballot_sha256'] == sha(run / 'artifacts/app/output/ballot.json'), run
            assert sha(ballot) == sha(base / 'tasks' / tag / 'solution/ballot.json'), run
            assert read(ballot)['total'] == row['total'] == sum(row['marks'].values()), run
            assert read(run / 'verifier/review.json')['total'] == row['total'], run
            reviews += 1
    for index in root.rglob('task-hashes.json'):
        base = index.parent
        check_files(base / 'tasks', read(index))
        for task in (base / 'tasks').iterdir():
            run, data = trial(base, task.name)
            actual = read(run / 'artifacts/app/output/status.json')
            expected = read(task / 'tests/expected.json')
            cases = read(base / 'cases.json')
            assert read(task / 'environment/cases.json') == [x[1] for x in cases], task
            assert expected == [[x[0], x[2]] for x in cases], task
            assert len(actual) == len(expected), task
            hits = sum(a == correct for a, (_, correct) in zip(actual, expected))
            assert hits == read(run / 'verifier/review.json')['correct'], run
            assert hits / len(actual) == data['verifier_result']['rewards']['reward'], run
            screens += 1
    v7 = root / 'XENOSS_20261224_Harbor_V7' / 'final'
    check_files(v7 / 'submission-copy/v7', read(v7 / 'final.json')['files'])
    check_files(v7 / 'frozen', read(v7 / 'screen-source-hashes.json'))
    v6 = root / 'XENOSS_20261224_Harbor_V6' / 'revision/release'
    check_files(v6 / 'frozen', read(v6 / 'final-hashes.json'))
    assert (reviews, screens) == (35, 14)
    print(f'Verified {reviews} review replays, {screens} screen trials and {links} links.')
