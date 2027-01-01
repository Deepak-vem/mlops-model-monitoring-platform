from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import unittest
from model_monitoring import monitor, population_stability_index
class TestMonitoring(unittest.TestCase):
    def test_stable(self): self.assertEqual(monitor([1,2,3,4],[1,2,3,4]).drift_level,"stable")
    def test_drift(self): self.assertGreater(population_stability_index([1,2,3,4],[20,21,22,23]),0.25)
    def test_missing(self): self.assertIn("missing_data",monitor([1,2,3],[1,None,None]).alerts)
if __name__=="__main__": unittest.main()
