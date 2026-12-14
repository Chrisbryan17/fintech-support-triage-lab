import unittest
from replay import cases, run, state_aware

class ReplayTests(unittest.TestCase):
    def test_fixture_counts_and_baseline(self):
        self.assertEqual(len(cases()), 48)
        expected = run()['metrics']
        self.assertEqual((expected['baseline']['correct'], expected['state_aware']['correct']), (29, 40))
        self.assertEqual((expected['baseline']['premature_handoffs'], expected['state_aware']['premature_handoffs']), (6, 0))
        self.assertEqual((expected['baseline']['wrong_or_unsupported_route'], expected['state_aware']['wrong_or_unsupported_route']), (5, 0))
    def test_ownership_preempts_even_an_urgent_ticket(self):
        c = next(c for c in cases() if c['id'] == 'T25')
        self.assertEqual(state_aware(c), 'handoff')
        self.assertEqual(state_aware(dict(c, owner='human')), 'silent')
    def test_missing_state_and_outage_are_different(self):
        c = next(c for c in cases() if c['id'] == 'T22')
        self.assertEqual(state_aware(c), 'clarify')
        self.assertEqual(state_aware(dict(c, status='unavailable')), 'queue')
    def test_no_automatic_reply_after_takeover(self):
        for arm in run()['metrics'].values():
            self.assertEqual(arm['reply_after_takeover'], 0)

if __name__ == '__main__':
    unittest.main()
