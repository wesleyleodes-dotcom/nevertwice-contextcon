import io,json,os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","src"))
from never_twice import measure,refusals,audit_measure,FAILURES,run
from meko_adapter import MekoMemory,MekoNotConnected
from harder_job import measure_hard,HARD
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.job=measure()
    def test_broken_really_fails(self):
        for f in FAILURES: self.assertLess(run(f["broken"],f["tests"]),len(f["tests"]))
    def test_first(self):
        j=self.job; self.assertEqual((j["first_solved"],j["records"],j["unique_seals"]),(12,12,12))
    def test_baseline_vs_shared(self):
        j=self.job
        self.assertEqual(j["baseline_solved"],12); self.assertGreaterEqual(j["baseline_wrong"],11)
        self.assertEqual((j["shared_solved"],j["shared_reused"],j["shared_wrong"]),(12,12,0))
        self.assertLess(j["shared_tokens"],j["baseline_tokens"])
        self.assertLess(j["shared_steps"],j["baseline_steps"])
    def test_third_agent_shared(self): self.assertEqual(self.job["third_reused"],12)
    def test_refusals(self):
        r=refusals(self.job); self.assertEqual(r["refused"],4); self.assertEqual(r["records_kept"],12)
        self.assertEqual(set(r["roads"]),{"tamper_refused","replay_refused","stale_refused","downgrade_refused"})
    def test_audit(self):
        a=audit_measure(self.job); self.assertEqual((a["correct"],a["questions"]),(48,48)); self.assertTrue(a["under_2_min"])
    def test_meko_plain_blocked(self):
        os.environ.pop("MEKO_API_KEY",None); os.environ.pop("MEKO_DATAPACK_ID",None)
        with self.assertRaises(MekoNotConnected): MekoMemory().read("x")
    def test_harder_job(self):
        j=measure_hard(); self.assertEqual((j["first_solved"],j["shared_reused"],j["third_reused"],j["shared_wrong"]),(12,12,12,0))
        self.assertLess(j["shared_tokens"],j["baseline_tokens"])

class _Resp:
    def __init__(self,payload,status=200):
        self._b=payload.encode(); self.status=status
        import email.message
        self.headers=email.message.Message(); self.headers["Content-Type"]="application/json"
    def __enter__(self): return self
    def __exit__(self,*a): return False
    def read(self): return self._b
    def readline(self): return b""
class TestMekoWiring(unittest.TestCase):
    """Local transport test of the wired client. Not live Meko proof."""
    def _memory(self):
        store={}
        def opener(req,timeout=None):
            body=json.loads(req.data)
            rid=body.get("id")
            if body["method"]=="initialize":
                return _Resp(json.dumps({"jsonrpc":"2.0","id":rid,"result":{"protocolVersion":"2025-06-18","capabilities":{"tools":{}}}}))
            if body["method"]=="notifications/initialized":
                return _Resp("",202)
            tool=body["params"]["name"]; args=body["params"]["arguments"]
            if tool=="memory_add":
                store[args["metadata"]["sig"]]=args["text"]
                result={"content":[{"type":"text","text":"stored"}]}
            elif tool=="memory_search":
                sig=args["query"].split()[-1]
                result={"content":[{"type":"text","text":store.get(sig,"")}]}
            else:
                raise AssertionError(tool)
            return _Resp(json.dumps({"jsonrpc":"2.0","id":rid,"result":result}))
        os.environ["MEKO_API_KEY"]="test-key-not-real"
        os.environ.pop("MEKO_DATAPACK_ID",None)
        return MekoMemory(opener=opener),store
    def test_meko_write_read_roundtrip(self):
        from never_twice import Agent,FAILURES
        mem,store=self._memory()
        a,b=Agent("Agent A",mem),Agent("Agent B",mem)
        first=[a.solve_first(f) for f in FAILURES]
        repeat=[b.solve_repeat(f,True) for f in FAILURES]
        self.assertEqual(sum(r["solved"] for r in first),12)
        self.assertEqual(len(store),12)
        self.assertEqual(sum(r["reused"] for r in repeat),12)
        self.assertEqual(sum(r["wrong"] for r in repeat),0)
    def test_meko_tampered_record_refused(self):
        mem,store=self._memory()
        from never_twice import Agent,FAILURES
        Agent("Agent A",mem).solve_first(FAILURES[0])
        sig=FAILURES[0]["sig"]
        store[sig]=store[sig].replace("return a+b","return 0")
        self.assertIsNone(mem.read(sig))
        self.assertEqual(mem.refusals[-1]["road"],"tamper_refused")

if __name__=="__main__": unittest.main()
