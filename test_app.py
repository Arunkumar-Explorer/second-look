from app import Pair, TRACKS, Handler, HTTPServer
from threading import Thread
from urllib.request import urlopen
from urllib.error import HTTPError
import unittest

class Checks(unittest.TestCase):
    def setUp(self):
        self.p = Pair()
        self.c,self.l = self.p.coach,self.p.learner

    def test_isolation(self):
        self.assertIsNone(Pair().render(self.c))
        self.assertNotIn(self.l,self.p.render(self.c))
        self.assertNotIn(self.c,self.p.render(self.l))

    def test_no_free_text(self):
        self.assertFalse(self.p.update(self.c,'assign','message'))
        self.assertFalse(self.p.update(self.l,'assign','rates'))
        self.assertFalse(self.p.update(self.l,'0','1'))
        self.assertTrue(self.p.update(self.c,'assign','rates'))
        self.assertFalse(self.p.update(self.c,'assign','cause'))
        self.assertFalse(self.p.update(self.l,'0','hello'))
        self.assertFalse(self.p.update(self.c,'0','0'))

    def test_all_paths(self):
        for track,(_,hint,one,two) in TRACKS.items():
            for a in range(3):
                for b in range(3):
                    p=Pair()
                    p.update(p.coach,'assign',track)
                    self.assertNotIn(hint,p.render(p.learner))
                    self.assertTrue(p.update(p.learner,'0',str(a)))
                    self.assertIn(hint,p.render(p.learner))
                    self.assertNotIn(one[3],p.render(p.coach))
                    self.assertFalse(p.update(p.learner,'0',str(a)))
                    self.assertTrue(p.update(p.learner,'1',str(b)))
                    self.assertFalse(p.update(p.learner,'2','0'))
                    self.assertEqual(p.render(p.coach).count('<strong>Correct'),int(a==one[2])+int(b==two[2]))
                    self.assertIn(two[3],p.render(p.learner))

    def test_browser_flow_over_http(self):
        with HTTPServer(('127.0.0.1',0),Handler) as server:
            server.pair=self.p
            worker=Thread(target=server.serve_forever,daemon=True)
            worker.start()
            def read(path,data=None):
                with urlopen(f'http://127.0.0.1:{server.server_port}'+path,data,timeout=3) as reply:
                    return reply.read().decode()
            try:
                self.assertIn('Waiting',read(self.l))
                self.assertIn('0 of 2',read(self.c,b'step=assign&choice=rates'))
                self.assertIn('Complaints',read(self.l))
                self.assertIn('Take a second look',read(self.l,b'step=0&choice=0'))
                with self.assertRaises(HTTPError) as e:
                    read(self.l,b'step=0&choice=1')
                self.assertEqual(e.exception.code,409)
                self.assertIn('What changed?',read(self.l,b'step=1&choice=0'))
                self.assertIn('promising change',read(self.c))
            finally:
                server.shutdown()
                worker.join()

if __name__ == '__main__':
    unittest.main()
