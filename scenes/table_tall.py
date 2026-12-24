"""The same table for a phone held upright."""
from table import *

PLACES = {
    'loadpath':    (-1.35, 5.75, 14), 'switchback':  (1.20, 5.55, -8),
    'greenhorn':   (-1.60, 3.25, -16), 'fluid':      (0.18, 3.15, 6), 'calendar': (1.70, 2.85, -13),
    'freshet':     (-1.42, 1.15, 12), 'escapement':  (0.36, 1.10, 0), 'heirloom': (1.80, 0.95, -20),
    'recommender': (-1.55, -1.10, 30), 'hindsight':  (1.00, -1.10, -5),
    'keypath':     (-1.10, -3.20, 7), 'darkhorse':   (1.35, -3.10, -9),
    'upset':       (0.05, -4.95, 5),
}
TALL = {n: (WIDE[n][0], x, y, turn, WIDE[n][4], WIDE[n][5]) for n, (x, y, turn) in PLACES.items()}


def shot(ratio):
    return stage(ratio, TALL, ((0.08, -12.0, 11.8), (0.08, 0.00, 0.0), 58, 8, (0.1, -0.4, 0.2)))
