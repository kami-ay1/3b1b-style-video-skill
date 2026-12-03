# 3b1b-style-video-skill

一个给 AI 编程助手用的 **skill**：把“3Blue1Brown 风格的中文讲解视频”做成一条可重复的流水线。
你写出讲解稿，助手合成旁白、编排 Manim 动画、让画面逐词跟着旁白走，加上单行字幕和配乐，导出成片和 SRT。

![成片画面](docs/preview.jpg)

<p align="center"><sub>用这个 skill 做出的第一期《Java 静态字段与静态方法》中的六个画面</sub></p>

## 它能做出什么

一期 **6 分 50 秒、1080p30** 的成片：48 句旁白、7 章、逐词对齐的动画和字幕。

| 指标 | 实测 |
|---|---|
| 音画同步 | 48 句的语音起点与画面起点偏差 0.10–0.24 秒（句首留白），48/48 检出 |
| 时长 | 视频 410.23 秒，时间轴 410.23 秒 |
| 字幕 | 单行、常亮、句末无标点，语音一结束就切下一句；另导出 SRT |
| 版式 | 全片 48 句自动自检通过（出界 / 侵入字幕区 / 重叠 / 箭头穿字） |

成片在 [kami-ay1/3blue1brown-style-video](https://github.com/kami-ay1/3blue1brown-style-video)。

这不是“AI 文生视频”。每一期的动画都是 Manim 代码，由助手按讲解稿逐句写出来，所以画面精确、可改、可复现。

## 为什么是“旁白驱动”

先写稿，再做动画，最后才合成——顺序反了就对不上。

1. **讲解稿**一句一句写（一句 = 一个镜头）。
2. **TTS 合成**每一句，拿到逐词时间戳。
3. **动画**用 `cue("那个词")` 等旁白读到某个词时才动。
4. **字幕**按语音时间切换，SRT 同源导出。

节奏全部来自 `build/timings.json`。讲稿一改，受影响的句子重新合成，动画自动跟着新的时间走。

## 快速开始

### 用 AI 助手

把仓库克隆到助手读取 skill 的目录（常见的是 `~/.agents/skills/` 或 `~/.claude/skills/`）：

```bash
git clone https://github.com/kami-ay1/3b1b-style-video-skill ~/.agents/skills/3b1b-style-video
```

然后对助手说：

> 用 3b1b 风格做一期视频，讲 Python 装饰器

助手会读 `SKILL.md`，新建一个视频项目、建一期、写讲解稿和动画、低清审片、最后出成片。你需要确认两件事：**项目建在哪**、**是否同意安装依赖**（要联网下载 manim 等几百 MB）。

### 用命令行

```bash
python scripts/init_project.py my-videos              # 新建视频项目（流水线代码复制进去）
cd my-videos
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt          # macOS / Linux: .venv/bin/pip
.venv/Scripts/python.exe ../scripts/check_env.py .     # 依赖、ffmpeg、字体

.venv/Scripts/python.exe ../scripts/new_episode.py . python-decorators --title "Python 装饰器"
# 编辑 episodes/python-decorators/script.py（讲解稿）和 scene.py（动画）

.venv/Scripts/python.exe build.py episodes/python-decorators --preview 1 --stop a1        # 静帧，几秒
.venv/Scripts/python.exe build.py episodes/python-decorators --quality l --fps 10 --audit --no-music   # 低清审片
.venv/Scripts/python.exe ../scripts/review_sheets.py episodes/python-decorators --mid-all   # 审片图 + 节奏报告
.venv/Scripts/python.exe build.py episodes/python-decorators                            # 1080p30 成片
```

## 工作流

| 阶段 | 做什么 | 产物 |
|---|---|---|
| 讲解稿 | 一句 15–35 字，一句对应画面上的一个变化；代码片段用反引号包住；读不准的地方单独写 `say` | `script.py` |
| 旁白 | edge-tts 逐句合成，按句缓存；裁掉首尾静音 | `build/timings.json` |
| 分镜 | 每章一个方法；`begin("id")` 开始一句，`cue("词")` 等旁白；现成的代码块、对象图、类框、栈帧、面板、流光 | `scene.py` |
| 审片 | 静帧看单句；低清全片跑自检；审片图逐张看 | 问题清单 |
| 成片 | 渲染、合成配乐、导出 SRT、校验同步 | `output/*.mp4`、`*.srt` |

每一步的规则和原因都在 skill 里：

| 文档 | 内容 |
|---|---|
| [`SKILL.md`](SKILL.md) | 总入口：判断你在哪一步、每步怎么做、交付前核对清单 |
| [`references/style-guide.md`](references/style-guide.md) | 3b1b 的配色、字体、构图、动效语言、叙事结构 |
| [`references/toolkit-api.md`](references/toolkit-api.md) | `kit/` 里所有组件的参数和用法 |
| [`references/narration-and-sync.md`](references/narration-and-sync.md) | 讲解稿写法、TTS、字幕规则、同步是怎么保证的 |
| [`references/review-loop.md`](references/review-loop.md) | 审片流程、十类版式缺陷和对应修法 |
| [`references/manim-pitfalls.md`](references/manim-pitfalls.md) | Manim 0.19 的坑，按症状查 |

## 风格要点

- **画布**：深墨蓝黑 `#080B10` 加极细网格；内容区 x ∈ [−6.85, 6.85]、y ∈ [−2.75, 3.15]，顶部是页眉，底部留给单行字幕。
- **颜色表达含义**：金黄 `#F4D345` 是当前重点，青绿是类 / 类型，湖蓝是方法 / 数据，珊瑚红是错误。一屏最多三四种前景色。完整色阶见风格指南。
- **字体**：正文和字幕 Noto Sans SC，标题与关键句用衬线的华文中宋，代码 Consolas，数字和章节号用 Computer Modern。
- **动效**：流光脉冲、依次出现、手写出关键字、章节卡缩成页眉。动画跟着旁白走，一屏只演一件事。
- **叙事**：具体问题 → 机制 → 换个视角 → 规则与反例 → 联系日常 → 坑 → 一句话心智模型。

## 目录

```
SKILL.md                 给助手看的入口
references/              五份参考文档
scripts/
  init_project.py        新建视频项目；--sync 更新已有项目的流水线代码
  check_env.py           环境自检
  new_episode.py         新建一期
  review_sheets.py       审片抽帧拼图 + 节奏报告
runtime/                 被复制进每个视频项目的流水线代码
  build.py               一键构建：旁白 → 渲染 → 配乐 → 合成 → 校验
  kit/                   动画工具库、旁白合成、配乐、合成、校验
  requirements.txt
assets/
  episode-template/      新一期的 script.py / scene.py 模板（可直接构建）
  project-template/      视频项目的 README 模板
examples/java-static/    完整范例：48 句、7 章
```

## 已知限制

- **语法着色只认 Java**（`java_markup`）。讲别的语言时代码仍是等宽白字，或自己扩展这个函数。
- **字体依赖**：默认用 Noto Sans SC、华文中宋、Consolas。缺字体时 `check_env.py` 会提示，改 `kit/toolkit.py` 顶部的 `FONT_*` 常量即可。
- **只在 Windows 上验证过**；macOS / Linux 的路径脚本已兼容，但 manim 的系统依赖要自己装。
- **旁白合成需要联网**（edge-tts）。合成结果按句缓存，可以提交进仓库，之后重建不再需要联网。
- **Manim 锁定 0.19.0**。参考文档里的坑都对应这个版本。
- **只做了中文**：音色、字幕断行规则都是针对中文的。
- **渲染要时间**：7 分钟的成片在 1080p30 下约半小时（CPU 渲染）。低清审片约 5 分钟。

## 相关仓库

- [kami-ay1/3blue1brown-style-video](https://github.com/kami-ay1/3blue1brown-style-video)：用这个 skill 做出的第一期成片，含全部旁白缓存。

## 声明

本项目是社区作品，与 3Blue1Brown（Grant Sanderson）没有关联。配色参考其公开的 Manim 配置，字体中 Computer Modern 来自 matplotlib 自带的开源字体。

## License

[MIT](LICENSE)

---

### English

**3b1b-style-video-skill** is a skill for AI coding agents that turns a narrated, 3Blue1Brown-style explainer video into a repeatable pipeline: you write the script as one-line beats, the agent synthesizes narration with edge-tts (word-level timestamps), animates each beat in Manim in sync with the narration, renders single-line subtitles and background music, and exports an MP4 with an SRT file.

- Narration-driven: every animation waits for the spoken word (`cue("word")`), so picture, sound and subtitles never drift apart.
- Self-contained: `runtime/` carries the whole toolkit (`build.py`, `kit/`); `init_project.py` scaffolds a new video project in one command.
- Battle-tested: the included example is a 6 min 50 s, 48-beat episode with a 48/48 automated layout audit and 0.10–0.24 s A/V onset deviation.
- `references/` documents the style (palette, typography, layout, motion, narrative arc), the toolkit API, narration and sync, the review loop, and Manim 0.19 pitfalls.

Currently Chinese-only and verified on Windows with Manim 0.19.0. See `SKILL.md` for the workflow.
