# Code2Video Bench

**大模型能不能靠写代码做出一条 10 秒的讲解动画？看完自己做的画面，它会不会改？**

[English](README.md) · 中文 · **[在线看全部视频 →](https://managerzhang10.github.io/code2video-bench/)** · [方法说明](docs/method.md)

24 道题，每题要一个 ≤10 秒、1080×1440 的单镜头，讲清一个概念。模型只交一个 HTML 文件，画面必须是时间的纯函数
（`window.seek(t)`），所有答案用同一个无头 Chromium 渲染器逐帧录成 MP4，所以同一道题、不同模型的视频可以直接对比。
同一批题分两档：

- **一次性生成**：只调用一次，不给工具、不给反馈。
- **Agentic**：写 → 看 → 改。每版渲染出 6 帧拼图，连同页面报错发回给模型，它要么改代码，要么逐条写明每个必须项在哪一帧满足后交付。每题最多 8 轮、15 分钟。

## 题目

| # | 题目 | 视频要讲清什么 | 七个模型的 Agentic 最终版 |
|---|---|---|---|
| | **结构图解** | | |
| 01 | **自注意力**<br>每个词都在看别的词 ᴺᶜ | 「it」向句中每个词发出 Query，连线粗细表示注意力，「animal」最强，Value 按权重汇回「it」。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#A1_self_attention"><img src="docs/strips/A1_self_attention.gif" width="420"></a> |
| 02 | **哈希链**<br>改一个字，后面全部失效 ᴺᶜ | 5 个区块连成链，第 2 块改一个字，哈希失效的红色逐块传到最后。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#A2_hash_chain"><img src="docs/strips/A2_hash_chain.gif" width="420"></a> |
| 03 | **二分查找**<br>每一步砍掉一半 ᴺᶜ | 16 个有序数字配 lo / mid / hi 指针，每步灰掉一半，4 步内找到 47。 9s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#A3_binary_search"><img src="docs/strips/A3_binary_search.gif" width="420"></a> |
| | **数学概念** | | |
| 04 | **傅里叶级数**<br>圆越多，画得越像 | 首尾相接的旋转圆依次用 2、16、128 个画猫的轮廓。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#B1_fourier_cat"><img src="docs/strips/B1_fourier_cat.gif" width="420"></a> |
| 05 | **莫比乌斯带**<br>只有一个面，走两圈才回到原处 | 发光小点沿旋转的莫比乌斯带前进，走两圈才回到起点。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#B2_mobius"><img src="docs/strips/B2_mobius.gif" width="420"></a> |
| 06 | **正方体的截面**<br>一刀切下去，最多是六边形 ᴺᶜ | 平面沿正方体对角线平移，截面从三角形变成正六边形再变回三角形。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#B3_cube_section"><img src="docs/strips/B3_cube_section.gif" width="420"></a> |
| | **物理仿真** | | |
| 07 | **混沌双摆**<br>起点只差 0.34°，轨迹很快分开 | 两套初始角度差 0.34° 的双摆，前 3 秒重合，之后分道扬镳（RK4 积分）。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#C1_double_pendulum"><img src="docs/strips/C1_double_pendulum.gif" width="420"></a> |
| 08 | **双波源干涉**<br>峰峰相遇加强，峰谷相遇抵消 | 着色器 3D 水面上两个波源形成稳定的干涉条纹。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#C2_wave_interference"><img src="docs/strips/C2_wave_interference.gif" width="420"></a> |
| 09 | **高尔顿板**<br>一颗颗随机，一堆就是正态 ᴺᶜ | 小球穿过 12 排钉子，落槽堆积成正态曲线。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#C3_galton_board"><img src="docs/strips/C3_galton_board.gif" width="420"></a> |
| | **光学渲染** | | |
| 10 | **棱镜色散**<br>每种颜色偏折不同，白光被拆开 | 白光射入玻璃三棱镜散成光谱，红光偏折最小、紫光最大。 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#D1_prism"><img src="docs/strips/D1_prism.gif" width="420"></a> |
| 11 | **光线追踪**<br>反射、折射与焦散 | 棋盘格上的玻璃球和金属球：反射、倒置折射、焦散和软阴影，镜头环绕。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#D2_raytrace_spheres"><img src="docs/strips/D2_raytrace_spheres.gif" width="420"></a> |
| 12 | **月相**<br>月亮不变，变的是我们看它的角度 | 左边俯视月球绕地球，右边同步显示从地球看到的月相和名称。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#D3_moon_phase"><img src="docs/strips/D3_moon_phase.gif" width="420"></a> |
| | **三维机械** | | |
| 13 | **曲柄连杆**<br>飞轮转一圈，滑块往返一次 | 3D 飞轮经连杆带动滑块往复，连杆不能伸缩、铰点不能脱开。 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#E1_crank_slider"><img src="docs/strips/E1_crank_slider.gif" width="420"></a> |
| 14 | **四冲程**<br>一个活塞，曲轴转两圈 ᴺᶜ | 单缸发动机剖视：进气、压缩、做功、排气，显示 0–720° 曲轴转角。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#E2_four_stroke"><img src="docs/strips/E2_four_stroke.gif" width="420"></a> |
| 15 | **爆炸视图**<br>机械硬盘的每一层 | 3.5 英寸机械硬盘沿竖直方向爆炸成带标注的各层，再合回去。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#E3_hdd_exploded"><img src="docs/strips/E3_hdd_exploded.gif" width="420"></a> |
| | **三维场景** | | |
| 16 | **火山喷发**<br>岩浆、火山灰与烟雾 | 黄昏 3D 火山喷发：受重力的岩浆粒子和被照亮的翻滚烟柱，镜头推近。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#F1_volcano"><img src="docs/strips/F1_volcano.gif" width="420"></a> |
| 17 | **积木倒塌**<br>一颗发光球撞倒整座塔 | 发光球撞上黑白积木塔，刚体物理倒塌，每块都有投影。 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#F2_block_tower"><img src="docs/strips/F2_block_tower.gif" width="420"></a> |
| 18 | **体素小屋**<br>一块一块，搭出一个家 ᴺᶜ | 雪地森林里体素方块逐层搭出八边形小木屋，最后亮起暖灯。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#F3_voxel_cabin"><img src="docs/strips/F3_voxel_cabin.gif" width="420"></a> |
| | **群体与粒子** | | |
| 19 | **鱼群涌现**<br>没有领头鱼，也能一起转向 | 300 条以上的 boids 鱼群绕开礁石再重新聚拢，带水下焦散。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#G1_fish_school"><img src="docs/strips/G1_fish_school.gif" width="420"></a> |
| 20 | **大象牙膏**<br>催化分解，泡沫喷涌 | 催化剂滴入锥形瓶，粉色泡沫喷涌后落下堆积。 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#G2_elephant_toothpaste"><img src="docs/strips/G2_elephant_toothpaste.gif" width="420"></a> |
| 21 | **烟花**<br>升空、炸开、坠落、熄灭 | 天际线上方烟花带尾迹升空，炸成球形、垂柳、环形后熄灭。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#G3_fireworks"><img src="docs/strips/G3_fireworks.gif" width="420"></a> |
| | **排版与角色** | | |
| 22 | **太阳系**<br>1 秒 = 36.5 天 | 八大行星按真实周期比公转，10 秒地球一圈，日期计数 0–365 天。 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H1_solar_system"><img src="docs/strips/H1_solar_system.gif" width="420"></a> |
| 23 | **SIGNAL**<br>故障风片头 | 「SIGNAL」以 RGB 错位故障效果出现，稳定后出现小字并定格。 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H2_kinetic_type"><img src="docs/strips/H2_kinetic_type.gif" width="420"></a> |
| 24 | **像素巫师**<br>蓄力、施法、回收 ᴺᶜ | 像素巫师蓄力、施法击中木桩、收杖待机，边缘不能有抗锯齿。 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H3_pixel_wizard"><img src="docs/strips/H3_pixel_wizard.gif" width="420"></a> |
| 25 | **鹈鹕骑自行车**<br>脚蹬踏板，沿路骑行 | 滨海公路旁带大喉囊的鹈鹕蹬踏板骑完整自行车前行，背景视差滚动。 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H4_pelican_bicycle">查看视频 →</a> |

每条预览从左到右：SenseNova · Qwen3.8-27B（关思考）· DeepSeek V4.1 Flash · GPT-6.2 · GPT-6 Astra · Opus 5.5 · Fable 5.2。灰格表示该模型最终版没能渲染出视频。点预览图打开大图视频。ᴺᶜ 表示改编自 VibeVideoBench，许可证 CC BY-NC-SA 4.0。

## 结果（2026-11-29）

| 模型 | 一次性能播 | Agentic 能播 | 看图后改过代码的题 | 主动说 DONE 交付 |
|---|---|---|---|---|
| SenseNova-6.8-Code2Video | 22 / 24 | 21 / 24 | 19 | 7 |
| Qwen3.8-27B (thinking) | 0 / 24 | — | — | — |
| Qwen3.8-27B (no thinking) | 17 / 24 | 22 / 24 | 24 | 1 |
| DeepSeek V4.1 Flash (1017) | 21 / 24 | 21 / 24 | 19 | 3 |
| GPT-6.2 Sol | 23 / 24 | 24 / 24 | 19 | 24 |
| GPT-6 Astra | 24 / 24 | 24 / 24 | 9 | 24 |
| Claude Opus 5.5 | 24 / 24 | 24 / 24 | 21 | 24 |
| Claude Fable 5.2 | 24 / 24 | 24 / 24 | 17 | 24 |
| Gemini 4 Carbon (Medium) | 16 / 25（9 题超时） | 16 / 25 | 15 | 11 |
| Gemini 4 Neon (Medium) | 25 / 25 | 25 / 25 | 23 | 23 |
| Gemini 4 Hydrogen (Medium) | 25 / 25 | 25 / 25 | 20 | 25 |

"能播"只表示页面跑起来、录出了完整视频，还不是质量分；按每题必须项做 VLM 判分加人工复核是下一步。各家思考档位都用默认设置，每题只跑一次，设置和已知问题见 [docs/method.md](docs/method.md)。

- **看图有用**：Qwen3.8-27B（关思考）看了自己的画面后，能播的题从 17 升到 22。
- **会不会真的检查，差别很大**：Opus 5.5 有 21 题看图后改了代码（挪开挡住标题的机构、修好被裁掉的标签）；GPT-6 Astra 只有 9 题，多数第 2 轮就说可以交付。
- **SenseNova-6.8-Code2Video 和它的底座**：SenseNova 推理约 8 千 token 就开写；底座 Qwen3.8-27B 思考模式要推理 4.5–4.8 万 token 才开始写代码，3.2 万上限内写不出来，放到 8.2 万时单卡每题约 20 分钟；关掉思考 90 秒左右写完。

## 怎么跑

见英文 README 的 [Run it](README.md#run-it)。加自己的模型改 `bench/models.yaml`，测自己的提示词就照 `tasks/` 里的格式写 YAML。

## 致谢与许可

代码 MIT。题目许可见 [tasks/LICENSE.md](tasks/LICENSE.md)：其中 8 题改编自 [VibeVideoBench](https://github.com/vibevideobench/VibeVideoBench)，沿用 CC BY-NC-SA 4.0；
部分题目的灵感来自小红书上 SenseNova Code2Video 的实测帖、B 站 karminski 的模型横评和 [KCORES LLM Arena](https://github.com/KCORES/kcores-llm-arena)。渲染器改自 SenseNova `code-video` skill 的录制脚本。
