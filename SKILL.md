---
name: 3b1b-style-video
description: 制作 3Blue1Brown 风格的中文讲解视频（Manim 逐帧动画 + TTS 旁白逐词同步 + 单行字幕 + 配乐 + SRT），自带完整流水线，也能给已有视频审片、改版、补章节。用户提到 3blue1brown / 3b1b 风格、黑板动画讲解、manim 科普或教学视频、“把某个概念做成动画视频讲清楚”，或者要修改、审片、重新渲染用本 skill 做的某一期时使用——即使没说“3blue1brown”也可以用。
---

# 3Blue1Brown 风格讲解视频

本 skill 自带一整套流水线，做出过一部 6 分 50 秒的成片（`examples/java-static/`）。

**先建立一个核心认知：这是“旁白驱动”的动画，不是“先做动画再配音”。**

1. 先定稿讲解稿（一句一句写）。
2. 合成 TTS，拿到每个词的时间戳。
3. 动画用 `cue("某个词")` 等旁白读到那个词时才动；一句一句地演。
4. 字幕按语音时间切换，SRT 同源导出。

所以节奏全部来自 `build/timings.json`。讲解稿一改，就要重新合成旁白，并对位检查受影响的句子。

## 0. 准备：拿到一个能跑的视频项目

流水线代码在本 skill 的 `runtime/` 里，每个视频项目拿一份副本。下文用 `$SKILL` 表示本 skill 所在目录，`<项目>` 表示视频项目根目录，`python` 表示项目虚拟环境里的解释器。

**用户已经有视频项目**（目录里有 `build.py` 和 `episodes/`）→ 直接在里面工作。流水线代码落后时更新它：

```bash
python "$SKILL/scripts/init_project.py" <项目> --sync
```

**还没有项目** → 新建。默认建在当前工作目录下的 `3b1b-videos/`，用户指定了位置就用用户的：

```bash
python "$SKILL/scripts/init_project.py" 3b1b-videos
```

然后是三步：

1. **装依赖要先问用户。** 建虚拟环境要联网下载（manim、ffmpeg 绑定等几百 MB），属于安装软件，得到同意再做：
   ```bash
   cd 3b1b-videos && python -m venv .venv
   .venv/Scripts/pip install -r requirements.txt        # macOS / Linux: .venv/bin/pip
   ```
2. **环境自检**（会自动改用项目里的 `.venv`）：
   ```bash
   python "$SKILL/scripts/check_env.py" 3b1b-videos
   ```
   它检查依赖版本、ffmpeg、以及 `kit/toolkit.py` 用到的三种字体（Noto Sans SC、华文中宋、Consolas）。字体缺失会给出替换办法。自检不过不要继续。
3. **新建一期**：
   ```bash
   python "$SKILL/scripts/new_episode.py" 3b1b-videos <期名> --title "<视频标题>"
   ```

通用注意事项：

- 期名用小写字母、数字和连字符（`python-decorators`）。它决定目录名和成片文件名。
- Windows 上路径写正斜杠；解释器是 `.venv/Scripts/python.exe`，macOS / Linux 是 `.venv/bin/python`。
- 1080p 全片渲染超过 10 分钟，放后台跑，不要卡住会话。

## 1. 先判断你在哪一步

| 用户的话 | 去做 |
|---|---|
| “做一期视频讲 X”“用动画教我 X” | §3 完整流程，从讲解稿开始 |
| “这里重叠了 / 位置偏了 / 被挡住”（通常带截图） | 读 `references/review-loop.md`，静帧复现 → 改 → 复审 |
| “字幕改成… / 换个音色 / 语速” | 改 `script.py`，见 `references/narration-and-sync.md` |
| “太赶 / 停顿太久 / 画面没跟上声音” | 看 `review_sheets.py` 的节奏报告，调动画时长或 `tail` |
| “给第 N 期再加一章” | `script.py` 追加该章句子（新首字母），`scene.py` 加一个 `part_xxx` |
| “导出成片 / 推送 GitHub” | §3.5，再更新项目 README、提交 |

## 2. 流水线一览

命令都在 `<项目>` 根目录执行；`$SKILL/scripts/` 下的脚本写完整路径。

| 步骤 | 命令 | 产物 |
|---|---|---|
| 新建一期 | `python "$SKILL/scripts/new_episode.py" <项目> <期名> --title "<标题>"` | `episodes/<期名>/{script.py,scene.py,README.md}` |
| 写讲解稿 | 编辑 `episodes/<期名>/script.py` 的 `BEATS` | — |
| 合成旁白 | `build.py` 自动执行（按句缓存，只合成改动的句子） | `build/timings.json`、`build/audio/*.wav` |
| 静帧预览 | `python build.py episodes/<期名> --preview <章序号> --stop <beat>` | `build/preview/*.png`（几秒一张） |
| 低清全片 + 自检 | `python build.py episodes/<期名> --quality l --fps 10 --audit --no-music` | 自检汇总、低清 mp4 |
| 审片总览图 | `python "$SKILL/scripts/review_sheets.py" episodes/<期名> --mid-all` | `build/review/sheet_*.png` + 节奏报告 |
| 成片 | `python build.py episodes/<期名>`（默认 1080p30） | `output/<类名>_1080p30.mp4` + `.srt` |

## 3. 制作一期：分步

### 3.1 讲解稿（它决定一切）

用 `B(id, sub, say=None, tail=None)` 一句一句写。规则和理由：

- **一句 = 一个 beat = 一屏的一个重点。** 每句 15–35 个汉字，约 3.5–8 秒。长句一律拆开，因为画面要跟着每句话变化。
- **id 的首字母 = 章节。** 同一章所有句子的首字母必须相同（`p1`、`p1b`、`p2`…），片头用 `i`，片尾用 `z`。字幕逻辑靠它判断“这是不是本章最后一句”，错了字幕就会在章节卡上多留一行。
- **`sub` 是字幕，`` ` `` 包住代码片段**（类名、关键字、方法名），字幕里会用等宽字体显示。
- **`say` 是实际朗读的文本。** TTS 读 `c1`、`total++`、`Counter.total` 会走样，所以要写成读得出来的样子：

  ```python
  B("p2", "现在用 `new` 创建三个对象：`c1`、`c2`、`c3`。",
    "现在用 new 创建三个对象：c 一、c 二、c 三。")
  B("s4", "在构造方法里写 `total++`：", "在构造方法里写 total 加加：")
  B("s6", "推荐用类名：`Counter.total`。", "推荐用类名：Counter 点 total。")
  ```

  不写 `say` 就直接读 `sub` 去掉反引号的结果。数字尽量在 `say` 里写成汉字（“零”“二”），读音更稳。
- **`\n` 是手动换字幕行的位置。** 一行超过 24 个汉字宽会自动在标点处拆开，依次显示。自己断句更可控。
- **`tail` 是这句说完后额外停留的秒数**（默认 0.45），留给动画收尾或让观众回味。片尾最后一句给 5–6 秒。

叙事结构照 3b1b 的路数走，详见 `references/style-guide.md`。示例那一期用的是：
片头提问 → ① 用一个具体例子制造问题 → ② 给出机制 → ③ 换一个视角（内存）加深理解 → ④ 规则与“为什么”（反例 + 编译错误）→ ⑤ 联系日常 → ⑥ 常见的坑 → ⑦ 一句话心智模型。

### 3.2 分镜（`scene.py`）

每章一个方法，骨架固定（`new_episode.py` 生成的模板就是可以直接构建的这个骨架）：

```python
class MyEpisode(Lesson):
    def construct(self):
        self.intro()        # parts 的第 0 个
        self.part_one()     # 第 1 章：--preview 1 渲染它
        self.part_two()
        self.outro()
        self.finish()       # 必须最后调用：写出各句起点的时间轴

    def part_one(self):
        g = self.section(1, "章节标题", "一行副标题")
        self.shrink_header(g)                 # 标题缩到左上角当页眉
        cb = CodeBlock(self.CODE, font_size=26)
        put_ul(cb, -6.85, 3.0)

        self.begin("a1")                      # 这句旁白开始
        self.code_in(cb)
        self.cue("count")                     # 等旁白读到 count
        self.show_hl(cb.hl(1, *cb.find(1, "count = 0"), color=C_TYPE))

        self.begin("a2")                      # 上一句在这里被“结清”，然后开始这句
        ...
```

对位规则：

- 一句里的动画写在 `self.begin("id")` 和下一句 `begin` 之间。`begin` 会先把上一句等够时长。
- 用 `self.cue("词")` 等旁白；同一个词出现多次用 `("total", 2)`。`cue` 找不到词时不会报错，只会直接往下走，所以要拿 `timings.json` 里的词核对拼写。
- 动画总时长不要超过这句的“语音时长 + tail”，否则下一句的字幕会先于声音出现。每句的语音时长看 `build.py` 打印的表，或 `review_sheets.py` 的节奏报告。

版式规则（每一轮返工都栽在这里，见 `references/review-loop.md`）：

- 画布 14.22 × 8。**内容区**：x ∈ [−6.85, 6.85]，y ∈ [−2.75, 3.15]。y > 3.3 是页眉，y < −2.8 是字幕带（再往下会被播放器控制条挡住）。
- 元素之间至少留 0.25 的间隙；标注不压任何东西，包括箭头。
- 箭头两端落在框的边线上：起点和终点都用 `edge_point(目标, 另一端)` 取。箭头的中段不能穿过文字或节点；绕不开就改布局，不要硬塞。
- 多条线指向同一个目标时，用一条汇流总线，不要让三四根箭头挤在一个点上。
- 一屏放不下时，先把不再需要的元素淡出，再摆新的。
- 代码高亮只用 `cb.hl()` / `cb.outline()` / `cb.underline()`，它们已经按行高裁好，不会压到相邻行。不要用 `SurroundingRectangle` 去包一行代码。
- 颜色有固定含义，不要随手换：金黄 = 静态 / 当前重点，青绿 = 类 / 类型，湖蓝 = 方法 / 数据，珊瑚红 = 错误，橙 = 警告，绿 = 正确。全表见 `references/style-guide.md`。

写动画时先查 `references/toolkit-api.md`（现成的代码块、对象图、类框、栈帧、面板、流光脉冲），遇到报错或画面诡异再查 `references/manim-pitfalls.md`（按症状查）。

### 3.3 静帧预览（调版式用这个，几秒一张）

```bash
python build.py episodes/<期名> --preview 1 --stop a2
```

渲染第 1 章、停在 `a2` 这句说完时的那一帧，输出到 `episodes/<期名>/build/preview/`。第一次运行会顺便合成旁白（需要联网）。

`--preview` 的数字是 `construct` 里 `parts` 的下标：片头是 0，所以第 N 章就是 N。`--stop` 是句子 id。

### 3.4 低清全片 + 自检 + 审片

```bash
python build.py episodes/<期名> --quality l --fps 10 --audit --no-music   # 约 5 分钟，放后台跑
python "$SKILL/scripts/review_sheets.py" episodes/<期名> --mid-all
```

- `--audit` 让每句结束时打印一行 `[audit] <id>: ok` 或问题清单（出界、侵入字幕区、元素重叠、箭头穿过文字），渲染完汇总成“N 句通过，M 句有问题”。它只看**句末**那一帧，句中的临时问题要靠看图。
- `review_sheets.py` 抽“每句语音刚说完”的画面拼成总览图，并报告动画拖过语音的句子。必须逐张看图，自检通过不代表版式没问题。
- 低清审片会在 `output/` 里留下一个 `_480p10_nomusic.mp4`，看完删掉，不要当成片提交。它的时间轴另存为 `build/beat_starts_480p10.json`，不会影响成片。

完整流程、缺陷类型和修法见 `references/review-loop.md`。

### 3.5 成片

```bash
python build.py episodes/<期名>              # 1080p30，放后台跑
```

结束后会自动校验：每句的语音起点与动画起点偏差、视频时长与时间轴是否一致、字幕是否按时切换。任何一项不过就回去修，不要带病交付。

交付前：

- 更新该期 `README.md`（成片文件名要与 `output/` 里的一致）和项目 README 的期数表。
- `git status` 里不要有 `build/`、`media/` 这类产物（已在 `.gitignore`；单独跑过 manim 会留下 `media/`，删掉）。
- 提交用 Conventional Commits，例如 `feat(episode): 新增 python-decorators 一期`。推送前确认远程仓库是用户的。

## 4. 交付前核对清单

- [ ] 讲解稿每句都对应画面上的一个变化，没有“画面不动、旁白在说”的长段
- [ ] `--audit` 自检全部 `ok`
- [ ] 审片总览图逐张看过：四边、页眉、字幕带、箭头两端和中段、框选与相邻行
- [ ] 每章**最后一句**的画面单独看过（`review_sheets.py` 已覆盖；手工抽帧时容易漏）
- [ ] 有临时标注的句子看过句中画面
- [ ] 字幕：单行、常亮、句末无标点、不被控制条挡住
- [ ] `build.py` 末尾的校验全部通过
- [ ] README 与成片文件名一致

## 5. 参考文件

| 文件 | 什么时候读 |
|---|---|
| `references/style-guide.md` | 动手写分镜之前：配色、字体、构图、动效语言、叙事结构 |
| `references/toolkit-api.md` | 写 `scene.py` 时：`runtime/kit/` 里所有现成组件的参数和用法 |
| `references/narration-and-sync.md` | 写讲解稿、改字幕、调音色语速、排查音画不同步 |
| `references/review-loop.md` | 收到“重叠 / 偏移 / 被挡住”的反馈时 |
| `references/manim-pitfalls.md` | 渲染报错，或画面出现残影、重复、错位时 |

| 脚本 | 作用 |
|---|---|
| `scripts/init_project.py` | 新建视频项目；`--sync` 更新已有项目里的流水线代码 |
| `scripts/check_env.py` | 环境自检（依赖、ffmpeg、字体） |
| `scripts/new_episode.py` | 新建一期（从 `assets/episode-template/` 生成可直接构建的骨架） |
| `scripts/review_sheets.py` | 审片抽帧拼图 + 节奏报告 |

| 目录 | 内容 |
|---|---|
| `runtime/` | 被复制进每个视频项目的流水线代码：`build.py`、`kit/`、`requirements.txt` |
| `assets/episode-template/` | 新一期的 `script.py` / `scene.py` / `README.md` 模板 |
| `examples/java-static/` | 完整范例：48 句、7 章。照着它写最省事（成片在 [视频仓库](https://github.com/kami-ay1/3blue1brown-style-video)） |
