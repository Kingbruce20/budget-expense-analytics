import unittest
from pathlib import Path
import tempfile
from dashboard import load_transactions, summaries, build
class AnalyticsTests(unittest.TestCase):
    def test_sample(self):
        d=load_transactions(Path('data/sample.csv'))
        monthly, cats=summaries(d)
        self.assertEqual(len(monthly),6)
        self.assertAlmostEqual(monthly.income.sum(),27600)
        self.assertAlmostEqual(cats.sum(),monthly.expense.sum())
        self.assertAlmostEqual(monthly.net.sum(),monthly.income.sum()-monthly.expense.sum())
    def test_missing_type(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'test.csv';p.write_text('date,type,category,amount\n2026-01-01,income,Salary,100\n')
            m,_=summaries(load_transactions(p))
            self.assertEqual(m.expense.iloc[0],0)
    def test_export(self):
        with tempfile.TemporaryDirectory() as t:
            build(Path('data/sample.csv'),Path(t))
            self.assertTrue((Path(t)/'index.html').exists())
            self.assertTrue((Path(t)/'budget-analysis.xlsx').exists())
if __name__=='__main__':unittest.main()
