# -*- coding: utf-8 -*-
"""《{{TITLE}}》动画场景。

构建整期：python build.py episodes/{{SLUG}}
预览静帧：python build.py episodes/{{SLUG}} --preview 1 --stop a2
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # 仓库根目录
for _p in (os.path.join(ROOT, "kit"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from toolkit import *  # noqa: E402,F403

SECTIONS = os.environ.get("SECTIONS")  # 由 build.py --preview 设置：只渲染这些章（从 1 数）


class {{CLASS}}(Lesson):
    def construct(self):
        parts = [self.intro, self.part_demo, self.outro]   # 每一章一个方法，按播放顺序排列
        want = {int(x) for x in SECTIONS.split(",")} if SECTIONS else set(range(len(parts)))
        for i, part in enumerate(parts):
            if i in want:
                part()
        self.finish()   # 必须最后调用：写出各句起点的时间轴 build/beat_starts.json

    # ═══════════════════════════ 片头 ═══════════════════════════
    def intro(self):
        self.wait(0.4)
        self.begin("intro_1")                 # 开始一句旁白：字幕自动出现，上一句在这里被“结清”
        title = serif_text("{{TITLE}}", size=56).move_to([0, 0.7, 0])
        rule = Line([-4.2, -0.1, 0], [4.2, -0.1, 0], stroke_width=1.6,
                    stroke_color=C_STATIC, stroke_opacity=0.6)
        self.play(Write(title), run_time=1.4)
        self.play(GrowFromCenter(rule), pulse(rule, color=C_STATIC_HI, width=5.0, run_time=0.6),
                  run_time=0.6)

    # ═══════════════════════════ ① 示例章节 ═══════════════════════════
    # 最长的一行决定代码块的宽度；先只显示 [0, 1, 6] 三行，块是窄的
    CODE = ("class Counter {\n"
            "    int count = 0;\n"
            "\n"
            "    public void increment() {\n"
            "        count++;\n"
            "    }\n"
            "}")

    def part_demo(self):
        g = self.section(1, "示例章节", "一句话说明这一章回答什么问题")
        self.shrink_header(g)                  # 章节标题缩到左上角当页眉

        cb = CodeBlock(self.CODE, font_size=26, show=[0, 1, 6])
        put_ul(cb, -6.85, 3.05)                # 内容区：x ∈ [-6.85, 6.85]，y ∈ [-2.75, 3.15]
        box = ClassBox(fields={"count": 0}, w=4.5).move_to([4.6, 2.3, 0])

        self.begin("a1")
        self.code_in(cb, run_time=1.2)
        self.cue("count")                      # 等旁白读到 count 再高亮
        hl = cb.hl(1, *cb.find(1, "count = 0"), color=C_TYPE)
        self.show_hl(hl)
        lab = cn_text("实例字段", size=24, color=C_TYPE)
        lab.move_to([cb.get_right()[0] + 0.3 + lab.width / 2, cb.line_center(1), 0])
        self.play(FadeIn(lab, shift=LEFT * 0.1), run_time=0.4)

        self.begin("a2")
        self.play(FadeOut(lab), run_time=0.4)  # 代码块马上要变宽：先撤掉右边的标注
        self.cue("static")
        # 高亮框是按插入前的列位置画的，插入之后会错位：先撤掉，插入后按新内容重画
        self.hide_hl(cb, hl, run_time=0.3)
        # 第 1 行改成 text；[4, 10) 是新插入的列。插入点之后的字符先右移让位，再像手写一样写出 static
        self.insert_token(cb, 1, "    static int count = 0;", 4, 10)
        hl = cb.hl(1, *cb.find(1, "static"), color=C_STATIC, opacity=0.22)
        self.show_hl(hl, run_time=0.3)
        self.cue("类")
        # 箭头从代码块右边线出发、停在类框左边线：两端都在框外，中段不穿过任何东西
        p0 = [cb.get_right()[0] + 0.08, cb.line_center(1), 0]
        p1 = edge_point(box, p0, pad=0.08)
        a = arrow(p0, p1, color=C_STATIC, buff=0.0)
        self.play(FadeIn(box, shift=LEFT * 0.15), run_time=0.8)
        self.play(Create(a), run_time=0.6)
        self.play(pulse(a, color=C_STATIC_HI, width=5.5, run_time=0.6),
                  Indicate(box.value_mob("count"), color=C_STATIC, scale_factor=1.4), run_time=0.7)

        self.begin("a3")
        self.play(FadeOut(a), run_time=0.4)   # 演完的箭头撤掉
        self.dim(cb, opacity=0.3)             # 讲结论时，前面的图退为背景
        self.dim(box, opacity=0.3)
        self.cue("属于")
        key = serif_text("属于类，不属于某个对象", size=44, color=C_STATIC).move_to([0, -1.25, 0])
        self.play(Write(key), run_time=1.2)
        under = Line([-2.6, -1.85, 0], [2.6, -1.85, 0], stroke_width=1.6, stroke_color=C_STATIC,
                     stroke_opacity=0.55)
        self.play(GrowFromCenter(under), pulse(under, color=C_STATIC_HI, width=5.0, run_time=0.6),
                  run_time=0.6)

    # ═══════════════════════════ 片尾 ═══════════════════════════
    def outro(self):
        self.begin("z1", tail=4.5)             # 最后一句不显示字幕；tail 让片尾停留几秒
        self.wipe(run_time=0.7)
        t = serif_text("感谢观看", size=64).move_to([0, 0.5, 0])
        end_rule = Line([-2.2, -0.35, 0], [2.2, -0.35, 0], stroke_width=1.8, stroke_color=C_STATIC,
                        stroke_opacity=0.65)
        self.play(Write(t), run_time=1.2)
        self.play(GrowFromCenter(end_rule), pulse(end_rule, color=C_STATIC_HI, width=5.0, run_time=0.6),
                  run_time=0.6)
