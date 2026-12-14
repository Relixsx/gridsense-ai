import unittest
from robustness import rolling
import numpy as np
import pandas as pd
class Delay(unittest.TestCase):
    def test_delayed_scores(self):
        t=pd.date_range('2024-01-01',periods=10,freq='h')
        a=rolling(t,np.ones(10)*1000,np.arange(1,169))
        self.assertTrue(np.all(a[:6]==153))
        self.assertEqual(a[6],154)
