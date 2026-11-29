"""Prompts and task loading. These strings are exactly what every model saw in the published runs."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TASK_FILES = ["tasks/core.yaml", "tasks/vvb_adapted.yaml"]

SYSTEM = """你是代码动画导演。用户给你一个 10 秒以内的短视频题目，你只输出一个完整的单文件 HTML，它会被无头 Chromium 逐帧截图编码成 MP4。

硬性约定（违反任意一条视为失败）：
1. 画布固定 1080×1440（竖屏 3:4），body 无边距、无滚动条，画面铺满视口。
2. 画面必须是时间 t（秒）的纯函数：暴露 `window.seek = async (t) => {...}`，调用后画面精确停在 t 时刻；
   不得依赖 Date.now()、performance.now()、未固定种子的 Math.random() 或自行运行的 requestAnimationFrame 循环。
   需要物理仿真时，用固定步长从 0 积分到 t（可缓存），保证同一 t 永远得到同一帧。
3. 设置 `window.DUR = <题目给的秒数>`；所有资源和字体就绪后设置 `window.READY = true`。
4. 只允许从 https://cdn.jsdelivr.net/npm/ 加载固定版本的库，其余全部内联；不得加载图片、视频、音频。
   three.js 只有 ES module 版本，必须这样引入（可按需加 addons）：
   <script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
   <script type="module">import * as THREE from 'three'; ...</script>
   GSAP 用 https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js（时间线设 paused，在 seek 里 tl.seek(t)）。
5. 版式：左上角一行小字「<编号> — 测试 · <类别>」，下面中文大标题，标题下一行副标题，副标题里最关键的词用红色强调。
6. 不要音频。

只输出 HTML 本身，放在一个 ```html 代码块里，代码块外不要写任何文字。"""

AGENT_RULES = """

你现在处在一个「写 → 看 → 改」的循环里。每一轮你会收到：题面、你上一版的完整代码、按同一个渲染器截下的关键帧拼图
（按时间从左到右、从上到下排列）和自动检查结果。请对照题面的「必须做到」逐条检查画面，修掉错误、补上缺的东西、提升画面质量。

回复格式（二选一）：
A. 第一行写「改动：<一句话说明这轮改了什么>」，然后给出修改后的**完整** HTML（放在 ```html 代码块里）。
B. 如果你确认可以交付：先逐条写出每个「必须做到」在哪一帧、以什么画面满足（看不到截图的就依据检查结果说明），
   确认画面没有遮挡、裁切、穿模、空白等问题，最后单独一行写 DONE。不要附代码。"""

AXIS_NAME = {"A": "结构图解", "B": "数学概念", "C": "物理仿真", "D": "光学渲染",
             "E": "三维机械", "F": "三维场景", "G": "群体与粒子", "H": "排版与角色"}


def load_tasks(files=None) -> list[tuple[int, dict]]:
    """Return [(number, task)], numbered 1..N in id order (the number appears in the prompt)."""
    tasks = []
    for f in files or TASK_FILES:
        p = ROOT / f
        if p.exists():
            tasks += yaml.safe_load(p.read_text())["tasks"]
    tasks.sort(key=lambda t: t["id"])
    return list(enumerate(tasks, 1))


def user_prompt(i: int, t: dict) -> str:
    return (f"编号：{i:02d}\n类别：{AXIS_NAME[t['axis']]}\n标题：{t['title']}\n副标题：{t['subtitle']}\n"
            f"时长：{t['dur']} 秒\n画面要求：{t['prompt']}\n\n必须做到：\n" + "\n".join(f"- {c}" for c in t["checks"]))


def extract_html(text: str) -> str | None:
    m = re.findall(r"```html\s*(.*?)```", text, re.S | re.I)
    if m:
        return max(m, key=len).strip()
    m = re.search(r"(<!doctype html.*</html>)", text, re.S | re.I)
    return m.group(1) if m else None
