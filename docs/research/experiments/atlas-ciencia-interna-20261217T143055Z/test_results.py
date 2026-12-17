import unittest
from benchmark import run
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r=run()
    def test_fractal_exponent(self): self.assertAlmostEqual(self.r['geometry']['fractal_slope'],self.r['geometry']['theory'])
    def test_uniform(self): self.assertGreater(self.r['geometry']['uniform_slope']-self.r['geometry']['fractal_slope'],.15)
    def test_finite_resolution(self): self.assertAlmostEqual(self.r['geometry']['fractal_fine_slope'],0)
    def test_collapse(self): self.assertLess(max(x['amplitude'] for x in self.r['diffusion']['rows'])-min(x['amplitude'] for x in self.r['diffusion']['rows']),1e-12)
    def test_analytical(self): self.assertLess(abs(self.r['diffusion']['rows'][0]['amplitude']-self.r['diffusion']['exact_amplitude']),.001)
    def test_same_edges(self): self.assertEqual(self.r['topology'][0]['edges'],self.r['topology'][1]['edges'])
    def test_mass(self): self.assertTrue(all(abs(x['mass']-1)<1e-10 for x in self.r['topology']))
    def test_discriminate(self): self.assertGreater(self.r['topology'][1]['time_to_right_mass_045']/self.r['topology'][0]['time_to_right_mass_045'],25)
if __name__=='__main__': unittest.main()
