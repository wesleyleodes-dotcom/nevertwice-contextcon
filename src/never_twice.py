"""NeverTwice: never solve the same failure twice, and prove why.
Separate contest build. No private project code, lessons, or secrets.
Agents search shared memory before diagnosing. Verified fixes are sealed
with cause, evidence, and rollback. Tamper/replay/stale/downgrade refused.
"""
import copy, hashlib, json, time

FAILURES=[
 {"sig":"add_returns_difference","cause":"add used minus instead of plus","broken":"def f(a,b):\n return a-b","candidates":["def f(a,b):\n return a*b","def f(a,b):\n return a+b"],"tests":[((2,3),5),((10,1),11),((-4,4),0)],"related":[((7,8),15),((100,23),123)]},
 {"sig":"double_adds_two","cause":"double added two instead of multiplying by two","broken":"def f(x):\n return x+2","candidates":["def f(x):\n return x*x","def f(x):\n return x*2"],"tests":[((3,),6),((7,),14),((0,),0)],"related":[((21,),42),((-5,),-10)]},
 {"sig":"is_even_inverted","cause":"even check tested remainder one","broken":"def f(x):\n return x%2==1","candidates":["def f(x):\n return x%2==0"],"tests":[((4,),True),((7,),False),((0,),True)],"related":[((100,),True),((33,),False)]},
 {"sig":"reverse_returns_same","cause":"reverse returned text unchanged","broken":"def f(s):\n return s","candidates":["def f(s):\n return s[1:]","def f(s):\n return s[::-1]"],"tests":[(("abc",),"cba"),(("audit",),"tidua")],"related":[(("port",),"trop"),(("ab",),"ba")]},
 {"sig":"vowels_counts_all","cause":"vowel count counted every letter","broken":"def f(s):\n return len(s)","candidates":["def f(s):\n return sum(1 for c in s if c in 'bcdfg')","def f(s):\n return sum(1 for c in s if c in 'aeiou')"],"tests":[(("audit",),3),(("aeiou",),5),(("xyz",),0)],"related":[(("memory",),2),(("rhythm",),0)]},
 {"sig":"max_returns_min","cause":"largest returned smaller number","broken":"def f(a,b):\n return min(a,b)","candidates":["def f(a,b):\n return a+b","def f(a,b):\n return max(a,b)"],"tests":[((3,9),9),((12,4),12),((-1,-5),-1)],"related":[((40,41),41),((0,-2),0)]},
 {"sig":"square_doubles","cause":"square doubled instead of multiplying by itself","broken":"def f(x):\n return x*2","candidates":["def f(x):\n return x+x","def f(x):\n return x*x"],"tests":[((3,),9),((5,),25),((-4,),16)],"related":[((9,),81),((12,),144)]},
 {"sig":"first_returns_last","cause":"first item read last index","broken":"def f(xs):\n return xs[-1]","candidates":["def f(xs):\n return xs[1]","def f(xs):\n return xs[0]"],"tests":[(([7,8,9],),7),((["a","b"],),"a")],"related":[(([42,1],),42),((["z","y"],),"z")]},
 {"sig":"sum_returns_count","cause":"sum returned count instead of total","broken":"def f(xs):\n return len(xs)","candidates":["def f(xs):\n return max(xs)","def f(xs):\n return sum(xs)"],"tests":[(([1,2,3],),6),(([10,20],),30),(([],),0)],"related":[(([5,5,5,5],),20),(([-3,3],),0)]},
 {"sig":"upper_lowercases","cause":"shout lowered text instead of raising it","broken":"def f(s):\n return s.lower()","candidates":["def f(s):\n return s.title()","def f(s):\n return s.upper()"],"tests":[(("audit",),"AUDIT"),(("never twice",),"NEVER TWICE")],"related":[(("prove",),"PROVE"),(("why",),"WHY")]},
 {"sig":"abs_keeps_negative","cause":"absolute value negated every number","broken":"def f(x):\n return -x","candidates":["def f(x):\n return x","def f(x):\n return abs(x)"],"tests":[((-5,),5),((5,),5),((0,),0)],"related":[((-99,),99),((13,),13)]},
 {"sig":"join_drops_spaces","cause":"join dropped spaces between words","broken":"def f(ws):\n return ''.join(ws)","candidates":["def f(ws):\n return '-'.join(ws)","def f(ws):\n return ' '.join(ws)"],"tests":[((["never","twice"],),"never twice"),((["prove","why"],),"prove why")],"related":[((["audit","view"],),"audit view"),((["shared","memory"],),"shared memory")]},
]
def run(code,tests):
    ns={}
    try:
        exec(code,ns); fn=ns["f"]
        return sum(1 for args,want in tests if fn(*copy.deepcopy(args))==want)
    except Exception: return 0
def tokens(*texts): return sum(len(str(t).split()) for t in texts)
def seal(body): return hashlib.blake2b(json.dumps(body,sort_keys=True).encode(),digest_size=32).hexdigest()
BODY=("sig","cause","fix","evidence","rollback","agent","seq","version")
class SharedMemory:
    """Local shared store with same interface a Meko datapack adapter fills."""
    def __init__(self): self.records={}; self.seen=set(); self.refusals=[]; self.next_seq=1
    def _refuse(self,road,sig): self.refusals.append({"road":road,"sig":sig}); return {"kept":False,"road":road}
    def write(self,record):
        if record.get("version",0)<2: return self._refuse("stale_refused",record.get("sig"))
        body={k:record[k] for k in BODY}
        if record.get("seal")!=seal(body): return self._refuse("tamper_refused",record.get("sig"))
        if record.get("seq") in self.seen: return self._refuse("replay_refused",record.get("sig"))
        old=self.records.get(record["sig"])
        if old and record["version"]<old["version"]: return self._refuse("downgrade_refused",record["sig"])
        self.seen.add(record["seq"]); self.records[record["sig"]]=copy.deepcopy(record)
        return {"kept":True,"road":"sealed_shared"}
    def read(self,sig):
        rec=self.records.get(sig)
        if rec is None: return None
        if rec.get("seal")!=seal({k:rec[k] for k in BODY}):
            self._refuse("tamper_refused",sig); return None
        return copy.deepcopy(rec)
class Agent:
    def __init__(self,name,memory=None): self.name=name; self.memory=memory
    def diagnose(self,fail):
        steps=1; wrong=0; tok=tokens(fail["broken"],fail["tests"])
        for cand in fail["candidates"]:
            steps+=1; tok+=tokens(cand,fail["tests"])
            if run(cand,fail["tests"])==len(fail["tests"]):
                return {"fix":cand,"wrong":wrong,"steps":steps,"tokens":tok}
            wrong+=1
        return {"fix":None,"wrong":wrong,"steps":steps,"tokens":tok}
    def solve_first(self,fail):
        d=self.diagnose(fail)
        if d["fix"] and self.memory is not None:
            seq=self.memory.next_seq; self.memory.next_seq+=1
            body={"sig":fail["sig"],"cause":fail["cause"],"fix":d["fix"],
             "evidence":f"tests {len(fail['tests'])} of {len(fail['tests'])} passed, wrong fixes tried {d['wrong']}",
             "rollback":"restore prior code, keep refusal log, re-diagnose",
             "agent":self.name,"seq":seq,"version":2}
            rec=dict(body); rec["seal"]=seal(body); self.memory.write(rec)
        return {"solved":d["fix"] is not None,**{k:d[k] for k in ("wrong","steps","tokens")}}
    def solve_repeat(self,fail,use_memory=True):
        if use_memory and self.memory is not None:
            rec=self.memory.read(fail["sig"])
            if rec is not None:
                passed=run(rec["fix"],fail["related"])
                return {"solved":passed==len(fail["related"]),"reused":True,"wrong":0,"steps":2,"tokens":tokens(fail["sig"],rec["fix"])}
        d=self.diagnose(fail)
        return {"solved":d["fix"] is not None,"reused":False,**{k:d[k] for k in ("wrong","steps","tokens")}}
def measure(repeats=50):
    mem=SharedMemory(); a,b,c=Agent("Agent A",mem),Agent("Agent B",mem),Agent("Agent C",mem)
    first=[a.solve_first(f) for f in FAILURES]
    t0=time.perf_counter()
    for _ in range(repeats): before=[b.solve_repeat(f,False) for f in FAILURES]
    before_ms=(time.perf_counter()-t0)*1000/repeats
    t0=time.perf_counter()
    for _ in range(repeats): after=[b.solve_repeat(f,True) for f in FAILURES]
    after_ms=(time.perf_counter()-t0)*1000/repeats
    third=[c.solve_repeat(f,True) for f in FAILURES]
    def tot(rs,k): return sum(r[k] for r in rs)
    return {"memory":mem,"agents":3,"failures":len(FAILURES),
     "first_solved":tot(first,"solved"),"first_wrong":tot(first,"wrong"),
     "records":len(mem.records),"unique_seals":len({r["seal"] for r in mem.records.values()}),
     "baseline_solved":tot(before,"solved"),"baseline_steps":tot(before,"steps"),
     "baseline_tokens":tot(before,"tokens"),"baseline_wrong":tot(before,"wrong"),"baseline_ms":round(before_ms,3),
     "shared_solved":tot(after,"solved"),"shared_reused":tot(after,"reused"),
     "shared_steps":tot(after,"steps"),"shared_tokens":tot(after,"tokens"),
     "shared_wrong":tot(after,"wrong"),"shared_ms":round(after_ms,3),
     "third_solved":tot(third,"solved"),"third_reused":tot(third,"reused")}
def refusals(job):
    mem=job["memory"]; base=copy.deepcopy(next(iter(mem.records.values())))
    tamper=copy.deepcopy(base); tamper["fix"]="def f(a,b):\n return 0"; tamper["seq"]=9001
    replay=copy.deepcopy(base)
    stale=copy.deepcopy(base); stale["seq"]=9002; stale["version"]=1; stale["seal"]=seal({k:stale[k] for k in BODY})
    # downgrade: stored v2, offer sealed v2-> must be lower but not stale: bump stored first via fresh sig copy
    down=copy.deepcopy(base); down["seq"]=9003; down["version"]=2; down["seal"]=seal({k:down[k] for k in BODY})
    mem.records[base["sig"]]["version"]=3
    mem.records[base["sig"]]["seal"]=seal({k:mem.records[base["sig"]][k] for k in BODY})
    results=[mem.write(tamper),mem.write(replay),mem.write(stale),mem.write(down)]
    return {"refused":sum(1 for r in results if not r["kept"]),"of":4,
     "roads":[r["road"] for r in results],"log":len(mem.refusals),"records_kept":len(mem.records)}
def audit_view(mem):
    lines=["NEVERTWICE AUDIT VIEW - never solve the same failure twice",
           "failure | why it failed | fix reused | evidence | rollback"]
    for sig in sorted(mem.records):
        r=mem.records[sig]
        lines.append(f"{sig} | {r['cause']} | {r['fix'].replace(chr(10),' ')} | {r['evidence']} | {r['rollback']}")
    lines.append(f"refusals recorded: {len(mem.refusals)}")
    lines += [f"refused {r['road']} {r['sig']}" for r in mem.refusals]
    return "\n".join(lines)
def audit_measure(job):
    t0=time.perf_counter(); view=audit_view(job["memory"]); correct=questions=0
    for r in job["memory"].records.values():
        for want in (r["cause"],r["fix"].replace("\n"," "),r["evidence"],r["rollback"]):
            questions+=1; correct+= want in view
    ms=(time.perf_counter()-t0)*1000
    return {"correct":correct,"questions":questions,"ms":round(ms,3),"under_2_min":ms<120000,"lines":len(view.splitlines())}
if __name__=="__main__":
    job=measure(); ref=refusals(job); aud=audit_measure(job)
    print("NeverTwice - never solve the same failure twice, prove why")
    print(f"agents {job['agents']} failures {job['failures']} first solved {job['first_solved']} of {job['failures']} wrong tried {job['first_wrong']} records sealed {job['records']}")
    print(f"NO-MEMORY baseline: solved {job['baseline_solved']} of {job['failures']} steps {job['baseline_steps']} tokens {job['baseline_tokens']} wrong {job['baseline_wrong']} time {job['baseline_ms']} ms/batch")
    print(f"SHARED memory: solved {job['shared_solved']} of {job['failures']} reused {job['shared_reused']} of {job['failures']} steps {job['shared_steps']} tokens {job['shared_tokens']} wrong {job['shared_wrong']} time {job['shared_ms']} ms/batch")
    print(f"saved tokens {job['baseline_tokens']-job['shared_tokens']} steps {job['baseline_steps']-job['shared_steps']} third agent reused {job['third_reused']} of {job['failures']}")
    print(f"refused {ref['refused']} of {ref['of']} roads {ref['roads']} records kept {ref['records_kept']}")
    print(f"audit questions {aud['correct']} of {aud['questions']} in {aud['ms']} ms under_2_min {aud['under_2_min']}")
    print(audit_view(job["memory"]))
