import unittest
from algorithms import METHODS,search,valid
from generate_maps import cases


class Tests(unittest.TestCase):
    def check_map(self,grid,expected):
        for m in METHODS:
            result=search(grid,m)
            self.assertEqual(result[0],expected)
            self.assertTrue(valid(grid,result))
        self.assertEqual(search(grid,'A*',zero_h=True),search(grid,'Dijkstra'))

    def test_single(self):
        self.check_map(['0'],0)

    def test_open(self):
        self.check_map(['000']*3,4)

    def test_blocked(self):
        self.check_map(['01','10'],-1)

    def test_passage(self):
        self.check_map(['000','110','110'],4)

    def test_structures(self):
        for kind,_,_,grid in cases(True):
            if kind!='random':
                self.check_map(grid,dict(corridor=508,blocked=-1,detour=1524)[kind])
