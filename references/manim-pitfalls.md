# Manim 0.19 的坑（按症状查）

流水线锁定 `manim==0.19.0`（Cairo 渲染器）。下面每一条都是实际踩过的，按“你看到什么”排序。

## 先讲最深的一个：场景会拆散父组

**症状**：给某个组的部分子对象临时包一个 `VGroup` 做动画，动画播完后父组“不见了”——被包住的那几个字形不显示，或者父组里的其它部分变成了各自独立的散件，之后再对父组整体变暗、淡出时它们不跟着动。

**原因**：Manim 的 `Scene.add` 和 `Scene.remove` 不只是增删列表项。它们会检查场景顶层的每个组：只要这个组的子对象（任意层级）和本次要增删的对象有交集，就把这个组**拆散**，用它的子对象原地替换它（源码在 `Scene.get_restructured_mobject_list`）。每个动画开始时，Manim 都会把动画的对象加进场景，所以下面这段代码一开始播放，`line` 就被拆散了：

```python
line = cb.line(1)                      # 顶层的一整行代码
token = VGroup(*cb.glyphs(1, 4, 10))   # 临时包起其中几个字形
self.play(Write(token))                # 播放的瞬间：line 从顶层消失，其余字形散落成顶层对象
self.mobjects = [m for m in self.mobjects if m is not token]   # 再把包装摘掉 → static 没人画了
```

**处理**：动画播完后调用 `self.reseat(line)`。它把这一组的散件和包装一起清出顶层，再把整组挂回最上层。`insert_token` 内部已经这么做了；自己写类似动画时照做：

```python
self.play(Write(token))
self.reseat(line)
```

顺带的推论：

- `self.add(x)` / `self.remove(x)` 同样会触发拆组。想绕开时直接操作 `self.mobjects`（`reseat` 里就是这么做的）。
- `Indicate(cb.glyphs(...))` 这类“包装子对象做强调”也会留一个包装在顶层。它和原字形指向同一批对象，视觉上没问题；但如果之后又把它从顶层摘掉，一定要 `reseat` 父组。
- 给顶层组的**直接**子对象做 `.animate`（比如 `cb.line(1).animate`）不会拆组，只要它本身已经在顶层。

## 按症状查

| 症状 | 原因 | 处理 |
|---|---|---|
| `FadeOut` 了一个子对象，整个父组从画面上消失 | `FadeOut` 结束时把自己从场景里移除，而且是按“家族”移除的 | 子对象不要 `FadeOut`：`r.animate.set_opacity(0)`，再从父组里摘掉（`hide_hl` 就是这么做的）；或者 `FadeOut` 整个父组 |
| `Write` 之后字形是透明的 | `Write` 以动画**开始时**的状态为终点，开始前把不透明度设成 0 了 | 播放前先 `mob.set_opacity(1.0)` |
| `FadeIn` 结束后元素看不见 | `FadeIn` 是插值到“当前状态”，构造时元素就是透明的 | 先把元素摆到最终外观，再 `FadeIn` |
| `wait()` 期间 updater 不运行，字幕不切换 | Manim 只把**带 `dt` 参数**的 updater 当作随时间更新的，否则 wait 时直接复制静止帧 | updater 签名写成 `def tick(m, dt)` |
| updater 里读到的时间总比画面早一帧 | `renderer.time` 是“已写入的帧数 / 帧率” | 用 `self.frame_time()`，它补上了一帧 |
| 元素换掉之后旧的那个还画在原地 | 动画开始时 Manim 把被动画的对象记进了“本帧要画的列表”，换下来后还会画一帧 | 换下来的旧对象立刻 `set_opacity(0)` |
| 箭头是弧线的，但没有箭头尖 | `Arrow(path_arc=…)` 在这个版本有问题 | 用 `CurvedArrow(start, end, angle=…, tip_length=…)`。`kit` 的 `arrow(..., arc=…)` 已经封装好 |
| 给 `Line` 加箭头尖，颜色不对 | `add_tip()` 不接受 `color` 参数 | 直接用 `kit` 的 `arrow()` |
| `.top()` / `.bottom()` 报 `AttributeError` | 这个版本只有 `get_top()` / `get_bottom()` | 改用 `get_*` |
| `become()` 之后自定义属性丢了 | `become` 只拷贝点和样式 | 需要的属性手动拷：`old.plain = new.plain` |
| 中文字符在代码里显示成方块 | Consolas 没有中文字形 | `<c>` 里只放 ASCII；中文用 `<h>`。`java_markup` 对注释里的中文已自动切换字体 |
| 画面里同一个字出现了重影，位置略偏 | 同一个字形被两个顶层对象各画了一次，而其中一个被动过 | 检查有没有“包装子对象”留在顶层（见上一节），`reseat` 父组 |
| 想让场景在预览时提前结束 | 需要 Manim 内部的异常类 | `from manim.scene.scene import EndSceneEarlyException`，`raise` 它即可。`build.py --preview --stop` 用的就是这个 |
| `TransformMatchingGlyphs` 不存在 | 这个版本没有 | 用 `Transform`，或旧淡入新淡出 |
| 渲染很慢 | 默认会做动画缓存，对一次性的成片没有好处 | 加 `--disable_caching`（`build.py` 已经加了），大约快一倍 |
| 项目根目录多出一个 `media/` 目录 | 直接运行 `manim` 时没指定输出目录 | 加 `--media_dir episodes/<期名>/build/media`；已经出现的删掉 |
| 只想渲染某几个动画 | `-n` 接的是**动画编号**，不是章节号 | 用 `build.py --preview <章序号> --stop <beat>` |
| `Text(..., font="…")` 显示成默认字体 | 字体家族名 Pango 不认识 | 用 `manimpango.register_font(路径)` 注册后再用家族名；`check_env.py` 会查 |
| 用 `-s` 出静帧，画面和真实渲染不一样 | 静帧模式跳过所有动画，直接落到每个 `play` 的结束状态；句中的临时画面看不到 | 静帧只用来看“一句结束时”的版式；句中画面用低清视频抽帧 |
| `--preview 2` 渲染的不是第 2 章 | 这个数字是 `parts` 列表的下标，片头占 0 | 第 N 章传 N |
| 预览静帧里刚插入的关键字没显示 | 见上一节“场景会拆散父组” | `reseat`（`insert_token` 已内置） |

## 版本说明

这些行为都对应 Manim **0.19.0**。换一个版本后，上表不一定还成立，也可能有新的坑。`check_env.py` 发现版本不是 0.19 时会提醒。升级前先把示例那一期完整渲染一遍，和旧成片逐帧对比。
