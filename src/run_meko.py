"""Run the 48 failures through live Meko shared memory.

Needs MEKO_API_KEY in the environment (owner's own key, never committed).
Without it this refuses plainly and prints no counts. With an accepted
key: Agent A solves and writes sealed records to Meko, Agents B and C
repeat searching Meko first, and the no-memory baseline is measured on
the same diagnose road with the same whitespace-token proxy.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from bigger_job import ALL_FAILURES
from meko_adapter import MekoMemory, MekoNotConnected
from never_twice import Agent


def main():
    mem = MekoMemory()
    a, b, c = Agent("Agent A", mem), Agent("Agent B", mem), Agent("Agent C", mem)
    try:
        first = [a.solve_first(f) for f in ALL_FAILURES]
        repeat = [b.solve_repeat(f, True) for f in ALL_FAILURES]
        third = [c.solve_repeat(f, True) for f in ALL_FAILURES]
        baseline = [b.solve_repeat(f, False) for f in ALL_FAILURES]
    except MekoNotConnected as e:
        print(f"MEKO NOT PROVED: {e}")
        return 1
    tot = lambda rs, k: sum(r[k] for r in rs)
    n = len(ALL_FAILURES)
    print(f"MEKO first solved {tot(first, 'solved')} of {n} wrong {tot(first, 'wrong')}")
    print(f"MEKO repeat solved {tot(repeat, 'solved')} of {n} reused {tot(repeat, 'reused')} "
          f"steps {tot(repeat, 'steps')} token proxy {tot(repeat, 'tokens')} wrong {tot(repeat, 'wrong')}")
    print(f"MEKO third agent reused {tot(third, 'reused')} of {n} wrong {tot(third, 'wrong')}")
    print(f"NO-MEMORY baseline steps {tot(baseline, 'steps')} token proxy {tot(baseline, 'tokens')} "
          f"wrong {tot(baseline, 'wrong')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
