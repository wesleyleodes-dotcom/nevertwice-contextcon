"""Bigger NeverTwice job: 48 real failures, one honest measured road.

12 standard + 12 harder + 24 more. Every broken version really fails its
tests first. Agent A diagnoses and seals cause + fix + evidence + rollback
into shared memory; Agents B and C search shared memory before acting and
reuse only a seal-verified fix on related inputs. The no-memory baseline
uses the same diagnose road and the same whitespace-token proxy, counted
the same way on both roads. The proxy is not a model bill and not live
LLM token usage. Separate contest build: no private code, lessons, or
secrets.
"""
import json, os, time
from never_twice import FAILURES, SharedMemory, Agent, audit_measure, refusals
from harder_job import HARD

MORE=[{'sig': 'cube_squares',
  'cause': 'cube squared instead of cubing',
  'broken': 'def f(x):\n return x * x',
  'candidates': ['def f(x):\n return x*3', 'def f(x):\n return x * x * x'],
  'tests': [((2,), 8), ((3,), 27), ((-2,), -8)],
  'related': [((4,), 64), ((0,), 0)]},
 {'sig': 'half_doubles',
  'cause': 'half doubled instead of dividing by two',
  'broken': 'def f(x):\n return x * 2',
  'candidates': ['def f(x):\n return x-2', 'def f(x):\n return x / 2'],
  'tests': [((10,), 5), ((7,), 3.5)],
  'related': [((100,), 50), ((0,), 0)]},
 {'sig': 'percent_fraction',
  'cause': 'percent returned fraction not percent',
  'broken': 'def f(a,b):\n return a/b',
  'candidates': ['def f(a,b):\n return b/a*100', 'def f(a,b):\n return a / b * 100'],
  'tests': [((1, 4), 25), ((3, 4), 75)],
  'related': [((1, 2), 50), ((0, 5), 0)]},
 {'sig': 'last_returns_first',
  'cause': 'last item read first index',
  'broken': 'def f(xs):\n return xs[0]',
  'candidates': ['def f(xs):\n return xs[1]', 'def f(xs):\n return xs[-1]'],
  'tests': [(([7, 8, 9],), 9), (('abc',), 'c')],
  'related': [(([42, 1],), 1), ((['z', 'y'],), 'y')]},
 {'sig': 'min_returns_max',
  'cause': 'smallest returned larger number',
  'broken': 'def f(a,b):\n return max(a,b)',
  'candidates': ['def f(a,b):\n return a+b', 'def f(a,b):\n return min(a, b)'],
  'tests': [((3, 9), 3), ((12, 4), 4)],
  'related': [((40, 41), 40), ((0, -2), -2)]},
 {'sig': 'count_positive_counts_all',
  'cause': 'positive count counted every number',
  'broken': 'def f(xs):\n return len(xs)',
  'candidates': ['def f(xs):\n return sum(1 for x in xs if x<0)', 'def f(xs):\n return sum(1 for x in xs if x>0)'],
  'tests': [(([1, -2, 3],), 2), (([-1, 0],), 0)],
  'related': [(([5, 5, -5],), 2), (([],), 0)]},
 {'sig': 'strip_keeps_spaces',
  'cause': 'trim returned text unchanged',
  'broken': 'def f(s):\n return s',
  'candidates': ["def f(s):\n return s.replace(' ','')", 'def f(s):\n return s.strip()'],
  'tests': [(('  audit view  ',), 'audit view'), ((' prove',), 'prove')],
  'related': [(('why  ',), 'why'), ((' x y ',), 'x y')]},
 {'sig': 'title_lowercases',
  'cause': 'title case lowered every word',
  'broken': 'def f(s):\n return s.lower()',
  'candidates': ['def f(s):\n return s.upper()', 'def f(s):\n return s.title()'],
  'tests': [(('never twice',), 'Never Twice'), (('audit view',), 'Audit View')],
  'related': [(('prove why',), 'Prove Why'), (('shared',), 'Shared')]},
 {'sig': 'starts_with_ends',
  'cause': 'prefix check tested suffix',
  'broken': 'def f(s,p):\n return s.endswith(p)',
  'candidates': ['def f(s,p):\n return p in s', 'def f(s,p):\n return s.startswith(p)'],
  'tests': [(('audit', 'aud'), True), (('audit', 'dit'), False)],
  'related': [(('memory', 'mem'), True), (('memory', 'ory'), False)]},
 {'sig': 'average_returns_sum',
  'cause': 'average returned total not mean',
  'broken': 'def f(xs):\n return sum(xs)',
  'candidates': ['def f(xs):\n return sum(xs) / len(xs) if xs else 0'],
  'tests': [(([2, 4],), 3), (([10],), 10)],
  'related': [(([1, 2, 3],), 2), (([],), 0)]},
 {'sig': 'unique_sorted',
  'cause': 'unique sorted instead of preserving order',
  'broken': 'def f(xs):\n return sorted(set(xs))',
  'candidates': ['def f(xs):\n return list(set(xs))', 'def f(xs):\n return list(dict.fromkeys(xs))'],
  'tests': [(([3, 1, 3],), [3, 1]), ((['b', 'a', 'b'],), ['b', 'a'])],
  'related': [(([9, 9, 8],), [9, 8]), (([],), [])]},
 {'sig': 'flatten_one_level',
  'cause': 'flatten returned nested lists unchanged',
  'broken': 'def f(xs):\n return xs',
  'candidates': ['def f(xs):\n return [x[0] for x in xs]', 'def f(xs):\n return [y for x in xs for y in x]'],
  'tests': [(([[1, 2], [3]],), [1, 2, 3]), (([[], [4]],), [4])],
  'related': [(([[5]],), [5]), (([],), [])]},
 {'sig': 'dict_get_default',
  'cause': 'lookup raised instead of default',
  'broken': 'def f(d,k):\n return d[k]',
  'candidates': ['def f(d,k):\n return d.get(k)', 'def f(d,k):\n return d.get(k, 0)'],
  'tests': [(({'a': 1}, 'b'), 0), (({'a': 1}, 'a'), 1)],
  'related': [(({}, 'x'), 0), (({'x': 9}, 'x'), 9)]},
 {'sig': 'clamp_percent',
  'cause': 'percent clamp only checked high bound',
  'broken': 'def f(x):\n return min(100,x)',
  'candidates': ['def f(x):\n return max(0,x)', 'def f(x):\n return max(0, min(100, x))'],
  'tests': [((150,), 100), ((-5,), 0), ((40,), 40)],
  'related': [((101,), 100), ((-1,), 0)]},
 {'sig': 'is_odd_inverted',
  'cause': 'odd check tested remainder zero',
  'broken': 'def f(x):\n return x%2==0',
  'candidates': ['def f(x):\n return x%2==0', 'def f(x):\n return x%2==1'],
  'tests': [((3,), True), ((4,), False)],
  'related': [((99,), True), ((100,), False)]},
 {'sig': 'repeat_once',
  'cause': 'repeat returned text once',
  'broken': 'def f(s,n):\n return s',
  'candidates': ['def f(s,n):\n return s+n', 'def f(s,n):\n return s * n'],
  'tests': [(('ab', 3), 'ababab'), (('x', 0), '')],
  'related': [(('why', 2), 'whywhy'), (('a', 1), 'a')]},
 {'sig': 'word_count_chars',
  'cause': 'word count counted characters',
  'broken': 'def f(s):\n return len(s)',
  'candidates': ['def f(s):\n return len(s)-1', 'def f(s):\n return len(s.split())'],
  'tests': [(('never twice',), 2), (('audit',), 1)],
  'related': [(('prove why now',), 3), (('',), 0)]},
 {'sig': 'initials_full_words',
  'cause': 'initials returned full words',
  'broken': 'def f(s):\n return s',
  'candidates': ['def f(s):\n return s[0]', "def f(s):\n return ''.join(w[0] for w in s.split())"],
  'tests': [(('never twice',), 'nt'), (('audit view now',), 'avn')],
  'related': [(('prove why',), 'pw'), (('shared',), 's')]},
 {'sig': 'range_sum_exclusive',
  'cause': 'range sum stopped before end',
  'broken': 'def f(n):\n return sum(range(n))',
  'candidates': ['def f(n):\n return n*n', 'def f(n):\n return sum(range(n + 1))'],
  'tests': [((3,), 6), ((5,), 15), ((0,), 0)],
  'related': [((10,), 55), ((1,), 1)]},
 {'sig': 'factorial_adds',
  'cause': 'factorial added numbers instead of multiplying',
  'broken': 'def f(n):\n return sum(range(1,n+1))',
  'candidates': ['def f(n):\n return n*n', 'def f(n):\n import math\n return math.factorial(n)'],
  'tests': [((3,), 6), ((5,), 120), ((0,), 1)],
  'related': [((4,), 24), ((1,), 1)]},
 {'sig': 'gcd_returns_product',
  'cause': 'greatest divisor returned product',
  'broken': 'def f(a,b):\n return a*b',
  'candidates': ['def f(a,b):\n return a+b', 'def f(a,b):\n import math\n return math.gcd(a,b)'],
  'tests': [((12, 18), 6), ((7, 5), 1)],
  'related': [((100, 10), 10), ((9, 6), 3)]},
 {'sig': 'leap_year_simple',
  'cause': 'leap year ignored century rule',
  'broken': 'def f(y):\n return y%4==0',
  'candidates': ['def f(y):\n return y%100==0', 'def f(y):\n return y%4==0 and (y%100!=0 or y%400==0)'],
  'tests': [((2024,), True), ((1900,), False), ((2000,), True)],
  'related': [((2023,), False), ((2400,), True)]},
 {'sig': 'temp_c_to_f',
  'cause': 'celsius conversion omitted offset',
  'broken': 'def f(c):\n return c*9/5',
  'candidates': ['def f(c):\n return c+32', 'def f(c):\n return c*9/5 + 32'],
  'tests': [((0,), 32), ((100,), 212)],
  'related': [((10,), 50), ((-40,), -40)]},
 {'sig': 'discount_adds',
  'cause': 'discount added percent instead of subtracting',
  'broken': 'def f(p,pct):\n return p*(1+pct/100)',
  'candidates': ['def f(p,pct):\n return p-pct', 'def f(p,pct):\n return p*(1-pct/100)'],
  'tests': [((100, 10), 90), ((50, 20), 40)],
  'related': [((200, 25), 150), ((80, 0), 80)]}]

ALL_FAILURES=FAILURES+HARD+MORE

def measure_bigger(repeats=20):
    mem=SharedMemory()
    a,b,c=Agent("Agent A",mem),Agent("Agent B",mem),Agent("Agent C",mem)
    first=[a.solve_first(f) for f in ALL_FAILURES]
    t0=time.perf_counter()
    for _ in range(repeats): before=[b.solve_repeat(f,False) for f in ALL_FAILURES]
    baseline_ms=(time.perf_counter()-t0)*1000/repeats
    t0=time.perf_counter()
    for _ in range(repeats): after=[b.solve_repeat(f,True) for f in ALL_FAILURES]
    shared_ms=(time.perf_counter()-t0)*1000/repeats
    third=[c.solve_repeat(f,True) for f in ALL_FAILURES]
    tot=lambda rs,k: sum(r[k] for r in rs)
    return {"memory":mem,"agents":3,"failures":len(ALL_FAILURES),
     "first_solved":tot(first,"solved"),"first_wrong":tot(first,"wrong"),
     "records":len(mem.records),
     "unique_seals":len({r["seal"] for r in mem.records.values()}),
     "baseline_solved":tot(before,"solved"),"baseline_steps":tot(before,"steps"),
     "baseline_tokens":tot(before,"tokens"),"baseline_wrong":tot(before,"wrong"),
     "baseline_ms":round(baseline_ms,3),
     "shared_solved":tot(after,"solved"),"shared_reused":tot(after,"reused"),
     "shared_steps":tot(after,"steps"),"shared_tokens":tot(after,"tokens"),
     "shared_wrong":tot(after,"wrong"),"shared_ms":round(shared_ms,3),
     "third_solved":tot(third,"solved"),"third_reused":tot(third,"reused"),
     "third_wrong":tot(third,"wrong")}

def telemetry(job, ref):
    """Append-only style event list a judge can recount."""
    events=[{"event":"record_sealed","sig":sig} for sig in sorted(job["memory"].records)]
    events.append({"event":"baseline_no_memory","solved":job["baseline_solved"],
      "steps":job["baseline_steps"],"token_proxy":job["baseline_tokens"],
      "wrong":job["baseline_wrong"]})
    events.append({"event":"shared_memory_repeat","solved":job["shared_solved"],
      "reused":job["shared_reused"],"steps":job["shared_steps"],
      "token_proxy":job["shared_tokens"],"wrong":job["shared_wrong"]})
    events.append({"event":"third_agent","solved":job["third_solved"],
      "reused":job["third_reused"],"wrong":job["third_wrong"]})
    for road in ref["roads"]:
        events.append({"event":"refused","road":road})
    return events

def summary(job, ref, aud, verdicts):
    return {"failures":job["failures"],"first_solved":job["first_solved"],
     "first_wrong":job["first_wrong"],"records_sealed":job["records"],
     "unique_seals":job["unique_seals"],
     "baseline":{"solved":job["baseline_solved"],"steps":job["baseline_steps"],
       "token_proxy":job["baseline_tokens"],"wrong":job["baseline_wrong"]},
     "shared":{"solved":job["shared_solved"],"reused":job["shared_reused"],
       "steps":job["shared_steps"],"token_proxy":job["shared_tokens"],
       "wrong":job["shared_wrong"]},
     "third_agent":{"solved":job["third_solved"],"reused":job["third_reused"],
       "wrong":job["third_wrong"]},
     "saved_token_proxy":job["baseline_tokens"]-job["shared_tokens"],
     "saved_steps":job["baseline_steps"]-job["shared_steps"],
     "refusals":{"refused":ref["refused"],"of":ref["of"],"roads":ref["roads"],
       "records_kept":ref["records_kept"]},
     "audit":{"correct":aud["correct"],"questions":aud["questions"],
       "under_2_min":aud["under_2_min"]},
     "reality_verifier":verdicts,
     "token_proxy_note":"whitespace-token proxy, same both roads, not a model bill"}

if __name__=="__main__":
    from reality_verifier import verify_records
    job=measure_bigger(); ref=refusals(job); aud=audit_measure(job)
    verdicts=verify_records(job["memory"].records.values(), ALL_FAILURES)
    print("NeverTwice BIGGER job - 48 real failures, prove why")
    print(f"agents {job['agents']} failures {job['failures']} first solved {job['first_solved']} of {job['failures']} wrong tried {job['first_wrong']} records sealed {job['records']} unique seals {job['unique_seals']}")
    print(f"NO-MEMORY baseline: solved {job['baseline_solved']} of {job['failures']} steps {job['baseline_steps']} token proxy {job['baseline_tokens']} wrong {job['baseline_wrong']}")
    print(f"SHARED memory: solved {job['shared_solved']} of {job['failures']} reused {job['shared_reused']} of {job['failures']} steps {job['shared_steps']} token proxy {job['shared_tokens']} wrong {job['shared_wrong']}")
    print(f"saved token proxy {job['baseline_tokens']-job['shared_tokens']} steps {job['baseline_steps']-job['shared_steps']} third agent reused {job['third_reused']} of {job['failures']}")
    print(f"refused {ref['refused']} of {ref['of']} roads {ref['roads']} records kept {ref['records_kept']}")
    print(f"audit questions {aud['correct']} of {aud['questions']} under_2_min {aud['under_2_min']}")
    print(f"reality verifier {verdicts}")
    print(json.dumps(summary(job,ref,aud,verdicts),indent=2,sort_keys=True))
