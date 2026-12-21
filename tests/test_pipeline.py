import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
from newsletter.__main__ import CLOCK, prepare, run, lock
from newsletter.research import load, rank, ROOT
from newsletter.editorial import choose, draft, render, check
from newsletter.schedule import slots, availability, transition
from newsletter.storage import store, save, backup, verify, atomic

ROWS=load(ROOT/'fixtures/articles.json')
LEDGER=load(ROOT/'config/ledger.json')
SOURCES=load(ROOT/'config/sources.json')


def ranked(rows=ROWS,used=()):
    return rank(rows,LEDGER,SOURCES,CLOCK,used)


class Research(unittest.TestCase):
    def test_baseline(self):
        items,reasons=ranked()
        self.assertEqual(len(items),8)
        self.assertEqual(reasons,dict(duplicate=1,date=1,unsupported=1,restricted=2,
                                      identity=1,unsafe=2,low_value=1,conflict=1))
        self.assertEqual(items[0]['event'],'captions')
        self.assertEqual(items,ranked(ROWS[::-1])[0])

    def test_discovery_cannot_confirm(self):
        self.assertFalse(ranked([ROWS[0],ROWS[1]|{'url':'https://guide.example/hint'}])[0])

    def test_no_unverified_numbers(self):
        self.assertFalse(ranked([ROWS[0],ROWS[1]|{'evidence':'99 users'}])[0])

    def test_history(self):
        self.assertNotIn('captions',[i['event'] for i in ranked(used=['captions'])[0]])

    def test_rejected_urls(self):
        for url in ['https://atlas.example@evil.example/a','file:///etc/passwd',
                    'https://atlas.example/a?token=x','https://127.0.0.1/x',
                    'https://atlas.example/%2e%2e','https://atlas.example:443/x']:
            self.assertIn('identity',ranked([ROWS[0]|{'url':url}])[1])

    def test_malformed(self):
        for row in [None,[],{},ROWS[0]|{'score':100},ROWS[0]|{'event':123},
                    ROWS[0]|{'evidence':'a\u202eb'},ROWS[0]|{'evidence':'x'*601}]:
            self.assertEqual(ranked([row])[0],[])

    def test_date(self):
        for d in ['2027-01-01T00:00Z','2026-12-19','2026-11-01T00:00Z','yesterday']:
            self.assertIn('date',ranked([ROWS[0]|{'date':d}])[1])

    def test_batch_limit(self):
        with self.assertRaises(ValueError):
            ranked(ROWS*100)

    def test_json_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data'
            for data in ['{"k":1,"k":2}',' '*262145]:
                p.write_text(data)
                with self.assertRaises(ValueError):
                    load(p)

    def test_low_value(self):
        self.assertNotIn('weak',[i['event'] for i in ranked()[0]])


class Editorial(unittest.TestCase):
    def test_escalation(self):
        self.assertEqual(choose('speech',lambda t,k: '{}' if t=='small' else
                         json.dumps(dict(event=k,choice='reviewed'))),'strong')

    def test_bad_responses(self):
        for raw in ['{}','x'*513,'[]','{"event":"x","choice":"reviewed","extra":1}',
                    '{"event":"x","event":"x","choice":"reviewed"}',None]:
            with self.assertRaises(ValueError):
                choose('x',lambda t,k:raw)

    def test_timeout(self):
        def fail(tier,key):
            raise TimeoutError
        with self.assertRaises(ValueError):
            draft(ranked()[0],LEDGER,fail)

    def test_number_drift(self):
        with self.assertRaises(ValueError):
            draft(ranked()[0],LEDGER|{'speech':LEDGER['speech']|{'fact':'Speaks 40 languages.'}})

    def test_changed_text(self):
        match=ranked()[0][0]
        story=draft([match],LEDGER)[0]['stories'][0]
        with self.assertRaises(ValueError):
            check(story|{'why':'unsupported'},LEDGER[match['event']],match)

    def test_fewer_stories(self):
        self.assertEqual(len(draft(ranked()[0][:1],LEDGER)[0]['stories']),1)
        with self.assertRaises(ValueError):
            draft([],LEDGER)

    def test_html(self):
        issue=draft(ranked()[0],LEDGER)[0]
        issue['intro']='<script>alert(1)</script>'
        self.assertNotIn('<script>',render(issue)['edition.html'])
        issue['stories'][0]['links']=['javascript:x']
        with self.assertRaises(ValueError):
            render(issue)


class Persistence(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def test_offline_end_to_end(self):
        with patch('socket.socket',side_effect=AssertionError('network')):
            result=run(self.root)
            self.assertEqual((result['stories'],result['buffer']),(6,2))
            self.assertFalse(result['release_allowed'])
            path=self.root/'outputs/v0001'
            self.assertTrue((path/'COMPLETE').exists())
            for p in path.rglob('*'):
                self.assertEqual(p.stat().st_mode & 0o077,0)
            self.assertEqual(len(list((path/'preview').iterdir())),3)

    def test_reuse(self):
        run(self.root)
        self.assertEqual(run(self.root)['mode'],'reused')
        with store(self.root) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM snapshots').fetchone(),(1,))

    def test_lock(self):
        with lock(self.root),self.assertRaises(BlockingIOError):
            run(self.root)

    def test_recover_export(self):
        with patch('newsletter.storage.atomic',side_effect=OSError),self.assertRaises(OSError):
            run(self.root)
        marker=self.root/'outputs/v0001/COMPLETE'
        self.assertFalse(marker.exists())
        self.assertEqual(run(self.root)['mode'],'reused')
        self.assertTrue(marker.exists())

    def test_atomic(self):
        target=self.root/'file'
        atomic(target,'before')
        with patch('os.replace',side_effect=OSError),self.assertRaises(OSError):
            atomic(target,'after')
        self.assertEqual(target.read_text(),'before')

    def test_rollback(self):
        with store() as db:
            db.execute('CREATE TRIGGER stop BEFORE INSERT ON jobs BEGIN SELECT RAISE(ABORT,"stop"); END;')
            with self.assertRaises(sqlite3.IntegrityError):
                save(db,{'v':1})
            self.assertEqual(db.execute('SELECT count(*) FROM snapshots').fetchone(),(0,))

    def test_restore(self):
        dest=self.root/'copy'
        with store() as db:
            save(db,prepare(db)[0])
            backup(db,dest)
            with self.assertRaises(FileExistsError):
                backup(db,dest)
            with closing(sqlite3.connect(dest)) as saved,store() as restored:
                saved.backup(restored)
                verify(restored)
                self.assertEqual(list(db.iterdump()),list(restored.iterdump()))

    def test_corrupt(self):
        run(self.root)
        (self.root/'demo.sqlite3').write_bytes(b'invalid database')
        with self.assertRaises(sqlite3.DatabaseError):
            run(self.root)

    def test_changed_snapshot(self):
        with store() as db:
            save(db,{'v':1})
            db.execute("UPDATE snapshots SET payload='altered'")
            with self.assertRaises(ValueError):
                verify(db)

    def test_symlink(self):
        (self.root/'demo.sqlite3').symlink_to(self.root/'other')
        with self.assertRaises(PermissionError):
            run(self.root)

    def test_access(self):
        self.root.chmod(0o755)
        with self.assertRaises(PermissionError):
            run(self.root)

    def test_buffer(self):
        with store() as db:
            payload,_=prepare(db)
            main=json.loads(payload['internal']['evidence.json'])
            buf=json.loads(payload['internal']['buffer.json'])
            self.assertTrue(buf['refresh_required'])
            self.assertFalse({r['event'] for r in main}&{r['event'] for r in buf['evidence']})
            db.execute("INSERT INTO history VALUES ('captions','earlier')")
            self.assertNotIn('captions',prepare(db)[0]['internal']['evidence.json'])


class Calendar(unittest.TestCase):
    def test_slots(self):
        mon,thu=slots(CLOCK)
        self.assertEqual(mon.isoformat(),'2026-12-21T08:00:00+05:30')
        self.assertEqual(thu.weekday(),3)
        self.assertEqual(slots(mon+timedelta(seconds=1)),[thu,mon+timedelta(days=7)])

    def test_conditions(self):
        policy=dict(awake=True,online=True,idle=True,charging=True,free_mib=8192)
        due=slots(CLOCK)[0]
        for key in policy:
            self.assertEqual(availability(CLOCK,due,**(policy|{key:False})),'deferred')
        self.assertEqual(availability(CLOCK,due,**(policy|{'free_mib':1024})),'deferred')
        self.assertEqual(availability(CLOCK,due,**policy),'eligible')
        self.assertEqual(availability(due+timedelta(seconds=1),due,**policy),'missed')

    def test_approval(self):
        params=dict(reviewed='v1',current='v1',refreshed=CLOCK,now=CLOCK,due=slots(CLOCK)[0],quality=True)
        state='preliminary'
        for action in ('validate','approve','recheck'):
            state=transition(state,action,**params)
        self.assertEqual(state,'publication-ready')
        for change in [{'quality':False},{'refreshed':CLOCK-timedelta(hours=3)}]:
            self.assertEqual(transition('approved','recheck',**(params|change)),'preliminary')
        with self.assertRaises(ValueError):
            transition('approved','recheck',**(params|{'current':'v2'}))
        with self.assertRaises(ValueError):
            transition('preliminary','approve',**params)


class VerifyExport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        run(self.root)
        self.target = self.root / 'outputs/v0001'

    def test_reread(self):
        from newsletter.storage import verify_latest
        self.assertTrue(verify_latest(self.root)['export_matches_database'])
        self.assertFalse(verify_latest(self.root)['release_allowed'])

    def test_changed_preview(self):
        from newsletter.storage import verify_latest
        (self.target / 'preview/edition.txt').write_text('edited')
        with self.assertRaises(ValueError):
            verify_latest(self.root)
        run(self.root)
        self.assertTrue(verify_latest(self.root)['export_matches_database'])

    def test_missing_marker(self):
        from newsletter.storage import verify_latest
        (self.target / 'COMPLETE').unlink()
        with self.assertRaises(FileNotFoundError):
            verify_latest(self.root)

    def test_extra_internal_file_in_preview(self):
        from newsletter.storage import verify_latest
        (self.target / 'preview/qa.json').write_text('{}')
        with self.assertRaises(ValueError):
            verify_latest(self.root)
        with self.assertRaises(ValueError):
            run(self.root)
        self.assertFalse((self.target / 'COMPLETE').exists())

    def test_no_database_created_when_missing(self):
        from newsletter.storage import verify_latest
        other = self.root / 'fresh'
        other.mkdir(mode=0o700)
        with self.assertRaises(FileNotFoundError):
            verify_latest(other)
        self.assertEqual(list(other.iterdir()), [])

    def test_foreign_key_damage(self):
        with store() as db:
            db.execute('PRAGMA foreign_keys=OFF')
            db.execute("INSERT INTO jobs(version,result) VALUES (100,'reused')")
            with self.assertRaises(ValueError):
                verify(db)
