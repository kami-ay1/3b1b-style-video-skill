# `runtime/kit/` API 速查

写 `scene.py` 时查这份。所有东西都在 `from toolkit import *` 之后可用（`scene.py` 模板已经导入了）。
签名以 `runtime/kit/toolkit.py` 为准，这里只列常用的参数。

## 1. 颜色与字体常量

颜色见 `style-guide.md` 的配色表。常用：`TXT` `DIM` `DIM2` `PANEL` `EDGE` `C_STATIC` `C_STATIC_HI` `C_KW` `C_TYPE` `C_FUNC` `C_STR` `C_NUM` `C_THIS` `ERR` `WARN` `OK` `BG` `GRID_COL`；`obj_color("c1")` 取对象色。

字体：`FONT_CN`（Noto Sans SC）、`FONT_SERIF`（华文中宋）、`FONT_CODE`（Consolas）、`FONT_CM` / `FONT_CMB` / `FONT_CMI`（Computer Modern）。

## 2. 文本

```python
rich(text, size=28, color=TXT, font=FONT_CN, weight="NORMAL", line_spacing=-1)  # -> (MarkupText, 纯文本)
code_text(s, size=28, color=C_ID)          # 按 Java 语法着色的单行代码
cn_text(s, size=28, color=TXT)             # 中文正文
serif_text(s, size=48, color=TXT)          # 衬线中文：标题、关键句
cm_text(s, size=48, color=TXT)             # Computer Modern：章节号、数字
char_subs(mob)                             # 纯文本里每个字符对应的字形（空白为 None）
```

`rich` 返回的 MarkupText 上挂了 `.plain`（纯文本）。迷你标记可以嵌套、叠加：

| 标记 | 效果 | 标记 | 效果 |
|---|---|---|---|
| `<c>` | 等宽（代码） | `<y>` | 金黄 `C_STATIC` |
| `<h>` | 中文黑体 | `<r>` | 红 `ERR` |
| `<s>` | 中文衬线 | `<g>` | 绿 `OK` |
| `<m>` `<mb>` `<mi>` | Computer Modern 常规 / 粗 / 斜 | `<t>` | 青绿 `C_TYPE` |
| `<B>` | 粗体 | `<b>` | 湖蓝 `BLUE` |
| | | `<o>` | 橙 `WARN` |
| | | `<n>` | 金橙 `C_NUM` |
| | | `<p>` | 紫 `C_THIS` |
| | | `<w>` | 纯白 |
| | | `<k>` `<d>` | 灰 `DIM` / 暗灰 `DIM2` |

`& < >` 会自动转义；不认识的标记原样输出。**`<c>` 里不要放中文**（Consolas 没有中文字形，会变成方块）。

`java_markup(line)` 把一行 Java 源码转成标记：注释灰、字符串绿、数字金橙、`static` 金黄、`this` 紫、类型（基本类型、`String`、首字母大写的词）青绿、关键字橙、方法名（后面跟 `(` 且前面不是 `new`）湖蓝，其余白。只认 Java；讲别的语言时自己在 `script.py` 里用 `<c>` 标记，或扩展这个函数。

## 3. `CodeBlock`：等宽代码块

```python
cb = CodeBlock(code, font_size=26, pad_x=0.42, pad_y=0.28, blank_ratio=0.8, bg=True, show=None)
```

- `code` 是多行字符串；`show` 是一开始可见的行号（默认全部）。不可见的行不占高度，所以后面可以“逐行长出来”。
- `bg=False` 不画底板（适合贴在别的面板里）。
- 尺寸估算（`font_size=26`）：每列宽 0.199，每行高 0.47，再加内边距。28 列 × 8 行约 6.4 × 4.3。

摆放：`put_ul(cb, x, y)`（左上角）、`put_ur`、`cb.place_ur(x_right, y_top)`（按“全部行都显示时”的宽度算，空块也能用）、`cb.move_to(...)`。

| 方法 | 作用 |
|---|---|
| `cb.line(i)` / `cb.visible_lines()` | 第 i 行的 MarkupText / 当前可见的行 |
| `cb.find(i, needle, occ=1)` | `needle` 在第 i 行的列范围 `[c0, c1)` |
| `cb.glyphs(i, c0, c1)` | 列范围内字形组成的 VGroup（给 `Indicate` 用） |
| `cb.line_center(i)` | 第 i 行的视觉中心高度 |
| `cb.cell_box(i, c0, c1)` | `(x0, x1, yc, h)`，自己画标注时用 |
| `cb.set_show(show)` / `cb.relayout(show)` | 改可见行；`relayout` 返回动画列表（`self.reveal(cb, show)` 会播放它） |
| `cb.hl(i, c0, c1, color, opacity=0.2)` | 行内底色高亮（在文字下面），高度小于行距，不压相邻行 |
| `cb.outline(i, c0, c1, color, buff=0.035, sw=2.3, fill=0.0)` | 描边框，贴合字符高度 |
| `cb.underline(i, c0, c1, color=ERR)` | 下划线（编译错误用） |
| `cb.clear_hl()` | 清掉所有 `hl` |

`c0, c1` 省略时表示整行：`cb.outline(1, color=C_STATIC)`；传 `*cb.find(1, "static")` 表示某个词。

行变长（`insert_token` / `swap_line`）后底板会自动改宽度，块的左上角不动。

## 4. 对象图、类框、栈帧

```python
Obj(name, fields, color=None, w=3.4, fs=24, type_name="Counter", compact=False)
ClassBox(title="Counter", w=4.5, fields=None, inst_methods=(), static_methods=(), fs=24, color=C_STATIC)
Frame(title, w=3.0, color=TXT, fs=22, rows=[(名字, 内容, 是否可见), ...])
```

- `Obj`：对象名 + 右上角小字类型（`type_name=None` 不显示）+ “字段 = 值”行。值用 Computer Modern 粗体。
- `ClassBox`：类名 + “类”徽章，下面依次是“静态字段”“实例方法”“静态方法”三块（只画非空的）。
- `Frame`：方法调用的栈帧示意。`rows` 的内容可以是迷你标记字符串或现成的 mobject；一开始隐藏的行用 `frame.reveal_anim(name)` 亮出来。

`Obj` 和 `ClassBox` 共有：

```python
obj.value_mob("count")                       # 值的 mobject
obj.row_group("count")  /  box.field_row("count")   # 整行
self.val_change(obj, "count", 2, color=C_STATIC)    # 数值变化（自带恢复颜色）
```

## 5. 小部件

| 函数 | 作用 |
|---|---|
| `check(size=0.28, color=OK)` / `cross(size=0.22, color=ERR)` | 对勾 / 叉，中心在原点 |
| `arrow(start, end, color, buff=0.06, sw=3.0, tip=0.22, arc=0.0)` | 箭头。`arc≠0` 是弧线箭头 |
| `edge_point(mob, towards, pad=0.06)` | 从 `mob` 中心朝 `towards` 的射线与 `mob` 外框的交点。**箭头落点用它** |
| `pulse(mob, color=C_STATIC_HI, width=5.5, time_width=0.55, run_time=0.65)` | 3b1b 的流光：沿线段 / 箭头 / 折线点列表跑一道亮光 |
| `glow_rect(mob, color, buff=0.28)` | 外发光描边框（光晕 + 主边框） |
| `dashed_box(w, h, color=DIM)` | 虚线框（“这里将会有…”） |
| `panel(x0, x1, y0, y1, title="", color=DIM, tag="")` | 区域面板，标题下带一条细线；`tag` 是右上角小字 |
| `panel_text(p)` | 面板里除底板以外的部分（标题、角标、细线） |

显示面板时把**底板和标题分开播放**，面板里的内容才不会被版式自检当成重叠：

```python
p = panel(-6.95, -3.90, -0.72, 3.15, "栈 Stack", color=BLUE, tag="局部变量")
self.play(Create(p[0]), FadeIn(panel_text(p), shift=DOWN * 0.1), run_time=0.8)
```
| `badge(text, color, size=22)` | 小圆角标签 |
| `error_panel(lines, fs=24)` | 红色错误提示框（左叉 + 多行文字） |
| `warn_icon(size=0.32)` | 橙色感叹号三角 |
| `put_ul(mob, x, y)` / `put_ur(mob, x, y)` | 左上角 / 右上角对齐到某点 |
| `round_rect(w, h, stroke, sw, fill, fo, radius)` | 圆角矩形 |

## 6. `Lesson`：场景基类

`scene.py` 里的场景类继承它。`setup()` 自动做了：深色画布 + 背景网格、读入 `build/timings.json`、准备字幕容器。

**时间轴**

| 方法 | 作用 |
|---|---|
| `self.begin("id", tail=0.45)` | 开始一句旁白。先把上一句等够时长（并做自检），再记录起点、排好这句的字幕 |
| `self.cue("词")` / `self.cue(("词", 2))` | 等到旁白读到这个词（第 n 次） |
| `self.settle()` | 等当前这句说完并停留够 |
| `self.now()` | 当前时间（秒） |
| `self.finish()` | **`construct` 最后必须调用**：写出各句起点的时间轴 |

**画面管理**

| 方法 | 作用 |
|---|---|
| `self.section(num, title, sub=None)` | 章节卡（编号 + 衬线标题 + 金线 + 副标题），返回一组对象 `g` |
| `self.shrink_header(g)` | 把章节卡缩到左上角当页眉 |
| `self.wipe(*keep, run_time=0.6, keep_header=False)` | 清屏（字幕和背景不受影响），`keep` 里的对象留着 |
| `self.dim(m, opacity=0.18)` / `self.undim(m)` | 变暗 / 恢复 |
| `self.reseat(m)` | 把被 Manim 拆散的组重新整理成一个整体挂在最上层（见 `manim-pitfalls.md`） |

**常用动画**

| 方法 | 作用 |
|---|---|
| `self.code_in(cb, run_time=1.2)` | 底板淡入，各行依次出现 |
| `self.reveal(cb, show)` | 改变可见行（新行淡入，旧行平移） |
| `self.show_hl(*rects)` / `self.hide_hl(cb, *rects)` | 显示 / 撤掉 `hl` 或 `outline` |
| `self.insert_token(cb, i, text, c0, c1)` | 第 i 行改成 `text`，`[c0, c1)` 是新插入的列：后面的字先右移让位，新片段再手写出来 |
| `self.swap_line(cb, i, text)` | 第 i 行整体换成新内容 |
| `self.val_change(obj, key, new)` | 字段值变化 |
| `self.pop(m)` | 从中心长出来 |

**自检**：`self.audit(bid)` 在 `--audit` 时每句结束自动调用，不用手动调。

## 7. 环境变量与产物

| 名字 | 作用 |
|---|---|
| `AUDIT` | 设了就开启版式自检。`build.py --audit` 会设置它 |
| `STOP=<beat id>` | 这句说完后提前结束场景。`build.py --preview --stop` 用它 |
| `SECTIONS=1,2` | 约定由 `scene.py` 读取：只渲染 `parts` 里这些下标的章节 |
| `build/timings.json` | `{id: {dur, words: [[起始, 时长, 词], ...]}}`，旁白合成后生成 |
| `build/beat_starts.json` | 渲染时各句的实际起点、字幕切换表。默认规格 1080p30 用这个名字，其它规格是 `beat_starts_<规格>.json` |
| `build/audio/<id>.wav` | 裁掉首尾静音的每句旁白 |
| `audio/narration/<id>.mp3` + `.json` | TTS 原始输出和逐词时间戳（按句缓存，可入库） |

`script.py` 必须提供：`BEATS`（`B(...)` 列表）、`VOICE`、`RATE`、每个 beat 的 `units`（字幕单元）、`next_beat(id)`、`group_of(id)`。模板里都写好了，通常只需要改 `BEATS`。
