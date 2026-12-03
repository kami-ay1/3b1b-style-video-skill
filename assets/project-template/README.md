# {{PROJECT}}

用 [3b1b-style-video-skill](https://github.com/kami-ay1/3b1b-style-video-skill) 制作的 3Blue1Brown 风格中文讲解视频：
Manim 逐帧动画 + TTS 旁白逐词同步 + 单行字幕。

| 期数 | 标题 | 成片 |
|---|---|---|
| `episodes/<期名>` | （待填） | `episodes/<期名>/output/` |

## 构建

在项目根目录执行，`python` 用虚拟环境里的（Windows：`.venv/Scripts/python.exe`，macOS / Linux：`.venv/bin/python`）。

```bash
python build.py episodes/<期名>                         # 1080p30 成片 + SRT
python build.py episodes/<期名> --preview 1 --stop a2   # 只看第 1 章停在 a2 这句的静帧
python build.py episodes/<期名> --quality l --fps 10 --audit --no-music   # 低清审片 + 版式自检
```

第一次构建会联网合成旁白（edge-tts），之后按句缓存。

## 目录

```
build.py        一键构建：旁白 → 渲染 → 配乐 → 合成 → 校验
kit/            动画工具库、旁白合成、配乐、合成、校验
episodes/<期名>/  script.py（讲解稿）· scene.py（动画）· audio/（旁白缓存）· output/（成片）
```

流水线代码来自 skill 的 `runtime/`；更新它：`python <skill>/scripts/init_project.py <本项目> --sync`。
