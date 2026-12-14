import math
import unittest

from bearing_rul import cdf, fit, predict, quantile
from bearing_rul.data import demo


class WienerTests(unittest.TestCase):
    def test_known_break(self):
        m = fit(demo())
        self.assertEqual(m.change_time, 60)
        self.assertAlmostEqual(m.drifts[1], 0.015374490025)
        self.assertGreater(m.bic_gain, 0)

    def test_one_stage(self):
        m = fit([(i, i*0.2 + (i%2)*0.01) for i in range(41)])
        self.assertIsNone(m.change_time)
        self.assertAlmostEqual(m.sigma, 0.01)

    def test_nonuniform_likelihood_against_brute_force(self):
        pts = demo(7)
        steps = [(b-a, y-x) for (a,x), (b,y) in zip(pts, pts[1:])]
        def cost(subset):
            mu = sum(dx for dt, dx in subset)/sum(dt for dt, dx in subset)
            return sum((dx-mu*dt)**2/dt for dt, dx in subset)
        sse, k = min((cost(steps[:j])+cost(steps[j:]), j)
                     for j in range(8, len(steps)-7))
        m = fit(pts)
        self.assertEqual(m.change_time, pts[k][0])
        self.assertAlmostEqual(m.sigma**2, sse/len(steps), 12)

    def test_time_scaling(self):
        a = predict(demo(), 1.2)
        b = predict([(60*t, x) for t, x in demo()], 1.2)
        for key in ["rul_mean", "rul_p05", "rul_p50", "rul_p95", "change_time"]:
            self.assertAlmostEqual(a[key]*60, b[key], 7)

    def test_reference_cdf(self):
        self.assertAlmostEqual(cdf(1, 1, 1, 1), 0.6681020012231706, 12)
        self.assertEqual(cdf(0, 1, 1, 1), 0)

    def test_roundtrip_tails(self):
        for sigma in [0.005, 0.1, 1, 5]:
            for p in [0.05, 0.5, 0.95]:
                q = quantile(p, 1, 1, sigma)
                self.assertAlmostEqual(cdf(q, 1, 1, sigma), p, 8)

    def test_summary(self):
        a = predict(demo(), 1.2)
        self.assertAlmostEqual(a["rul_mean"], 23.5800292179)
        self.assertLess(a["rul_p05"], a["rul_p50"])
        self.assertLess(a["rul_p50"], a["rul_p95"])

    def test_crossing_then_recovery(self):
        with self.assertRaisesRegex(ValueError, "already"):
            predict([(0, 2.0), (1, 0.7)], 1.2)

    def test_bad_inputs(self):
        for pts in (demo()[:5], demo()[::-1], demo()+[(100, 1)],
                    demo()+[(101, math.nan)], [(n, 1) for n in range(30)]):
            with self.assertRaises(ValueError):
                fit(pts)

    def test_negative_trend(self):
        with self.assertRaisesRegex(ValueError, "nonpositive"):
            predict([(t, -v) for t, v in demo()], 1.2)
