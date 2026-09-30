"""README「换套标签命名」结论的可复现探针：扫 device × 问题打包 × 标签命名。

注意：这是*合成 state 文本探针*，不是真实贪吃蛇对局。
用法：.venv/bin/python probe_state_labels.py
"""
import json

from laya import Router

state = {
    "board": "24x16 棋盘，蛇头 (12,8)，蛇身向左延伸 6 格",
    "food": "食物在 (18,8)，右侧 6 格，同一行",
    "walls": "上边界距离 8 格，下边界 8 格，左边界 12 格，右边界 6 格",
    "note": "蛇身右侧两格处有一段回折的身体",
}

INS = "蛇下一步往哪个方向走最安全且最接近食物？"
DESC = {
    "up": "向上，避开身体且不失接近食物的进度",
    "down": "向下，避开身体",
    "left": "向左回头，通常因撞到蛇身而致命",
    "right": "向右直冲食物",
}
RENAME = {"up": "A", "down": "B", "left": "C", "right": "D"}

LABELS = {
    "语义名": lambda k: k,
    "不透明": lambda k: RENAME[k],
    "空描述": lambda k: k,
}

EXTRA = {
    "risk": {"type": "noul", "instructions": "当前是否存在一条不撞墙不撞自己的安全路线？"},
    "food": {"type": "noul", "instructions": "当前食物是否可达？"},
}


def questions(kind, bundle):
    crit = {}
    for k, desc in DESC.items():
        crit[LABELS[kind](k)] = None if kind == "空描述" else desc
    q = {"move": {"type": "choice", "instructions": INS, "criteria": crit}}
    if bundle == "3问":
        q.update(EXTRA)
    return q


for device in ("mps", "cpu"):
    router = Router(device=device, preload=True, max_loaded=3)
    for bundle in ("1问", "3问"):
        for kind in ("语义名", "不透明", "空描述"):
            a = router.predict(state, questions(kind, bundle))["answers"]["move"]
            probs = " ".join("%s=%.4f" % kv for kv in a["probabilities"].items())
            print("%-4s %-4s %-6s -> %-6s conf=%.3f ans_conf=%.3f | %s"
                  % (device, bundle, kind, a["choice"], a["confidence"],
                     a["answer_confidence"], probs))
