import unittest
from engine import build,features,demo
class EngineTest(unittest.TestCase):
    def test_pipeline(self):
        s=build(); self.assertGreater(len(s['fleet']),0); self.assertTrue(s['fleet'].prediction.ge(0).all()); self.assertTrue(s['fleet'].health.between(0,100).all()); self.assertGreaterEqual(s['metrics']['mae'],0)
    def test_trailing_features(self):
        d=demo(); a=features(d); b=features(d[d.cycle<=10]); self.assertAlmostEqual(a.loc[0,'s2_avg'],b.loc[0,'s2_avg'])
if __name__=='__main__': unittest.main()
