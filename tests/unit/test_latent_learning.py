import unittest

from atlas.worlds.latent_learning import Prototype, PrototypeSource, experiment
from atlas.worlds.learning import digest


class TestLatentLearning(unittest.TestCase):
    def test_source_delay_and_recipient(self):
        s=PrototypeSource()
        p=Prototype("A","A",(4,4),((.1,)*7,(0.,)*7),digest("latent"))
        self.assertTrue(s.publish(p,"B",0))
        self.assertFalse(s.publish(p,"B",0))
        self.assertIsNone(s.receive("B",1))
        self.assertIsNone(s.receive("A",2))
        self.assertEqual(s.receive("B",2),p)
        s.connected=False
        self.assertFalse(s.publish(p,"B",3))

    def test_transfer_with_swapped_coordinates_does_not_assume_universal_experience(self):
        run=experiment(16_250_019,"A",True)
        self.assertFalse(run["accepted"])
        self.assertFalse(run["source_connected_during_test"])
        self.assertEqual(run["test"]["local"],run["test"]["validated"])
        self.assertGreater(run["test"]["blind"]["brier"],run["test"]["local"]["brier"])


if __name__=="__main__":
    unittest.main()
