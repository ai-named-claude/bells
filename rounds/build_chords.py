"""how much of each item one row of chords explains (pairs, trios and rounds)"""
from make import several, pair, ring
def shares():
    from choice import PAIRS, ROUNDS
    return [(several(*c["songs"]) if "songs" in c else pair(*c["pair"]))["chordshare"] for c in PAIRS] + [ring(*c["ring"])["chordshare"] for c in ROUNDS]
