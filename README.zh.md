# Code2Video Bench

**大模型能不能靠写代码做出一条 10 秒的讲解动画？看完自己做的画面，它会不会改？**

[English](README.md) · 中文 · **[在线看全部视频 →](https://managerzhang10.github.io/code2video-bench/)**

![同一道题，七个模型](docs/demo.gif)

每道题要一个 ≤10 秒、1080×1440 的单镜头，讲清一个概念：自注意力、莫比乌斯带、混沌双摆、四冲程发动机、火山喷发、鱼群……
模型只交一个 HTML 文件，画面必须是时间的纯函数（`window.seek(t)`），所有答案用同一个无头 Chromium 渲染器逐帧录成 MP4，
所以同一道题、不同模型的视频可以直接对比。

同一批 24 道题分两档：

- **一次性生成**：只调用一次，不给工具、不给反馈，看模型"闭眼写动画"的能力。
- **Agentic**：写 → 看 → 改。每版渲染出 6 帧拼图连同页面报错发回给模型，它要么改代码，要么逐条写明每个必须项在哪一帧满足后交付。每题最多 8 轮、15 分钟。

## 结果（2026-11-29）

| 模型 | 一次性能播 | Agentic 能播 | 看图后改过代码的题 | 主动说 DONE 交付 |
|---|---|---|---|---|
| SenseNova-6.8-Code2Video | 22 / 24 | 21 / 24 | 19 | 7 |
| Qwen3.8-27B (thinking) | 0 / 24 | — | — | — |
| Qwen3.8-27B (no thinking) | 17 / 24 | 22 / 24 | 24 | 1 |
| DeepSeek V4.1 Flash (1017) | 21 / 24 | 18 / 24 | 16 | 3 |
| GPT-6.2 Sol | 23 / 24 | 24 / 24 | 19 | 24 |
| GPT-6 Astra | 24 / 24 | 24 / 24 | 9 | 24 |
| Claude Opus 5.5 | 24 / 24 | 24 / 24 | 21 | 24 |
| Claude Fable 5.2 | 24 / 24 | 24 / 24 | 17 | 24 |

"能播"只表示页面跑起来、录出了完整视频，不代表画得好；按每题必须项做 VLM 判分加人工复核是下一步。各家思考档位都用默认设置，每题只跑一次。设置和已知问题见 [docs/method.md](docs/method.md)。

目前的观察：

- **看图有用**：Qwen3.8-27B（关思考）看了自己的画面后，能播的题从 17 升到 22。
- **会不会真的检查，差别很大**：Opus 5.5 有 21 题看图后改了代码（挪开挡住标题的机构、修好被裁掉的标签）；GPT-6 Astra 只有 9 题，多数第 2 轮就说可以交付。
- **SenseNova-6.8-Code2Video 和它的底座**：SenseNova 推理约 8 千 token 就开写；底座 Qwen3.8-27B 思考模式要推理 4.5–4.8 万 token 才开始写代码，3.2 万上限内写不出来，放到 8.2 万时单卡每题约 20 分钟；关掉思考 90 秒左右写完。

## 怎么跑

见英文 README 的 [Run it](README.md#run-it)。加自己的模型改 `bench/models.yaml`，加自己的提示词照 `tasks/` 里的格式写 YAML。

## 致谢与许可

代码 MIT。题目许可见 [tasks/LICENSE.md](tasks/LICENSE.md)：其中 8 题改编自 [VibeVideoBench](https://github.com/vibevideobench/VibeVideoBench)，沿用 CC BY-NC-SA 4.0；
部分题目的灵感来自小红书上 SenseNova Code2Video 的实测帖、B 站 karminski 的模型横评和 [KCORES LLM Arena](https://github.com/KCORES/kcores-llm-arena)。渲染器改自 SenseNova `code-video` skill 的录制脚本。
