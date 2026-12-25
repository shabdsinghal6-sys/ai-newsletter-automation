from datetime import datetime, timedelta, timezone
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from newsletter.mac_schedule import mac_resources, tick, read_state
from newsletter.storage import atomic,dump,folder

START = datetime(2026,12,21,20,tzinfo=timezone.utc)
READY = lambda: {'ready':True}


class MacSchedule(unittest.TestCase):
    def test_resource_check_uses_only_the_existing_memory_floor(self):
        command = ['/usr/bin/memory_pressure','-Q']
        with patch('newsletter.mac_schedule.subprocess.run') as run:
            for output, ready in [('System-wide memory free percentage: 30%',True),
                                  ('System-wide memory free percentage: 29%',False),
                                  ('unrecognized output',False)]:
                run.return_value = CompletedProcess(command,0,stdout=output)
                self.assertEqual(mac_resources(), {'memory_ok':ready})
                run.assert_called_with(command,check=True,timeout=5,capture_output=True,text=True)
            run.side_effect = TimeoutExpired(command,5)
            self.assertEqual(mac_resources(), {'memory_ok':False})

    def test_interrupted_collection_resumes_same_batch_after_backoff(self):
        with TemporaryDirectory() as path:
            workspace=Path(path)
            state=workspace/'schedule'
            batch_root=folder(workspace/'release-batches')
            clock=START
            called=[]
            def interrupted(batch, now):
                called.append(batch.name)
                raise TimeoutError('test offline')
            first=tick(state,workspace,clock,interrupted,resources=READY)
            self.assertEqual(first['outcome'],'retry_pending')
            self.assertEqual(first['pending']['id'],1)
            self.assertEqual(called,['scheduled-000001'])
            tick(state,workspace,clock+timedelta(minutes=15),interrupted,resources=READY)
            self.assertEqual(len(called),1)
            def recovered(batch, now):
                called.append(batch.name)
                folder(batch)
            def empty(batch, days, **filters):
                self.assertEqual(batch.parent,batch_root)
                return [],dict(eligible=0,ranking=[])
            with patch('newsletter.mac_schedule.ranked_snapshot',side_effect=empty):
                result=tick(state,workspace,clock+timedelta(hours=1),recovered,resources=READY)
                self.assertIsNone(result['pending'])
                self.assertEqual([row['status'] for row in result['slots']],['thin','thin'])
                self.assertEqual(called,['scheduled-000001','scheduled-000001'])
                self.assertIn('resume_refresh',[row['action'] for row in result['journal']])
                again=tick(state,workspace,clock+timedelta(hours=1,minutes=1),recovered,resources=READY)
                self.assertEqual(again['sequence'],1)

    def test_rollover_flags_missed_deadline_and_does_not_advance_review(self):
        with TemporaryDirectory() as path:
            workspace=Path(path)
            schedule=workspace/'schedule'
            schedule.mkdir(mode=0o700)
            state=read_state(schedule)
            state['slots']=[
                dict(role='primary',due='2026-12-24T08:00:00+05:30',status='awaiting_editorial_review'),
                dict(role='reserve',due='2026-12-28T08:00:00+05:30',status='reviewed_private',
                     refreshed_at='2026-12-21T20:00:00+00:00',draft='reserve-test')]
            atomic(schedule/'state.json',dump(state))
            after=datetime(2026,12,24,3,tzinfo=timezone.utc)
            def fail(*args):
                raise AssertionError('ineligible Mac must not collect')
            result=tick(schedule,workspace,after,fail,resources=lambda:{'memory_ok':False})
            self.assertFalse(result.get('release_allowed',False))
            primary,reserve=result['slots']
            self.assertEqual(primary['draft'],'reserve-test')
            self.assertTrue(primary['refresh_required'])
            self.assertEqual(reserve['status'],'needs_refresh')
            self.assertEqual([e['action'] for e in result['journal']],
                             ['deadline_missed','reserve_rolled_forward'])
