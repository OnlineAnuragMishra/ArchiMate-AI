import unittest
from archimate_ai.core import create_draft

class DesignTests(unittest.TestCase):
    def test_compute_and_storage_estimates(self):
        result=create_draft("Virtualization cluster for general purpose virtual machines",40,4,16,20)
        self.assertEqual(result["draft_compute"]["total_vcpu"],160)
        self.assertEqual(result["draft_compute"]["total_ram_gb"],640)
        self.assertGreaterEqual(result["draft_compute"]["estimated_host_count"],2)
        self.assertEqual(result["draft_storage"]["usable_capacity_with_growth_tb"],26.0)
        self.assertTrue(result["human_architect_review_required"])

    def test_invalid_storage_efficiency_rejected(self):
        with self.assertRaises(ValueError):
            create_draft("Storage platform",data_tb=10,usable_efficiency=0)

    def test_empty_workload_rejected(self):
        with self.assertRaises(ValueError):
            create_draft("  ")

if __name__=="__main__": unittest.main()
