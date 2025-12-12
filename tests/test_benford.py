import unittest
from src.main import benford_analysis

class TestBenford(unittest.TestCase):
    def test_benford(self):
        numbers = [1,2,3,4,5,6,7,8,9,10,11,12]
        result = benford_analysis(numbers)
        self.assertIsNotNone(result)

if __name__ == '__main__':
    unittest.main()