#!/usr/bin/env python3
"""贪吃蛇对局：每一步真的调用一次 laya 前向，可选终端实时观看。

四种策略互为对照，给出零样本 laya 在真对局里的实测水位：

    model    纯模型选方向（无护栏），撞死就算撞死 —— 零样本空间能力的真实水位
    guard    确定性层先算可行集 `feasible()`，模型只在这个集合里投票 —— 生产上能用的形态
    greedy   不调模型，直接走可行集的第一个 —— 上限参照
    random   随机合法方向 —— 下限参照

    --hints  把「这一步会不会撞死 / 离食物几格」写进 choice 的 criteria 描述里。
    --geo    给模型补几何：state 里加逐行棋盘，criteria 改写成「最短路径首步 / 要多走 N 步 / 走过去就到不了食物」
             加「走完后剩余空格数」。与 --hints 同时给时，非致死方向的文案走 --geo 这套。
             默认两个都关：只给 up/down/left/right 四个中性词，考察模型自己有没有空间感。

`guard` 为什么不是「模型选、撞死了护栏再兜」：那样护栏只在最坏的一帧介入，其余帧由近乎均匀分布的
概率主导方向，实测会原地打转把 --max-steps 跑满（`cause=timeout`）。可行集判据见 `feasible()`。

用法见 laya-local.sh snake（--help 有全部开关）。
"""

import argparse
import json
import os
import random
import sys
import time
from collections import deque

DIRS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}
OPP = {"up": "down", "down": "up", "left": "right", "right": "left"}

TEXT = {
    "zh": {
        "instr": "蛇下一步往哪个方向走？",
        "plain": {"up": "向上", "down": "向下", "left": "向左", "right": "向右"},
        "safe": "%s：可走",
        "fatal_wall": "%s：撞墙，立刻致死",
        "fatal_body": "%s：撞到自己，立刻致死",
        "fatal_reverse": "%s：掉头撞脖子，立刻致死",
        "food": "，距食物 %d 格",
        "noul": "当前是否至少存在一个不会立刻致死的方向？",
        "board": "%dx%d 棋盘，列 x 从 0 到 %d，行 y 从 0 到 %d",
        "head": "蛇头在 (%d,%d)",
        "food_at": "食物在 (%d,%d)",
        "body": "蛇身 %d 节，紧贴蛇头的是 (%d,%d)",
        "walls": "距上边界 %d 格，距下边界 %d 格，距左边界 %d 格，距右边界 %d 格",
        "grid": "棋盘逐行（第 0 行是 y=0，# 蛇身，H 蛇头，f 食物，. 空格）：",
        "path": "到食物最短路长 %s 步",
        "geo_path": "%s：最短路径首步，走完后还剩 %d 个空格",
        "geo_detour": "%s：要多走 %d 步，走完后还剩 %d 个空格",
        "geo_none": "%s：走过去就到不了食物，走完后还剩 %d 个空格",
    },
    "en": {
        "instr": "Which direction should the snake move next?",
        "plain": {"up": "up", "down": "down", "left": "left", "right": "right"},
        "safe": "%s: safe to take",
        "fatal_wall": "%s: hits a wall, instantly fatal",
        "fatal_body": "%s: hits its own body, instantly fatal",
        "fatal_reverse": "%s: reverses into its neck, instantly fatal",
        "food": ", %d cells from the food",
        "noul": "Is there at least one direction that is not instantly fatal?",
        "board": "%dx%d board, column x from 0 to %d, row y from 0 to %d",
        "head": "head at (%d,%d)",
        "food_at": "food at (%d,%d)",
        "body": "body of %d cells, the one behind the head is (%d,%d)",
        "walls": "walls: %d up, %d down, %d left, %d right",
        "grid": "Board rows (row 0 is y=0, # body, H head, f food, . empty):",
        "path": "shortest path to food: %s steps",
        "geo_path": "%s: first step on the shortest path, %d free cells left after",
        "geo_detour": "%s: costs %d extra steps, %d free cells left after",
        "geo_none": "%s: walking there makes the food unreachable, %d free cells left after",
    },
}


class Game:
    def __init__(self, w, h, rng):
        self.w, self.h, self.rng = w, h, rng
        cy = h // 2
        self.snake = [(1, cy), (0, cy)]  # 头在前
        self.dir = "right"
        self.food = self._free_cell()
        self.score = 0
        self.steps = 0
        self.alive = True

    def _free_cell(self):
        taken = set(self.snake)
        free = [(x, y) for x in range(self.w) for y in range(self.h) if (x, y) not in taken]
        return self.rng.choice(free) if free else None

    def head(self):
        return self.snake[0]

    def fatal(self, d):
        """返回致死原因（wall/body/reverse）或 None。撞尾巴不算：尾巴下一帧会挪走。"""
        hx, hy = self.head()
        nx, ny = (hx + DIRS[d][0], hy + DIRS[d][1])
        if nx < 0 or ny < 0 or nx >= self.w or ny >= self.h:
            return "wall"
        if d == OPP[self.dir]:
            return "reverse"
        if (nx, ny) in self.snake[:-1]:
            return "body"
        return None

    def legal(self):
        return [d for d in DIRS if self.fatal(d) is None]

    def step(self, d):
        reason = self.fatal(d)  # 必须在改 self.dir 之前判：reverse 的判据依赖旧方向
        self.dir = d
        hx, hy = self.head()
        new = (hx + DIRS[d][0], hy + DIRS[d][1])
        if reason:
            self.alive = False
            self.steps += 1
            return
        self.snake.insert(0, new)
        if new == self.food:
            self.score += 1
            self.food = self._free_cell()
        else:
            self.snake.pop()
        self.steps += 1


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def step_cell(g, d):
    hx, hy = g.head()
    return (hx + DIRS[d][0], hy + DIRS[d][1])


def bfs_dist(g, start, goal):
    """start 到 goal 的最短步数，不可达返回 None。尾巴那格下一帧会挪走，所以只把 snake[:-1] 当占位。

    `start == goal` 必须返回 0：调用方会用「已经站在 goal 上的格子」再问一次距离，
    少了这条就会把「下一步就吃到」判成非最短路径。"""
    if start == goal:
        return 0
    occ = set(g.snake[:-1])
    q = deque([(start, 0)])
    seen = {start}
    while q:
        pos, dist = q.popleft()
        for dx, dy in DIRS.values():
            nxt = (pos[0] + dx, pos[1] + dy)
            if nxt == goal:
                return dist + 1
            if nxt in seen or nxt in occ or not (0 <= nxt[0] < g.w and 0 <= nxt[1] < g.h):
                continue
            seen.add(nxt)
            q.append((nxt, dist + 1))
    return None


def path_firsts(g, goal):
    """落在「蛇头到 goal 最短路径」上的合法第一步，按 DIRS 声明序返回（tie 要可复现，不能随机）。"""
    dist = bfs_dist(g, g.head(), goal)
    if dist is None:
        return []
    return [d for d in g.legal() if bfs_dist(g, step_cell(g, d), goal) == dist - 1]


def free_after(g, d):
    """走 d 之后新蛇头还能洪泛到的空格数。这里把整条蛇身（含尾巴）都算占位 —— 空间判据要保守。"""
    nh = step_cell(g, d)
    occ = set(g.snake) | {nh}
    q, seen = deque([nh]), {nh}
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS.values():
            nxt = (x + dx, y + dy)
            if nxt in seen or nxt in occ or not (0 <= nxt[0] < g.w and 0 <= nxt[1] < g.h):
                continue
            seen.add(nxt)
            q.append(nxt)
    return len(seen) - 1


def dist_to_tail(g, d):
    """走 d 之后新蛇头到自己尾巴的 BFS 步数，到不了给一个大数。"""
    v = bfs_dist(g, step_cell(g, d), g.snake[-1])
    return 10 ** 6 if v is None else v


def feasible(g):
    """确定性可行集 —— 护栏和贪心共用同一份判据：

      1. 到食物的最短路径首步，且走完不被封死（剩余空格 >= 蛇长）
      2. 最短路径全都会封死时，在保得住蛇长的合法步里挑「离自己尾巴最近」的：
         吃不到食物的每一帧都该往回绕，绕着尾巴转才保得住那条「随时能回到尾」的不变量。
         按剩余空格排会让蛇头被开阔区吸走，绕成大圈后自己封自己
      3. 全都保不住时跟着自己尾巴走：追尾是唯一不会把自己封死的走法，
         所以「不重访近期格子」这类常见补丁反而会把这条路否掉

    返回空列表表示真没有合法方向，此时才判死。"""
    legal = g.legal()
    if not legal:
        return []
    need = len(g.snake)
    room = {d: free_after(g, d) for d in legal}
    on_path = [d for d in path_firsts(g, g.food) if room[d] >= need]
    if on_path:
        return on_path
    keep = [d for d in legal if room[d] >= need]
    if keep:
        return sorted(keep, key=lambda d: (dist_to_tail(g, d), -room[d]))
    return path_firsts(g, g.snake[-1]) or legal


def greedy_dir(g):
    """不调模型时的走法：可行集的第一个（集合已按最短路径优先排好）。"""
    pool = feasible(g)
    return pool[0] if pool else None


def grid_of(g, t):
    """把棋盘渲染成逐行文本 —— --geo 唯一能给模型的几何信息。"""
    body = set(g.snake[1:])
    hx, hy = g.head()
    rows = []
    for y in range(g.h):
        row = []
        for x in range(g.w):
            if (x, y) == (hx, hy):
                row.append("H")
            elif (x, y) in body:
                row.append("#")
            elif (x, y) == g.food:
                row.append("f")
            else:
                row.append(".")
        rows.append("".join(row))
    return t["grid"] + "\n" + "\n".join(rows)


def build_state(g, lang, geo=False):
    t = TEXT[lang]
    hx, hy = g.head()
    st = {
        "board": t["board"] % (g.w, g.h, g.w - 1, g.h - 1),
        "head": t["head"] % (hx, hy),
        "food_at": t["food_at"] % g.food,
        "body": t["body"] % (len(g.snake), g.snake[1][0], g.snake[1][1]) if len(g.snake) > 1 else t["body"] % (1, hx, hy),
        "walls": t["walls"] % (hy, g.h - 1 - hy, hx, g.w - 1 - hx),
    }
    if geo:
        st["grid"] = grid_of(g, t)
        dist = bfs_dist(g, g.head(), g.food)
        st["path"] = t["path"] % (dist if dist is not None else "-")
    return st


def build_questions(g, lang, hints, geo=False):
    t = TEXT[lang]
    hx, hy = g.head()
    dist0 = bfs_dist(g, g.head(), g.food)
    crit = {}
    for d in ("up", "down", "left", "right"):
        if not hints and not geo:
            crit[t["plain"][d]] = None
            continue
        why = g.fatal(d)
        if why:
            crit[t["plain"][d]] = t[{"wall": "fatal_wall", "body": "fatal_body", "reverse": "fatal_reverse"}[why]] % t["plain"][d]
        elif geo:
            after = bfs_dist(g, step_cell(g, d), g.food)
            room = free_after(g, d)
            if after is None:
                crit[t["plain"][d]] = t["geo_none"] % (t["plain"][d], room)
            elif dist0 is not None and after == dist0 - 1:
                crit[t["plain"][d]] = t["geo_path"] % (t["plain"][d], room)
            else:
                extra = "-" if dist0 is None else after - (dist0 - 1)
                crit[t["plain"][d]] = t["geo_detour"] % (t["plain"][d], extra, room)
        else:
            nxt = (hx + DIRS[d][0], hy + DIRS[d][1])
            crit[t["plain"][d]] = (t["safe"] % t["plain"][d]) + (t["food"] % manhattan(nxt, g.food))
    return {
        "move": {"type": "choice", "instructions": t["instr"], "criteria": crit},
        "escape": {"type": "noul", "instructions": t["noul"]},
    }


def plain_of(d, lang):
    return TEXT[lang]["plain"][d]


def d_of(plain, lang):
    for k, v in TEXT[lang]["plain"].items():
        if v == plain:
            return k
    return None


class Screen:
    """终端实时画面：ANSI 原地重绘，非 TTY 时自动静默。"""

    def __init__(self, g, enabled, fps):
        self.g, self.on, self.delay = g, enabled, (1.0 / fps if fps else 0.0)
        if self.on:
            sys.stdout.write("\x1b[2J\x1b[?25l")
            sys.stdout.flush()

    def draw(self, line, info):
        if not self.on:
            return
        g = self.g
        chars = [["." for _ in range(g.w)] for _ in range(g.h)]
        if g.food:
            fx, fy = g.food
            chars[fy][fx] = "*"
        for i, (x, y) in enumerate(g.snake):
            chars[y][x] = "@" if i == 0 else "o"
        out = ["  +" + "-" * g.w + "+"]
        for y, row in enumerate(chars):
            out.append("  |" + "".join(row) + "|  y=%d" % y)
        out.append("  +" + "-" * g.w + "+")
        out.append("    " + " ".join("%-4d" % x for x in range(g.w)))
        out.append("")
        out.append(line)
        out.append(info)
        sys.stdout.write("\x1b[H" + "\n".join(out) + "\n")
        sys.stdout.flush()
        if self.delay:
            time.sleep(self.delay)

    def close(self):
        if self.on:
            sys.stdout.write("\x1b[?25h\n")
            sys.stdout.flush()


def play(policy, hints, lang, w, h, goal, max_steps, seed, router, view, fps, verbose, geo=False):
    rng = random.Random(seed)
    g = Game(w, h, rng)
    screen = Screen(g, view and not verbose, fps)
    questions = build_questions(g, lang, hints, geo)
    state = build_state(g, lang, geo)
    lat = []
    confs = []
    overrides = 0
    model_fatal = 0
    trapped = 0
    last = ""
    while g.alive and g.score < goal and g.steps < max_steps:
        note = ""
        if policy in ("greedy", "random"):
            d = greedy_dir(g) if policy == "greedy" else (rng.choice(g.legal()) if g.legal() else None)
            ans_conf, escape = None, None
            if d is None:
                g.alive = False
                break
        else:
            t0 = time.perf_counter()
            a = router.predict(state, questions)["answers"]
            lat.append((time.perf_counter() - t0) * 1000)
            ans_conf = a["move"]["answer_confidence"]
            escape = a["escape"]["noul"]
            confs.append(ans_conf)
            ranked = sorted(a["move"]["probabilities"].items(), key=lambda kv: -kv[1])
            top = d_of(ranked[0][0], lang) if ranked else None
            if top is not None and g.fatal(top):
                model_fatal += 1
            if policy == "model":
                d = top if top is not None else rng.choice(list(DIRS))
            else:
                pool = feasible(g)
                if not pool:
                    trapped += 1
                    g.alive = False
                    break
                d = None
                for label, _ in ranked:
                    c = d_of(label, lang)
                    if c in pool:
                        d = c
                        break
                if d is None:
                    d = pool[0]
                if d != top:
                    overrides += 1
                    note = " 接管(模型选 %s)" % (top or "?")
        g.step(d)
        state = build_state(g, lang, geo)
        if hints or geo:  # 问题文本里写了棋盘事实，必须逐步重建
            questions = build_questions(g, lang, hints, geo)
        probs = ""
        if policy not in ("greedy", "random") and lat:
            probs = " ans_conf=%.3f escape=%.3f %.0fms" % (ans_conf, escape, lat[-1])
        line = "step %3d  score %2d  len %2d  %s -> %s%s%s" % (g.steps, g.score, len(g.snake), policy, d, probs, note)
        last = line
        if verbose:
            print(line)
        screen.draw(line, "")
    screen.close()
    return {
        "policy": policy,
        "hints": hints,
        "geo": geo,
        "lang": lang,
        "win": g.score >= goal,
        "score": g.score,
        "steps": g.steps,
        "cause": "goal" if g.score >= goal else ("timeout" if g.steps >= max_steps else "collision"),
        "model_fatal": model_fatal,
        "overrides": overrides,
        "trapped": trapped,
        "mean_conf": (sum(confs) / len(confs)) if confs else None,
        "max_conf": max(confs) if confs else None,
        "p50_ms": q(lat, 0.5),
        "p95_ms": q(lat, 0.95),
        "calls": len(lat),
        "lat": lat,
        "last": last,
    }


def q(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


SWEEP = [
    ("model", False, False), ("model", True, False),
    ("guard", False, False), ("guard", True, False), ("guard", False, True),
    ("greedy", False, False), ("random", False, False),
]


def sweep(a, router):
    """同一批 seed 上跑七组对照，产出 README 用的那张表。"""
    rows = []
    for policy, hints, geo in SWEEP:
        rs = [play(policy, hints, a.lang, a.width, a.height, a.goal, a.max_steps, a.seed + i,
                    router if policy in ("model", "guard") else None, False, a.fps, verbose=False, geo=geo)
              for i in range(a.games)]
        wins = sum(1 for r in rs if r["win"])
        calls = sum(r["calls"] for r in rs)
        lat = [v for r in rs for v in r["lat"]]
        confs = [c["mean_conf"] for c in rs if c["mean_conf"] is not None]
        rows.append({
            "policy": policy, "hints": hints, "geo": geo, "games": a.games, "seed": a.seed, "goal": a.goal,
            "wins": "%d/%d" % (wins, a.games),
            "win_rate": wins / len(rs),
            "mean_score": sum(r["score"] for r in rs) / len(rs),
            "mean_steps": sum(r["steps"] for r in rs) / len(rs),
            "deaths": sum(1 for r in rs if r["cause"] == "collision"),
            "timeouts": sum(1 for r in rs if r["cause"] == "timeout"),
            "model_fatal": sum(r["model_fatal"] for r in rs),
            "overrides": sum(r["overrides"] for r in rs),
            "trapped": sum(r["trapped"] for r in rs),
            "mean_conf": (sum(confs) / len(confs)) if confs else None,
            "calls": calls,
            "p50_ms": q(lat, 0.5),
            "p95_ms": q(lat, 0.95),
        })
        print("  %-7s hints=%-5s geo=%-5s -> 胜 %-6s 平均分 %-6.2f 平均步数 %-6.1f 撞死 %d 超时 %d"
              " 选到致死步 %d 接管 %d 次 困死 %d mean_conf %s 每步 p50 %s p95 %s"
              % (policy, hints, geo, rows[-1]["wins"], rows[-1]["mean_score"], rows[-1]["mean_steps"],
                 rows[-1]["deaths"], rows[-1]["timeouts"], rows[-1]["model_fatal"], rows[-1]["overrides"],
                 rows[-1]["trapped"],
                 "%.3f" % rows[-1]["mean_conf"] if rows[-1]["mean_conf"] else "n/a",
                 "%.0f ms" % rows[-1]["p50_ms"] if rows[-1]["p50_ms"] else "n/a",
                 "%.0f ms" % rows[-1]["p95_ms"] if rows[-1]["p95_ms"] else "（不调模型）"))
    return rows


EPILOG = """推荐用法（默认已是 guard / zh / mps，不写任何 flag 就是「看一局」）:

  ./laya-local.sh snake --geo                              让模型自己避开死路（接管率最低，看这个）
  ./laya-local.sh snake --fps 8 --goal 3                   快速看一局
  ./laya-local.sh snake --policy model                     零样本真实水位：默认第一帧就撞死，不是 bug
  ./laya-local.sh snake --view --fps 20 > .tmp/f.ansi      无 TTY 也要留画面存档（less -R 逐帧看）
  ./laya-local.sh snake --sweep --games 3 --goal 8 \\
      --max-steps 150 --json .tmp/snake_sweep.json         七组对照，README 那张表的出处
  ./laya-local.sh snake --policy greedy --games 40 \\
      --goal 30 --max-steps 1200                           只回归确定性判据（不调模型，秒级出数）

只有 --policy model/guard 与 --sweep 会加载权重；--help / greedy / random 随时可跑。
"""


def main():
    ap = argparse.ArgumentParser(
        description="laya 驱动的贪吃蛇：实时观看或批量验证。"
                    "决策来源由 --policy 决定，确定性可行集见 snake.py 里的 feasible()。",
        epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--policy", default="guard", choices=["model", "guard", "greedy", "random"],
                    help="决策来源：model = 纯模型零样本、无护栏（用来看真实水位，常第一帧撞死）；"
                         "guard = 确定性层先算可行集、模型只在集合内按概率投票（集合空才判困死）；"
                         "greedy = 不调模型，直接走可行集第一个（判据回归基线）；"
                         "random = 只在合法方向里随机（下限基线）。默认 %(default)s")
    ap.add_argument("--hints", action="store_true",
                    help="把「哪个方向致死 + 到食物的曼哈顿距离」写进 4 选项的 criteria 描述。"
                         "默认关（criteria 只有 up/down/left/right 四个中性词）。24 帧实测：选到致死 9→0、"
                         "走最短首步 5→13，仍有 11 帧绕远 —— 会挑近的，不等于会规划")
    ap.add_argument("--geo", action="store_true",
                    help="补几何：state 里加逐行棋盘，criteria 改写成「这一步是否最短路径 / 绕几步 / 走完剩多少空格」，"
                         "覆盖 --hints 的写法。这是唯一能让模型自己避开死路的入口（代价：prompt 变长，每步更慢）")
    ap.add_argument("--lang", default="zh", choices=["zh", "en"],
                    help="state 与问题的语言：zh 走 multilingual checkpoint（默认，本机实测可用），"
                         "en 走 english。路由只看脚本份额不看语言，混写时落点会变，要确定性就显式 pin")
    ap.add_argument("--width", type=int, default=12, help="棋盘宽（默认 %(default)s）")
    ap.add_argument("--height", type=int, default=8, help="棋盘高（默认 %(default)s）；两数决定格子总数，蛇长逼近它就只能永远追尾")
    ap.add_argument("--goal", type=int, default=10,
                    help="吃到几个算赢（默认 %(default)s）。决定 win=True 与死因 cause=goal 的分界")
    ap.add_argument("--max-steps", type=int, default=200,
                    help="单局步数上限（默认 %(default)s），到点记 cause=timeout。"
                         "「卡在某个分数不动」就是这一档，判因必须看 cause 而不是只看分数")
    ap.add_argument("--seed", type=int, default=7, help="随机种子（默认 %(default)s），--games N 时跑 seed..seed+N-1")
    ap.add_argument("--games", type=int, default=1,
                    help="局数（默认 %(default)s）；>1 自动关画面、逐局一行并在末尾打汇总（通关数/平均分/死因分布）")
    ap.add_argument("--sweep", action="store_true",
                    help="七组对照（model / guard 各带 --hints，加 guard×--geo、greedy、random 基线），"
                         "同一批 seed，产出 README 那张表（默认关）")
    ap.add_argument("--fps", type=float, default=4.0,
                    help="实时模式的帧率（默认 %(default)s）。观看时的墙钟由 sleep 主导，与推理耗时无关 —— 测每步成本请配 --games 批量跑")
    ap.add_argument("--no-view", action="store_true", help="不画棋盘，只打每步一行（日志友好）")
    ap.add_argument("--view", action="store_true",
                    help="强制画棋盘（默认：单局且在真 TTY 里才画；非 TTY 要存档就加这个再重定向）")
    ap.add_argument("--device", default=os.environ.get("LAYA_DEMO_DEVICE", "mps"),
                    help="前向用的 torch device，如 cpu / mps / cuda:0（默认取环境变量 LAYA_DEMO_DEVICE，未设则 %(default)s）。"
                         "本机实测 mps p50 约 40 ms、cpu 约 112 ms")
    ap.add_argument("--json", metavar="PATH",
                    help="把每局指标写成 JSON（字段与 README 表列一一对应，含 model_fatal / overrides / trapped / mean_conf）。默认不写")
    a = ap.parse_args()

    needs_model = a.policy in ("model", "guard") or a.sweep
    router = None
    if needs_model:
        from laya import Router

        router = Router(device=a.device, preload=True, max_loaded=2)

    if a.sweep:
        print("sweep: %d 局/组，%dx%d 棋盘，goal=%d，max_steps=%d，device=%s，lang=%s，seed=%d"
              % (a.games, a.width, a.height, a.goal, a.max_steps, a.device, a.lang, a.seed))
        rows = sweep(a, router)
        if a.json:
            with open(a.json, "w") as fh:
                json.dump(rows, fh, ensure_ascii=False, indent=1)
            print("json: %s" % a.json)
        return

    batch = a.games > 1
    view = (not batch) and (not a.no_view) and (a.view or sys.stdout.isatty())
    per_step = (not batch) and (a.no_view or not view)
    results = []
    for i in range(a.games):
        seed = a.seed + i
        r = play(a.policy, a.hints, a.lang, a.width, a.height, a.goal, a.max_steps, seed,
                 router, view, a.fps, verbose=per_step, geo=a.geo)
        results.append(r)
        if batch:
            tail = ""
            if needs_model:
                lbl, act = ("接管", r["overrides"]) if a.policy == "guard" else ("选到致死", r["model_fatal"])
                tail = " | %s %d/%d 帧 mean_conf %s p50=%.0fms p95=%.0fms" % (
                    lbl, act, r["calls"], "%.3f" % r["mean_conf"] if r["mean_conf"] else "n/a",
                    r["p50_ms"] or 0, r["p95_ms"] or 0)
            print("game %d seed=%-4d win=%-5s score=%-3d steps=%-4d cause=%-9s%s"
                  % (i + 1, seed, r["win"], r["score"], r["steps"], r["cause"], tail))

    if batch:
        n = len(results)
        wins = sum(1 for r in results if r["win"])
        cause = {}
        for r in results:
            cause[r["cause"]] = cause.get(r["cause"], 0) + 1
        print("\n%s %dx%d goal=%d cap=%d seed=%d..%d：通关 %d/%d 平均分 %.2f 平均步数 %.1f 死因 %s"
              % (a.policy, a.width, a.height, a.goal, a.max_steps, a.seed, a.seed + n - 1,
                 wins, n, sum(r["score"] for r in results) / n,
                 sum(r["steps"] for r in results) / n, cause))

    if not batch:
        r = results[0]
        extra = ""
        if a.policy == "model":
            extra = " | 模型选到致死方向 %d 次" % r["model_fatal"]
        elif a.policy == "guard":
            extra = " | 护栏接管 %d/%d 帧（模型选到致死 %d 次）困死 %d 次" % (
                r["overrides"], r["calls"], r["model_fatal"], r["trapped"])
        print("\n%s: win=%s score=%d steps=%d cause=%s%s"
              % (a.policy, r["win"], r["score"], r["steps"], r["cause"], extra))
        if needs_model:
            print("每步前向：p50=%s ms  p95=%s ms（%d 帧） mean_conf=%s max_conf=%s" % (
                "%.1f" % r["p50_ms"] if r["p50_ms"] else "n/a",
                "%.1f" % r["p95_ms"] if r["p95_ms"] else "n/a", r["calls"],
                "%.3f" % r["mean_conf"] if r["mean_conf"] else "n/a",
                "%.3f" % r["max_conf"] if r["max_conf"] else "n/a"))
        print("最后一帧：%s" % r["last"])

    if a.json:
        for r in results:
            r.pop("lat", None)
        with open(a.json, "w") as fh:
            json.dump(results, fh, ensure_ascii=False, indent=1)
        print("json: %s" % a.json)


if __name__ == "__main__":
    main()
