import unittest, json
from train import *


class Science(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load()
        cls.splits = [windows(cls.d, m) for m in (range(1, 9), [9], [10], [11, 12])]

    def test_counts_and_gaps(self):
        self.assertEqual(len(self.d.dropna()), 8592)
        self.assertEqual([len(t) for x, y, t in self.splits], [5688, 708, 732, 1392])
        for _, _, t in self.splits:
            for dt in range(-6, 7):
                self.assertFalse(
                    self.d.loc[t + pd.Timedelta(hours=dt)].isna().any().any()
                )

    def test_disjoint(self):
        for a, b in zip(self.splits, self.splits[1:]):
            self.assertGreater(b[2][0] - a[2][-1], pd.Timedelta(hours=12))

    def test_no_future(self):
        x, y, t = self.splits[-1]
        alt = self.d.copy()
        alt.loc[alt.index > t[0]] += 5
        z, new, u = windows(alt, [11, 12])
        self.assertEqual(round(new[0] - y[0]), 5)
        np.testing.assert_allclose(features(x, t)[0], features(z, u)[0])

    def test_calibration_and_selection(self):
        pack = fit(*self.splits[0])
        model = json.loads((OUT / "model.json").read_text())
        x, y, t = self.splits[1]
        p = predict(pack, x, t)
        self.assertEqual(
            min(pack[0], key=lambda n: np.mean(abs(p[n] - y))), model["selected"]
        )
        x, y, t = self.splits[2]
        p = predict(pack, x, t)
        for name, m in model["models"].items():
            self.assertAlmostEqual(m["radius"], np.sort(abs(p[name] - y))[659])

    def test_forest_export(self):
        trees = json.loads(Path("docs/forest.json").read_text())
        x, y, t = self.splits[-1]

        def walk(tree, v):
            l, r, f, s, leaf = tree
            i = 0
            while l[i] != -1:
                i = l[i] if float(v[f[i]]) <= s[i] else r[i]
            return leaf[i]

        pred = [
            a[-1, 0] + sum(walk(b, v) for b in trees) / len(trees)
            for a, v in zip(x, features(x, t).astype("float32"))
        ]
        np.testing.assert_allclose(
            pred, pd.read_csv("docs/forecasts.csv")["Random forest"], atol=1e-10
        )
