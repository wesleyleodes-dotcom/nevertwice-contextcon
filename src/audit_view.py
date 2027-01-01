"""Build the clickable audit view judges can open with no account.

Static HTML, zero external links, zero scripts. Every row answers, in
one place: what failed, why, what fix was reused, what evidence sealed
it, how to roll back, and the reality-verifier verdict recomputed at
build time. Refusals are listed plainly at the end.
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from bigger_job import ALL_FAILURES, measure_bigger
from never_twice import audit_measure, refusals
from reality_verifier import verify_record

CSS = """
body{font-family:Georgia,serif;background:#10131f;color:#f2ead8;margin:0;padding:32px}
h1{font-size:34px;margin:0 0 6px;color:#f5c86b}
.sub{color:#c9c2ae;margin:0 0 22px}
.counts{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 24px}
.count{background:#1b2036;border:1px solid #3a4166;border-radius:10px;padding:10px 14px}
.count b{color:#7fe3c0;font-size:20px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border:1px solid #3a4166;padding:8px;vertical-align:top;text-align:left}
th{background:#232947;color:#f5c86b}
code{font-family:ui-monospace,monospace;color:#a8e6ff;white-space:pre-wrap}
.verified{color:#7fe3c0;font-weight:bold}
.refusals{margin-top:26px;background:#1b2036;border:1px solid #3a4166;border-radius:10px;padding:16px}
.note{color:#c9c2ae;font-size:13px;margin-top:18px}
"""


def build_audit_html(job=None, ref=None):
    if job is None:
        job = measure_bigger()
        ref = refusals(job)
    related = {f["sig"]: f["related"] for f in ALL_FAILURES}
    rows = []
    for sig in sorted(job["memory"].records):
        r = job["memory"].records[sig]
        verdict = verify_record(r, related.get(sig))
        rows.append(
            "<tr>"
            f"<td><code>{html.escape(sig)}</code></td>"
            f"<td>{html.escape(r['cause'])}</td>"
            f"<td><code>{html.escape(r['fix'])}</code></td>"
            f"<td>{html.escape(r['evidence'])}</td>"
            f"<td>{html.escape(r['rollback'])}</td>"
            f"<td class=\"verified\">{verdict['verdict']}</td>"
            "</tr>"
        )
    refusal_items = "".join(
        f"<li>refused {html.escape(x['road'])} — <code>{html.escape(str(x['sig']))}</code></li>"
        for x in job["memory"].refusals
    ) or "<li>none recorded in this build</li>"
    saved = job["baseline_tokens"] - job["shared_tokens"]
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>NeverTwice Audit View</title><style>{CSS}</style></head>
<body>
<h1>NeverTwice Audit View</h1>
<p class="sub">Never solve the same failure twice — and prove why.
Presenter: Leodes Wesley. Static page, no account, no external links.</p>
<div class="counts">
<div class="count">Failures <b>{job['failures']}</b></div>
<div class="count">First solved <b>{job['first_solved']} of {job['failures']}</b></div>
<div class="count">Reused <b>{job['shared_reused']} of {job['failures']}</b></div>
<div class="count">Token proxy <b>{job['baseline_tokens']} to {job['shared_tokens']}</b></div>
<div class="count">Saved <b>{saved}</b></div>
<div class="count">Wrong <b>{job['baseline_wrong']} to {job['shared_wrong']}</b></div>
<div class="count">Third agent <b>{job['third_reused']} of {job['failures']}</b></div>
</div>
<table><thead><tr><th>Failure</th><th>Why it failed</th><th>Fix reused</th>
<th>Evidence</th><th>Rollback</th><th>Verifier</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<div class="refusals"><h2>Refusals recorded: {len(job['memory'].refusals)}</h2>
<ul>{refusal_items}</ul></div>
<p class="note">Token counts are a whitespace-token proxy, counted the same
on both roads. The proxy is not a model bill and not live LLM token usage.
World-unique proved 0. Winning not guaranteed.</p>
</body></html>
"""


if __name__ == "__main__":
    job = measure_bigger()
    ref = refusals(job)
    aud = audit_measure(job)
    out = os.path.join(os.path.dirname(__file__), "..", "audit_view.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build_audit_html(job, ref))
    print(f"audit_view.html written; audit questions {aud['correct']} of {aud['questions']}")
