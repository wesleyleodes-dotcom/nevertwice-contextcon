"""Meko shared-memory adapter, wired 2026-12-31.

Uses the hosted Meko MCP endpoint with the owner's own API key from the
MEKO_API_KEY environment variable (never committed). MEKO_DATAPACK_ID is
optional: omitted means the account default datapack. Write calls the
memory_add tool with the sealed record as JSON text; read calls
memory_search for the failure signature and only accepts a returned record
whose seal verifies. Without an accepted key in the environment it refuses plainly
instead of faking a result.
"""
import json, os, re, urllib.error, urllib.request
from never_twice import BODY, seal

MARKER="NEVERTWICE_RECORD_V2"

class MekoNotConnected(RuntimeError): pass

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise MekoNotConnected("Meko endpoint redirected; refusing")

class MekoMemory:
    """Same write/read interface as the local SharedMemory store."""
    def __init__(self, opener=None):
        self.key=os.environ.get("MEKO_API_KEY","").strip()
        self.datapack=os.environ.get("MEKO_DATAPACK_ID","").strip()
        self.url=os.environ.get("MEKO_MCP_URL","https://mcp.mekodata.ai/mcp")
        self.next_seq=1
        self.refusals=[]
        self._session=None
        self._seq=0
        self._ready=False
        self._opener=opener or urllib.request.build_opener(_NoRedirect()).open

    def _check(self):
        if not self.key:
            raise MekoNotConnected("Meko not connected: MEKO_API_KEY not set; no key was used")

    def _send(self, method, params, notification=False):
        self._seq+=1
        rid=None if notification else self._seq
        body={"jsonrpc":"2.0","method":method,"params":params}
        if rid is not None: body["id"]=rid
        headers={"Content-Type":"application/json",
                 "Accept":"application/json, text/event-stream",
                 "MCP-Protocol-Version":"2025-06-18",
                 "User-Agent":"nevertwice-mcp/1.0",
                 "Authorization":"Bearer "+self.key}
        if self._session: headers["Mcp-Session-Id"]=self._session
        req=urllib.request.Request(self.url, data=json.dumps(body).encode(),
                                   headers=headers, method="POST")
        try:
            with self._opener(req, timeout=45) as resp:
                sess=resp.headers.get("Mcp-Session-Id")
                if sess: self._session=sess
                if notification:
                    if resp.status==202: return None
                    raise MekoNotConnected("Meko did not accept initialization")
                return self._read_result(resp, rid)
        except urllib.error.HTTPError as e:
            try: diag=e.read().decode("utf-8","replace")[:500]
            except Exception: diag=""
            diag=re.sub(r"(?i)(Bearer\s+)[A-Za-z0-9._~+/=-]+",r"\1<redacted>",diag)
            diag=re.sub(r"mko_tkn_[A-Za-z0-9._~+/=-]+","<redacted>",diag)
            raise MekoNotConnected(f"Meko returned HTTP {e.code}; not replayed; body={diag!r}") from None
        except (urllib.error.URLError, TimeoutError, OSError):
            raise MekoNotConnected("Meko request did not complete; check before retrying") from None

    @staticmethod
    def _decode(payload, rid):
        msg=json.loads(payload)
        if not isinstance(msg, dict) or msg.get("id")!=rid: return None
        if "error" in msg: raise MekoNotConnected("Meko returned an error; not replayed")
        if not isinstance(msg.get("result"), dict):
            raise MekoNotConnected("Meko returned no result")
        return msg["result"]

    def _read_result(self, resp, rid):
        ctype=resp.headers.get_content_type()
        if ctype=="application/json":
            out=self._decode(resp.read(), rid)
            if out is None: raise MekoNotConnected("Meko returned wrong request id")
            return out
        if ctype!="text/event-stream":
            raise MekoNotConnected("Meko returned unsupported content type")
        data=[]
        while True:
            line=resp.readline()
            if not line: raise MekoNotConnected("Meko stream ended before result")
            line=line.rstrip(b"\r\n")
            if line.startswith(b"data:"): data.append(line[5:].lstrip(b" "))
            elif not line and data:
                out=self._decode(b"\n".join(data), rid); data.clear()
                if out is not None: return out

    def _connect(self):
        self._check()
        if self._ready: return
        self._send("initialize", {"protocolVersion":"2025-06-18","capabilities":{},
                    "clientInfo":{"name":"nevertwice","version":"1"}})
        self._send("notifications/initialized", {}, notification=True)
        self._ready=True

    def _call(self, tool, arguments):
        self._connect()
        args=dict(arguments)
        if self.datapack: args["datapack_id"]=self.datapack
        result=self._send("tools/call", {"name":tool,"arguments":args})
        if result.get("isError"):
            raise MekoNotConnected(f"Meko tool {tool} returned an error")
        return result

    def write(self, record):
        if record.get("version",0)<2 or record.get("seal")!=seal({k:record[k] for k in BODY}):
            self.refusals.append({"road":"tamper_refused","sig":record.get("sig")})
            return {"kept":False,"road":"tamper_refused"}
        text=MARKER+" "+json.dumps(record, sort_keys=True)
        self._call("memory_add", {"text":text,"agent_id":"nevertwice",
                    "metadata":{"sig":record["sig"],"seal":record["seal"]}})
        return {"kept":True,"road":"meko_memory_add"}

    def read(self, sig):
        result=self._call("memory_search",
                    {"query":f"{MARKER} {sig}","agent_id":"nevertwice","limit":10})
        best=None
        for rec in _records_in(result):
            if rec.get("sig")!=sig: continue
            if rec.get("seal")!=seal({k:rec.get(k) for k in BODY}):
                self.refusals.append({"road":"tamper_refused","sig":sig}); continue
            if best is None or rec.get("seq",0)>best.get("seq",0): best=rec
        return best

def _records_in(node):
    """Yield sealed-record dicts found in nested MCP result text/JSON."""
    if isinstance(node, dict):
        if "sig" in node and "seal" in node: yield node
        for v in node.values(): yield from _records_in(v)
    elif isinstance(node, list):
        for v in node: yield from _records_in(v)
    elif isinstance(node, str):
        start=node.find("{")
        while start!=-1:
            try:
                obj,end=json.JSONDecoder().raw_decode(node[start:])
            except ValueError:
                break
            yield from _records_in(obj)
            start=node.find("{", start+end)
