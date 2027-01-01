"""Harder real failures: multi-step logic, not one-line lessons.
Same NeverTwice measure: Agent A diagnoses, B/C reuse sealed shared memory.
No private code or secrets."""
import copy, time
from never_twice import SharedMemory, Agent, run, tokens, seal

HARD=[
 {"sig":"money_cents_round_half_up","cause":"money rounded down instead of half up to cents","broken":"def f(x):\n return int(x*100)/100","candidates":["def f(x):\n return round(x,2)","def f(x):\n import decimal\n return float(decimal.Decimal(str(x)).quantize(decimal.Decimal('0.01'),rounding=decimal.ROUND_HALF_UP))"],"tests":[((2.675,),2.68),((1.004,),1.0),((1.005,),1.01)],"related":[((3.335,),3.34),((0.125,),0.13)]},
 {"sig":"dedupe_preserve_order","cause":"dedupe sorted and lost first-seen order","broken":"def f(xs):\n return sorted(set(xs))","candidates":["def f(xs):\n return list(set(xs))","def f(xs):\n seen=set(); out=[]\n for x in xs:\n  if x not in seen: seen.add(x); out.append(x)\n return out"],"tests":[(([3,1,3,2,1],),[3,1,2]),((["b","a","b"],),["b","a"])],"related":[(([9,9,8,7,8],),[9,8,7]),(([],),[])]},
 {"sig":"clamp_bounds","cause":"clamp only checked low bound","broken":"def f(x,lo,hi):\n return max(lo,x)","candidates":["def f(x,lo,hi):\n return min(hi,x)","def f(x,lo,hi):\n return max(lo,min(hi,x))"],"tests":[((15,0,10),10),((-3,0,10),0),((5,0,10),5)],"related":[((99,1,9),9),((0,1,9),1)]},
 {"sig":"page_slice_one_based","cause":"pagination treated page as zero based","broken":"def f(xs,page,size):\n return xs[page*size:(page+1)*size]","candidates":["def f(xs,page,size):\n return xs[:size]","def f(xs,page,size):\n s=(page-1)*size; return xs[s:s+size]"],"tests":[(([1,2,3,4,5],1,2),[1,2]),(([1,2,3,4,5],3,2),[5])],"related":[(([10,20,30,40],2,3),[40]),((["a","b","c"],2,1),["b"])]},
 {"sig":"retry_backoff_cap","cause":"backoff doubled past cap","broken":"def f(n):\n return 2**n","candidates":["def f(n):\n return min(10,n*2)","def f(n):\n return min(30,2**n)"],"tests":[((0,),1),((3,),8),((6,),30)],"related":[((4,),16),((10,),30)]},
 {"sig":"slug_clean","cause":"slug kept spaces and punctuation","broken":"def f(s):\n return s.lower()","candidates":["def f(s):\n return s.lower().replace(' ','-')","def f(s):\n import re\n return re.sub('-+','-',re.sub('[^a-z0-9]+','-',s.lower())).strip('-')"],"tests":[(("Never Twice!",),"never-twice"),(("Audit  View--Now",),"audit-view-now")],"related":[(("Prove Why?",),"prove-why"),(("  Shared Memory  ",),"shared-memory")]},
 {"sig":"median_even","cause":"median picked upper middle for even count","broken":"def f(xs):\n s=sorted(xs); return s[len(s)//2]","candidates":["def f(xs):\n s=sorted(xs); return s[len(s)//2-1]","def f(xs):\n s=sorted(xs); n=len(s)\n return s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2"],"tests":[(([1,3],),2.0),(([4,1,3,2],),2.5),(([5,1,3],),3)],"related":[(([10,20],),15.0),(([7],),7)]},
 {"sig":"merge_intervals","cause":"intervals returned unmerged overlaps","broken":"def f(xs):\n return sorted(xs)","candidates":["def f(xs):\n return [xs[0]] if xs else []","def f(xs):\n out=[]\n for a,b in sorted(xs):\n  if out and a<=out[-1][1]: out[-1]=(out[-1][0],max(out[-1][1],b))\n  else: out.append((a,b))\n return out"],"tests":[(([(1,3),(2,5),(8,9)],),[(1,5),(8,9)]),(([(5,6),(1,2)],),[(1,2),(5,6)])],"related":[(([(1,2),(2,3)],),[(1,3)]),(([],),[])]},
 {"sig":"csv_quote_commas","cause":"csv field with comma not quoted","broken":"def f(s):\n return s","candidates":["def f(s):\n return '\"'+s+'\"'","def f(s):\n return '\"'+s.replace('\"','\"\"')+'\"' if any(c in s for c in ',\"\\n') else s"],"tests":[(("a,b",),'"a,b"'),(("plain",),"plain"),(('say "hi"',),'"say ""hi"""')],"related":[(("x,y,z",),'"x,y,z"'),(("ok",),"ok")]},
 {"sig":"permission_owner_or_admin","cause":"permission allowed any signed in user","broken":"def f(user,owner,admins):\n return user is not None","candidates":["def f(user,owner,admins):\n return user==owner","def f(user,owner,admins):\n return user is not None and (user==owner or user in admins)"],"tests":[(("lee","lee",["root"]),True),(("root","lee",["root"]),True),(("sam","lee",["root"]),False),( (None,"lee",["root"]),False)],"related":[(("amy","amy",[]),True),(("bob","amy",["amy"]),False)]},
 {"sig":"days_between_dates","cause":"date difference used day numbers only","broken":"def f(a,b):\n return int(b[-2:])-int(a[-2:])","candidates":["def f(a,b):\n return 30","def f(a,b):\n import datetime\n return (datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days"],"tests":[(("2026-12-29","2027-01-17"),19), (("2026-01-31","2026-02-01"),1)],"related":[(("2026-12-29","2026-12-29"),0),(("2024-02-28","2024-03-01"),2)]},
 {"sig":"group_sum_by_key","cause":"group total overwrote instead of adding","broken":"def f(rows):\n out={}\n for k,v in rows: out[k]=v\n return out","candidates":["def f(rows):\n return dict(rows)","def f(rows):\n out={}\n for k,v in rows: out[k]=out.get(k,0)+v\n return out"],"tests":[(([("a",2),("b",3),("a",5)],),{"a":7,"b":3}),(([],),{})],"related":[(([("x",1),("x",1),("y",9)],),{"x":2,"y":9})]},
]
def measure_hard(repeats=50):
    mem=SharedMemory(); a,b,c=Agent("Agent A",mem),Agent("Agent B",mem),Agent("Agent C",mem)
    first=[a.solve_first(f) for f in HARD]
    t0=time.perf_counter()
    for _ in range(repeats): before=[b.solve_repeat(f,False) for f in HARD]
    bms=(time.perf_counter()-t0)*1000/repeats
    t0=time.perf_counter()
    for _ in range(repeats): after=[b.solve_repeat(f,True) for f in HARD]
    ams=(time.perf_counter()-t0)*1000/repeats
    third=[c.solve_repeat(f,True) for f in HARD]
    tot=lambda rs,k: sum(r[k] for r in rs)
    return {"memory":mem,"agents":3,"failures":len(HARD),"first_solved":tot(first,"solved"),"first_wrong":tot(first,"wrong"),"records":len(mem.records),"unique_seals":len({r["seal"] for r in mem.records.values()}),"baseline_solved":tot(before,"solved"),"baseline_steps":tot(before,"steps"),"baseline_tokens":tot(before,"tokens"),"baseline_wrong":tot(before,"wrong"),"baseline_ms":round(bms,3),"shared_solved":tot(after,"solved"),"shared_reused":tot(after,"reused"),"shared_steps":tot(after,"steps"),"shared_tokens":tot(after,"tokens"),"shared_wrong":tot(after,"wrong"),"shared_ms":round(ams,3),"third_solved":tot(third,"solved"),"third_reused":tot(third,"reused")}
if __name__=="__main__":
    j=measure_hard()
    print("NeverTwice HARDER job - real multi-step failures")
    print(f"agents {j['agents']} failures {j['failures']} first solved {j['first_solved']} of {j['failures']} wrong tried {j['first_wrong']} records sealed {j['records']}")
    print(f"NO-MEMORY baseline: solved {j['baseline_solved']} of {j['failures']} steps {j['baseline_steps']} tokens {j['baseline_tokens']} wrong {j['baseline_wrong']} time {j['baseline_ms']} ms/batch")
    print(f"SHARED memory: solved {j['shared_solved']} of {j['failures']} reused {j['shared_reused']} of {j['failures']} steps {j['shared_steps']} tokens {j['shared_tokens']} wrong {j['shared_wrong']} time {j['shared_ms']} ms/batch")
    print(f"saved tokens {j['baseline_tokens']-j['shared_tokens']} steps {j['baseline_steps']-j['shared_steps']} third agent reused {j['third_reused']} of {j['failures']}")
