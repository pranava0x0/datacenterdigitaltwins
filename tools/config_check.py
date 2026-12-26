#!/usr/bin/env python3
"""Check each published twin's configuration against its own model, and say where its assumptions are.

  python3 tools/config_check.py                 # offline checks, report to stdout
  python3 tools/config_check.py --links         # also check that every cited source URL answers
  python3 tools/config_check.py --write PATH    # also write the report as Markdown

Offline checks, per twin:
  - every selectable component type carries a confidence tag (confirmed, reported or estimate);
  - a real site has a "known and assumed" table, each row with a basis, and known or reported rows cite a source;
  - where a table row gives a whole-number count of generators, turbines, cooling units or homes, the model has
    that many of the matching parts (the noise configuration's role keys say which parts those are).
It also reports how many part instances rest on confirmed, reported or estimated information, which is what the
viewer's "Colour by source confidence" view draws.

Link checks classify each URL as live (2xx/3xx), blocked (401/403/406/429/451/503, TLS or timeout: the site exists
but refused this fetcher) or dead (404/410, DNS failure). Blocked is not evidence a source is gone.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from twin_catalog import load_catalog  # noqa: E402

CONF = ("confirmed", "reported", "estimate")
BASIS = ("known", "reported", "estimated", "assumed")
# table-row wording -> noise-configuration roles whose parts it counts
ROLES = [(re.compile(r"\bturbines?\b", re.I), ("turbine",)),
         (re.compile(r"\bgenerators?\b(?! (?:wall|yard|building))|\bgen(?:erator)? sets?\b", re.I), ("gen", "mgen")),
         (re.compile(r"\bchillers?\b|\bcooling units?\b|\bdry coolers?\b", re.I), ("chiller", "drycooler")),
         (re.compile(r"^homes$|^nearest homes$", re.I), ("home",))]


def scene(root, tid):
    raw = (root / "twins" / tid / "out/scene.js").read_text()
    return json.loads(raw[raw.index("{"):raw.rindex("}") + 1])


def role_keys(noise):
    keys = {r: set(v) for r, v in noise.get("keys", {}).items()}
    if noise.get("turbine_key"):
        keys["turbine"] = {noise["turbine_key"]}
    if noise.get("homes_key"):
        keys["home"] = {noise["homes_key"]}
    return keys


def check_twin(root, row):
    tid, out = row["id"], []
    add = lambda status, check, detail: out.append((status, check, detail))
    S = scene(root, tid)
    types = S["types"]
    pick = [t for t in types if not t.get("info", {}).get("nopick")]
    untagged = [t["key"] for t in pick if t.get("info", {}).get("confidence") not in CONF]
    add("FAIL" if untagged else "ok", "type tags",
        ("untagged: " + ", ".join(untagged)) if untagged else "%d component types, all tagged" % len(pick))
    inst = Counter(types[p[0]].get("info", {}).get("confidence", "context") for p in S["parts"]
                   if not types[p[0]].get("info", {}).get("nopick"))
    total = sum(inst.values()) or 1
    share = ", ".join("%s %d%%" % (c, round(100 * inst[c] / total)) for c in CONF if inst[c])
    add("ok", "assumptions", "%d selectable parts: %s" % (total, share))

    cfg = S.get("meta", {}).get("config") or []
    if row["kind"] == "real-site":
        if not cfg:
            add("WARN", "table", "no known-and-assumed table in the scene: its inputs are only described in the subtitle")
        else:
            nob = [c.get("element") for c in cfg if c.get("basis") not in BASIS]
            nosrc = [c.get("element") for c in cfg if c.get("basis") in ("known", "reported") and not (c.get("url") or c.get("source"))]
            nonote = [c.get("element") for c in cfg if c.get("basis") in ("estimated", "assumed") and not (c.get("note") or "").strip()]
            bad = (["no basis: " + ", ".join(nob)] if nob else []) + (["known or reported without a source: " + ", ".join(nosrc)] if nosrc else []) \
                + (["estimated or assumed without saying how: " + ", ".join(nonote)] if nonote else [])
            n = Counter(c.get("basis") for c in cfg)
            add("FAIL" if bad else "ok", "table", "; ".join(bad) if bad else "%d rows: %s" % (len(cfg), ", ".join("%d %s" % (n[b], b) for b in BASIS if n[b])))
    noise_cfg = root / "twins" / tid / "noise.json"
    if cfg and noise_cfg.exists():
        N = json.loads(noise_cfg.read_text())
        keys = role_keys(N)
        counts = Counter(types[p[0]]["key"] for p in S["parts"])
        # large fleets are drawn as clusters, each one part at the summed sound power of `group` units (tools/realsite.py)
        # keyed by part type: only generator sets and roof units are clustered; cooling-tower cells are drawn one each
        group = {k: N.get("gen_group", 1) for k in keys.get("gen", ())}
        group["chiller"] = N.get("roof_group", 1)
        for c in cfg:
            if not isinstance(c.get("count"), int) or isinstance(c.get("count"), bool):
                continue
            for rx, roles in ROLES:
                if not rx.search(c.get("element", "")):
                    continue
                parts = {(r, k): counts[k] for r in roles for k in keys.get(r, ())}
                if not parts:
                    break
                units = round(sum(n * group.get(k, 1) for (_, k), n in parts.items()))
                drawn = sum(parts.values())
                how = "%d parts" % drawn + (" standing for %d units" % units if units != drawn else "")
                if units == c["count"]:
                    add("ok", "counts", "%s: %d in the table; the model has %s" % (c["element"], c["count"], how))
                # clusters can round the fleet by a unit or two; more than 0.1 dB is a real mismatch
                elif units and c["count"] and abs(10 * math.log10(units / c["count"])) <= 0.1:
                    add("ok", "counts", "%s: %d in the table; the model has %s, %+.2f dB in sound power (cluster rounding)"
                        % (c["element"], c["count"], how, 10 * math.log10(units / c["count"])))
                else:
                    add("WARN", "counts", "%s: the table says %d, the model has %s (%s)"
                        % (c["element"], c["count"], how, ", ".join(sorted(k for _, k in parts))))
                break
    return out


def collect_urls(root):
    urls = {}
    files = sorted(root.glob("twins/*/site.json")) + sorted(root.glob("twins/*/noise.json")) + sorted(root.glob("twins/*/evidence.json")) \
        + sorted(root.glob("research/site-records/*.json"))
    for f in files:
        for u in re.findall(r"https?://[^\s\"'<>)\]]+", f.read_text()):
            urls.setdefault(u.rstrip(".,;"), set()).add(str(f.relative_to(root)))
    return urls


def check_url(url, timeout=20):
    hdr = {"User-Agent": "Mozilla/5.0 (link check)", "Accept": "*/*"}
    for method in ("HEAD", "GET"):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method=method, headers=hdr), timeout=timeout) as r:
                return "live", r.status
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                if method == "HEAD":
                    continue          # some servers answer HEAD with 404; confirm with GET
                return "dead", e.code
            if method == "HEAD" and e.code in (400, 403, 405, 406, 429, 500, 501, 503):
                continue
            return ("blocked" if e.code in (401, 403, 406, 429, 451, 503) else "error"), e.code
        except urllib.error.URLError as e:
            if isinstance(e.reason, socket.gaierror):
                return "dead", "DNS"
            if isinstance(e.reason, (ssl.SSLError, socket.timeout, TimeoutError)):
                return "blocked", type(e.reason).__name__
            if method == "HEAD":
                continue
            return "blocked", str(e.reason)[:60]
        except (socket.timeout, TimeoutError, ssl.SSLError, ConnectionError) as e:
            if method == "HEAD":
                continue
            return "blocked", type(e).__name__
    return "blocked", "no answer"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--links", action="store_true")
    ap.add_argument("--write")
    a = ap.parse_args()
    lines, nfail = [], 0
    lines.append("# Configuration check\n\nGenerated by `tools/config_check.py`%s. Statuses: FAIL must be fixed; WARN needs a look; ok passed.\n"
                 % (" --links" if a.links else ""))
    lines.append("| Twin | Status | Check | Detail |\n|---|---|---|---|")
    for row in load_catalog(ROOT):
        if not row["published"] or not (ROOT / "twins" / row["id"] / "out/scene.js").exists():
            continue
        res = check_twin(ROOT, row)
        nfail += sum(s == "FAIL" for s, _, _ in res)
        ns = Counter(s for s, _, _ in res)
        print("%-32s %d FAIL %d WARN %d ok" % (row["id"], ns["FAIL"], ns["WARN"], ns["ok"]))
        for s, c, d in res:
            if s != "ok":
                print("    %s %s: %s" % (s, c, d))
            lines.append("| %s | %s | %s | %s |" % (row["id"], s, c, d.replace("|", "/")))
    if a.links:
        urls = collect_urls(ROOT)
        lines.append("\n## Cited sources\n\nlive: answered 2xx/3xx. blocked: the site refused this fetcher (check by hand in a browser). dead: 404/410 or no DNS.\n")
        lines.append("| Status | Code | URL | Cited in |\n|---|---|---|---|")
        last, stat = {}, Counter()
        for u in sorted(urls):
            host = u.split("/")[2]
            wait = 1.5 - (time.time() - last.get(host, 0))
            if wait > 0:
                time.sleep(wait)
            st, code = check_url(u)
            last[host] = time.time()
            stat[st] += 1
            if st != "live":
                print("    link %s %s %s" % (st, code, u))
            lines.append("| %s | %s | %s | %s |" % (st, code, u, ", ".join(sorted(urls[u]))))
        print("links: " + ", ".join("%d %s" % (n, s) for s, n in stat.most_common()))
        nfail += stat["dead"]
    if a.write:
        Path(a.write).write_text("\n".join(lines) + "\n")
        print("wrote " + a.write)
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()
