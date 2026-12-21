from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from newsletter.publication_history import check_baseline_history, history_key, read_history, record_publication
from newsletter.storage import atomic, dump


NOW = datetime(2026,12,21,12,tzinfo=timezone.utc)
URL = 'https://github.com/pytorch/pytorch/releases/tag/v2.0.0'


class PublicationHistory(unittest.TestCase):
    def test_verified_confirmation_is_idempotent_and_drafts_do_not_count(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            db = root/'history.sqlite3'
            job = root/'test-edition'
            preview = job/'edition/outputs/v0001/preview'
            preview.mkdir(parents=True,mode=0o700)
            # The existing SQLite-export verification supplies the trusted version in production.
            atomic(preview/'edition.json',dump({'stories':[{'links':[URL],'fact':'A checked change.'}]}))
            job.chmod(0o700)
            self.assertEqual(read_history(db,NOW),(set(),[]))
            self.assertFalse(db.exists())
            with patch('newsletter.publication_history.verify_latest',return_value={'version':1}):
                with self.assertRaisesRegex(ValueError,'version'):
                    record_publication(db,job,2,NOW.isoformat(),NOW)
                with self.assertRaisesRegex(ValueError,'future'):
                    record_publication(db,job,1,(NOW+timedelta(days=1)).isoformat(),NOW)
                past = (NOW-timedelta(days=1)).isoformat()
                self.assertEqual(record_publication(db,job,1,past,NOW)['added'],1)
                self.assertEqual(record_publication(db,job,1,past,NOW)['added'],0)
                with self.assertRaisesRegex(ValueError,'different publication'):
                    record_publication(db,job,1,NOW.isoformat(),NOW)
            self.assertEqual(read_history(db,NOW),({URL},[(URL,'A checked change.')]))
            self.assertEqual(read_history(db,NOW+timedelta(days=61)),({URL},[]))

    def test_new_history_invalidates_ranked_baseline(self):
        with TemporaryDirectory() as directory:
            baseline = Path(directory)
            path = baseline/'claim-review.json'
            atomic(path,dump(dict(history_key=history_key(set()),stories=[dict(url=URL)])))
            check_baseline_history(baseline,set())
            with self.assertRaisesRegex(ValueError,'history changed'):
                check_baseline_history(baseline,{URL})
            atomic(path,dump(dict(stories=[dict(url=URL)])))
            with self.assertRaisesRegex(ValueError,'already in publication'):
                check_baseline_history(baseline,{URL})
