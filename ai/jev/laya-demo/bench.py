#!/usr/bin/env python3
"""Measure Laya latency per device on this machine.

Usage:  python bench.py [cpu mps cuda ...]     (default: every device torch answers yes to)

Env:    LAYA_DEMO_ITERS   warm iterations per device, default 10
        LAYA_DEMO_STATE   request text to score
"""

import os
import statistics
import sys
import time

from laya import Router

DEFAULT_STATE = (
    "鞋子两周后才到且尺码不对，另外我信用卡上有两笔重复扣款，请尽快退款"
)

QUESTIONS = {
    "dept": {
        "type": "choice",
        "instructions": "该由哪个部门处理？",
        "criteria": {
            "billing": "账单、扣款、退款",
            "tech": "故障、报错、集成问题",
            "other": "其他",
        },
    },
    "urgent": {"type": "noul", "instructions": "是否需要紧急人工介入？"},
    "angry": {
        "type": "score",
        "instructions": "客户有多不满？",
        "criteria": ["calm", "annoyed", "furious"],
    },
}


def available_devices():
    import torch

    devs = ["cpu"]
    if torch.backends.mps.is_available():
        devs.append("mps")
    if torch.cuda.is_available():
        devs.append("cuda")
    return devs


def main():
    state = os.environ.get("LAYA_DEMO_STATE", DEFAULT_STATE)
    iters = int(os.environ.get("LAYA_DEMO_ITERS", "10"))
    devices = sys.argv[1:] or available_devices()

    print("device  cold_ms   p50_ms   p95_ms   mean_ms   answer")
    for dev in devices:
        t0 = time.perf_counter()
        router = Router(preload=True, device=dev)
        router.predict(state, QUESTIONS)  # first pass: graph build + weights resident
        cold = (time.perf_counter() - t0) * 1000

        marks = []
        last = None
        for _ in range(iters):
            t = time.perf_counter()
            last = router.predict(state, QUESTIONS)
            marks.append((time.perf_counter() - t) * 1000)

        marks.sort()
        q = lambda p: marks[min(len(marks) - 1, int(p * len(marks)))]
        ans = "%s=%s" % (
            "dept",
            last["answers"]["dept"]["choice"],
        )
        print(
            "%-6s  %8.0f  %7.1f  %7.1f  %8.1f   %s"
            % (dev, cold, q(0.50), q(0.95), statistics.mean(marks), ans)
        )


if __name__ == "__main__":
    main()
