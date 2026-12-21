import unittest

from newsletter.semantic_duplicates import deduplicate


def source(url, *passages):
    return dict(release={'html_url':url}, passages=passages, suggested_indices=list(range(len(passages))))


class SemanticDuplicates(unittest.TestCase):
    def test_lower_ranked_paraphrase_removed_and_distinct_suggestion_retained(self):
        front = source('upstream','Cohere’s speech recognizer produces time-stamped transcripts for long recordings.')
        second = source('downstream','The Cohere recognizer marks transcript timing when processing long recordings.',
                        'The client now supports replaying saved tool calls without contacting the API.')
        retained,audit = deduplicate(lambda *a, **kw: {'same_change':True}, [front,second], [])
        self.assertEqual(retained,[front,second|{'suggested_indices':[1]}])
        self.assertEqual(audit['suppressed'][0]['matched_url'],'upstream')
        self.assertEqual(audit['suppressed'][0]['match'],'semantic')

    def test_disagreement_retains_candidate_and_history_match_suppresses(self):
        row = source('new','Release redundant request state in default SSE streams.')
        past = [('old','Default SSE streams now discard redundant request state during a stream.')]
        replies = iter([True,False])
        retained,_ = deduplicate(lambda *a, **kw: {'same_change':next(replies)},[row],past)
        self.assertEqual(retained,[row])
        retained,audit = deduplicate(lambda *a, **kw: {'same_change':True},[row],past)
        self.assertEqual(retained,[])
        self.assertEqual(audit['suppressed'][0]['kind'],'publication')
