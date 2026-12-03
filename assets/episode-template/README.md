# {{TITLE}}

> 一句话说明这期讲什么、给谁看。

- 成片：`output/{{CLASS}}_1080p30.mp4`（构建后生成，附同名 `.srt`）
- 讲解稿：[`script.py`](script.py)（一句一个 `B(...)`）· 动画：[`scene.py`](scene.py)（一章一个方法）

## 构建

在仓库根目录：

```bash
python build.py episodes/{{SLUG}}                         # 1080p30 成片
python build.py episodes/{{SLUG}} --preview 1 --stop a2   # 只看第 1 章停在 a2 这句的静帧
python build.py episodes/{{SLUG}} --quality l --fps 10 --audit --no-music   # 低清审片 + 版式自检
```

## 章节

| # | 章节 | 讲什么 |
|---|---|---|
| 1 | 示例章节 | （待填） |
