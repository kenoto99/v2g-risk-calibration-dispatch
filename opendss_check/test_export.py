import unittest,csv
import numpy as np
from verify_opendss import ROOT,commands
class ExportTest(unittest.TestCase):
 def test_cases(self):
  for i,r in enumerate(csv.DictReader((ROOT/'results.csv').open())):
   with np.load(ROOT/f'case_{i}.npz') as d:
    n=int(r['network']); self.assertEqual(d['p'].shape,(24,n)); self.assertEqual(d['q'].shape,(24,n)); self.assertTrue(np.isfinite(d['p']).all()); self.assertAlmostEqual(d['loss'].sum(),float(r['loss']),places=5); self.assertEqual(sum(x.startswith('New Line.') for x in commands(d)),n-1)
if __name__=='__main__': unittest.main()
