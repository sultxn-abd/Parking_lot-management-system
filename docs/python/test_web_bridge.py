import unittest
from web_bridge import WebParking
class TestWebBridge(unittest.TestCase):
    def setUp(self): self.a = WebParking()
    def test_fifo_and_relocation(self):
        self.a.action('demo')
        r=self.a.action('depart','KHI-102')
        self.assertTrue(r['ok'])
        self.assertEqual(r['state']['parked'], ['KHI-101','KHI-103','KHI-104','KHI-105','KHI-106'])
        self.assertEqual(r['state']['waiting'], ['KHI-107'])
        self.assertEqual(r['state']['history']['KHI-102'][0]['fee'],50)
        self.assertTrue(any(f['temporary'] for f in r['frames']))
    def test_move_restore_and_temporary_departure(self):
        self.a.action('demo')
        self.a.action('move')
        self.a.action('move')
        self.assertTrue(self.a.action('depart','KHI-105')['ok'])
        self.assertEqual(self.a.snapshot()['parked'], ['KHI-101','KHI-102','KHI-103','KHI-104','KHI-106'])
    def test_waiting_cancel(self):
        self.a.action('demo')
        self.assertTrue(self.a.action('cancel','KHI-106')['ok'])
        self.a.action('depart','KHI-105')
        self.assertEqual(self.a.snapshot()['parked'][-1],'KHI-107')
    def test_persistence_roundtrip(self):
        self.a.action('demo'); self.a.action('move')
        b=WebParking();b.load(self.a.snapshot())
        self.assertEqual(b.snapshot(),self.a.snapshot())
        self.assertTrue(b.action('restore_all')['ok'])
    def test_validation_and_search(self):
        self.a.action('demo')
        self.assertFalse(self.a.action('arrive','KHI-101')['ok'])
        self.assertFalse(self.a.action('arrive','@@')['ok'])
        self.assertEqual(self.a.action('find','KHI-107')['found']['position'],2)
    def test_reset(self):
        self.a.action('demo'); self.a.action('reset')
        self.assertFalse(self.a.snapshot()['history'])
        self.assertFalse(self.a.snapshot()['parked'])
if __name__=='__main__': unittest.main()
