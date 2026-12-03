# -*- coding: utf-8 -*-
"""《{{TITLE}}》讲解稿：按“一句话 = 一个 beat”拆分。

sub  : 字幕文本（`` ` `` 包裹的是代码片段，字幕里用等宽字体显示）
say  : 实际朗读的文本；不写则默认去掉反引号后朗读 sub。
       代码里的 `.` `++` `c1` 等朗读时容易走样，所以这些地方单独给出 say。
id   : 这一句的标识。首字母 = 章节归属（同一章的句子首字母必须相同），动画里用 id 对位。
tail : 这一句说完后额外停留的秒数（可选，默认 0.45）。

写法要点：
- 一句 15–35 个汉字（约 3.5–8 秒），一句对应画面上的一个变化。
- 字幕是单行的：超过 24 个汉字宽会自动在标点处拆开，依次显示；想自己控制断点就用 \n。
- 字幕每行末尾的标点会自动去掉。
- 全片最后一句不显示字幕（画面上写片尾大标题）。
"""


def B(bid, sub, say=None, tail=None):
    if say is None:
        say = sub.replace("`", "").replace("\n", " ")
    return {"id": bid, "sub": sub, "say": say, "tail": tail}


VOICE = "zh-CN-YunxiNeural"   # 音色（edge-tts 的中文名）。换音色会重新合成全部旁白
RATE = "-10%"                 # 语速：负数更慢

BEATS = [
    # ───────────── 片头（id 以 i 开头） ─────────────
    B("intro_1", "这一期我们聊聊{{TITLE}}。", tail=1.2),

    # ───────────── ① 示例章节（id 以 a 开头） ─────────────
    # 把下面的句子换成你的讲解稿；每一章换一个新的首字母（b、c、d……）
    B("a1", "先看一个普通的类 `Counter`：\n它有一个实例字段 `count`，初始值是 0。",
      "先看一个普通的类 Counter，它有一个实例字段 count，初始值是零。"),
    B("a2", "加上 `static` 之后，这个字段就属于类本身，\n所有对象共用同一份。"),
    B("a3", "记住：`static` 修饰的东西属于类，\n不属于某个对象。"),

    # ───────────── 片尾（id 以 z 开头；最后一句不显示字幕） ─────────────
    B("z1", "感谢观看。", tail=4.5),
]

BEAT_ORDER = [b["id"] for b in BEATS]

# ───────────────────────── 单行字幕 ─────────────────────────
MAX_EM = 24          # 每行最多 24 个汉字宽度（英文/数字算半个）
PUNCT = "，。；：、？！,;:"


def em_width(s):
    s = s.replace("`", "")
    return sum(1.0 if ord(ch) > 0x2E7F else 0.5 for ch in s if not ch.isspace())


def split_line(line, limit=MAX_EM):
    """一行太长就在最接近中点的标点处拆开（标点留在前半句末尾）。"""
    line = line.strip()
    if em_width(line) <= limit:
        return [line]
    n = len(line)
    cuts = [i + 1 for i, ch in enumerate(line) if ch in PUNCT and 0 < i < n - 1]
    if not cuts:
        cuts = [i + 1 for i, ch in enumerate(line) if ch == " " and 0 < i < n - 1]
    if not cuts:
        cuts = [n // 2]
    inside_code = lambda i: line.count("`", 0, i) % 2 == 1  # 不在代码片段中间切
    cuts = [i for i in cuts if not inside_code(i)] or cuts
    best = min(cuts, key=lambda i: abs(em_width(line[:i]) - em_width(line) / 2))
    return split_line(line[:best], limit) + split_line(line[best:], limit)


TRAIL_PUNCT = "，。；：、？！,.;:?!"  # 视频字幕去掉每行末尾标点，保留句中停顿标点

for _b in BEATS:
    _b["units"] = [u.rstrip(TRAIL_PUNCT) for line in _b["sub"].split("\n") for u in split_line(line)]


def group_of(bid):
    """章节归属：id 的首字母（i 片头 / a 第一章 / b 第二章 …… / z 片尾）。"""
    return bid[0]


def next_beat(bid):
    i = BEAT_ORDER.index(bid)
    return BEAT_ORDER[i + 1] if i + 1 < len(BEAT_ORDER) else None
