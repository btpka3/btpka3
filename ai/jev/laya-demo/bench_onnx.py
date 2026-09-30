#!/usr/bin/env python3
"""Time the ONNX CPU path (fp32 vs INT8) against the numbers in bench.py.

Env: LAYA_DEMO_ONNX_DIR  directory holding laya.onnx / laya.int8.onnx
"""

import os
import time

from laya.onnx_agent import ONNXAgent

STATE = os.environ.get(
    "LAYA_DEMO_STATE",
    "鞋子两周后才到且尺码不对，另外我信用卡上有两笔重复扣款，请尽快退款",
)
QUESTIONS = {
    "dept": {
        "type": "choice",
        "instructions": "该由哪个部门处理 `state`？",
        "criteria": {
            "billing": "账单、扣款、退款",
            "logistics": "物流、到货、尺码退换",
            "tech": "故障、报错",
            "other": "其他",
        },
    }
}
ROOT = os.environ.get("LAYA_DEMO_ONNX_DIR", os.path.expanduser("~/.cache/laya-demo/onnx"))

print("graph              load_s   p50_ms   size_mb  answer")
for name in ("laya.onnx", "laya.int8.onnx"):
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        print("%-18s  -- missing, run  ./laya-local.sh onnx" % name)
        continue
    # torch.onnx spills the weights to a sibling <name>.data; the .onnx itself stays tiny.
    size = sum(
        os.path.getsize(p)
        for p in (path, path + ".data")
        if os.path.exists(p)
    )
    t0 = time.perf_counter()
    agent = ONNXAgent("convaiinnovations/laya", path)
    load = time.perf_counter() - t0
    agent.system_one(STATE, QUESTIONS)
    marks = []
    for _ in range(8):
        t = time.perf_counter()
        res = agent.system_one(STATE, QUESTIONS)
        marks.append((time.perf_counter() - t) * 1000)
    marks.sort()
    print(
        "%-18s  %6.1f  %7.1f  %8.0f  dept=%s"
        % (
            name,
            load,
            marks[len(marks) // 2],
            size / 1e6,
            res["answers"]["dept"]["choice"],
        )
    )
