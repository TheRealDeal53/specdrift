"""Split BEHAVIOR_CHANGE verdicts into 'scalar repr only' (NEP 51: numpy 2 prints
np.float64(1.0) where 1.x printed 1.0) and other output changes."""
import json, re, sys
from collections import Counter

SCALAR = re.compile(r"np\.(?:float|int|uint|complex|bool|str|bytes|longdouble|clongdouble|datetime64|timedelta64|void|object)_?\d*\((.*?)\)|np\.(True|False)_")

def strip(s):
    prev = None
    while prev != s:
        prev, s = s, SCALAR.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), s)
    return s

def obs(run):
    return [(l, v) for l, v in run["observations"]], run["stdout"]

def classify(v):
    o, n = v["old"][0], v["new"][0]
    oo, os_ = obs(o); no, ns = obs(n)
    if len(oo) == len(no) and all(a[0] == b[0] and strip(a[1]) == strip(b[1]) for a, b in zip(oo, no)) and strip(os_) == strip(ns):
        return "scalar_repr_only"
    return "other"

out = {}
for name in sys.argv[1:]:
    r = json.load(open(f"{name}/report.json"))
    c = Counter(classify(v) for v in r["verdicts"] if v["kind"] == "BEHAVIOR_CHANGE")
    out[name] = dict(c)
    if "--show" in sys.argv[0:] and False:
        pass
print(json.dumps(out))
