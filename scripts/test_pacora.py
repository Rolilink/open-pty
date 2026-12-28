"""E4 clearance against all source tiles including cross-border ways."""
import unittest
import test_north
from pacora import CACHE, FRAME


class PacoraChecks(test_north.NorthernChecks):
    region='pacora'
    cache=CACHE
    frame=FRAME
    count=20901


if __name__=='__main__':
    unittest.main()
