# -*- coding: utf-8 -*-
"""审片抽帧：每句旁白“语音刚说完”那一刻的画面，外加可选的句中瞬间，拼成总览图；并报告动画拖过语音的句子。

为什么这样抽：
- 取“语音结束前 0.08 秒”而不是“下一句开始前”。每章最后一句之后紧跟清屏和章节卡，
  按下一句起点抽会抽到空白或章节卡，这一幕就永远没被检查到。
- 只看句末不够。“放进这里？”这类临时标注只在句中存在，句末已经撤掉了，
  所以有临时标注的句子要用 --mid 再抽一帧。

用法：
  python review_sheets.py <项目目录或期数目录> [选项]

  <目录>          视频项目根目录（含 build.py），或某一期的目录（如 episodes/java-static）

选项：
  --video PATH    从哪段视频抽帧。默认：这一期 output/ 里最新的成片；没有就用 build/ 里最新的渲染
  --only a,b,c    只抽这些句子（beat id）
  --mid a,b,c     这些句子额外抽一帧句中画面
  --mid-all       每句都额外抽一帧句中画面
  --mid-frac F    句中画面取语音时长的多少（0-1），默认 0.6
  --full a,b,c    这些句子另外存一张原始分辨率的大图（看细节用）
  --out DIR       输出目录，默认 <期数目录>/build/review
  --cols N        每张总览图几列，默认 2
  --rows N        每张总览图几行，默认 3
  --width W       总览图里单帧的宽度（像素），默认 960
  --no-label      不在画面上写句子标签（给 README 配图时用）
"""
import argparse
import glob
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

DEFAULT_TAIL = 0.45      # Lesson.settle 的默认停留时长，与 kit/toolkit.py 保持一致
END_MARGIN = 0.08        # 句末画面取“语音结束前这么多秒”
OVERRUN_TOL = 0.15       # 动画比“语音 + 停留”长出这么多秒以上才算拖


def find_episode(name):
    """参数可以是项目根目录，也可以直接是期数目录。"""
    name = os.path.abspath(name)
    if os.path.exists(os.path.join(name, "script.py")) and os.path.exists(os.path.join(name, "scene.py")):
        return name
    found = sorted(glob.glob(os.path.join(name, "episodes", "*", "script.py")))
    if len(found) == 1:
        return os.path.dirname(found[0])
    names = ", ".join(os.path.basename(os.path.dirname(f)) for f in found) or "（没有）"
    sys.exit(f"{name} 不是期数目录；请指明是哪一期：{names}")


def find_video(ep, explicit):
    if explicit:
        return os.path.abspath(explicit)
    outs = sorted(glob.glob(os.path.join(ep, "output", "*.mp4")), key=os.path.getmtime)
    if outs:
        return outs[-1]
    found = sorted((p for p in glob.glob(os.path.join(ep, "build", "**", "videos", "**", "*.mp4"), recursive=True)
                    if "partial_movie_files" not in p), key=os.path.getmtime)
    if not found:
        sys.exit("找不到可抽帧的视频：先构建一次，或用 --video 指定")
    return found[-1]


def load_timeline(ep, video):
    # 目录结构：<项目根>/kit/…、<项目根>/episodes/<期名>/…
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ep)), "kit"))
    sys.path.insert(0, ep)
    from assemble import starts_path  # kit 里的轻量模块，不依赖 manim
    import script
    sp = starts_path(ep, video)
    if not os.path.exists(sp):
        sys.exit(f"缺少时间轴 {sp}：这段视频对应的渲染还没做过")
    info = json.load(open(sp, encoding="utf-8"))
    timings = json.load(open(os.path.join(ep, "build", "timings.json"), encoding="utf-8"))
    tails = {b["id"]: (DEFAULT_TAIL if b.get("tail") is None else b["tail"]) for b in script.BEATS}
    return info, timings, tails


def grab(video, t, duration):
    t = max(0.0, min(t, max(duration - 0.05, 0.0)))
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return None
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def video_duration(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def labeled(im, text, width):
    """缩放到指定宽度，并在右下角写标签。标签放右下角：放左上角会盖住页眉，容易看成页眉坏了。"""
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.load_default(size=max(14, width // 46))
    except TypeError:  # 旧版 Pillow 的默认字体不能指定字号
        font = ImageFont.load_default()
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font)
    pad = 4
    bx0, by0 = width - (x1 - x0) - 3 * pad, h - (y1 - y0) - 3 * pad
    d.rectangle([bx0, by0, width, h], fill=(0, 0, 0))
    d.text((bx0 + pad, by0 + pad - y0), text, fill=(255, 235, 140), font=font)
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="视频项目根目录，或某一期的目录")
    ap.add_argument("--video")
    ap.add_argument("--only")
    ap.add_argument("--mid")
    ap.add_argument("--mid-all", action="store_true")
    ap.add_argument("--mid-frac", type=float, default=0.6)
    ap.add_argument("--full")
    ap.add_argument("--out")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--no-label", action="store_true")
    a = ap.parse_args()

    ep = find_episode(a.target)
    video = find_video(ep, a.video)
    info, timings, tails = load_timeline(ep, video)
    starts = info["starts"]
    order = [b for b in starts if timings.get(b)]
    ids = lambda s: {b.strip() for b in s.split(",") if b.strip()} if s else set()
    only, mid, full = ids(a.only), set(ids(a.mid)), ids(a.full)
    if a.mid_all:
        mid |= set(order)
    unknown = (only | mid | full) - set(starts)
    if unknown:
        sys.exit(f"这些 beat id 不存在：{sorted(unknown)}")
    whole = list(order)  # 节奏报告始终按完整时间轴算，不受 --only 影响
    if only:  # --mid / --full 点名的句子也要进来
        order = [b for b in order if b in only or b in mid or b in full]
    duration = video_duration(video) or info["total"]

    out = os.path.abspath(a.out or os.path.join(ep, "build", "review"))
    os.makedirs(out, exist_ok=True)
    for old in glob.glob(os.path.join(out, "sheet_*.png")):
        os.remove(old)
    if full:
        os.makedirs(os.path.join(out, "full"), exist_ok=True)

    shots = []
    for bid in order:
        t0, dur = starts[bid], timings[bid]["dur"]
        end_t = t0 + dur - END_MARGIN
        im = grab(video, end_t, duration)
        if im is not None:
            shots.append((f"{bid}  end  t={end_t:6.2f}s", im))
        if bid in mid:
            mid_t = t0 + dur * a.mid_frac
            im = grab(video, mid_t, duration)
            if im is not None:
                shots.append((f"{bid}  mid  t={mid_t:6.2f}s", im))
        if bid in full:
            im = grab(video, end_t, duration)
            if im is not None:
                im.save(os.path.join(out, "full", f"{bid}.png"))
    # 全片的最后一帧：片尾大标题是在最后一句说完之后才写完的，只看“句末”会看到写了一半的标题
    im = grab(video, duration - 0.12, duration)
    if im is not None:
        shots.append((f"final  t={max(duration - 0.12, 0):6.2f}s", im))

    per = max(1, a.cols * a.rows)
    width = a.width
    tile_h = round(width * 9 / 16)
    gap = 6
    for k in range(0, len(shots), per):
        chunk = shots[k:k + per]
        rows = (len(chunk) + a.cols - 1) // a.cols
        sheet = Image.new("RGB", (a.cols * width + (a.cols + 1) * gap, rows * tile_h + (rows + 1) * gap), (24, 24, 24))
        for j, (text, im) in enumerate(chunk):
            r, c = divmod(j, a.cols)
            sheet.paste(labeled(im, "" if a.no_label else text, width), (gap + c * (width + gap), gap + r * (tile_h + gap)))
        path = os.path.join(out, f"sheet_{k // per + 1:02d}.png")
        sheet.save(path)
        print(f"  {path}")

    # ── 节奏报告：动画有没有拖过语音 ──
    print(f"\n审片图 {len(shots)} 帧 -> {out}")
    print(f"视频：{video}  ({duration:.1f}s)")
    if whole:
        speech = sum(timings[b]["dur"] for b in whole)
        print(f"语音占全片 {100 * speech / duration:.0f}%（{speech:.0f}s / {duration:.0f}s）")
    over = []
    for cur, nxt in zip(whole, whole[1:]):
        if cur[0] != nxt[0]:
            continue  # 章节之间是章节卡（这句说完就收字幕），不算拖
        slack = starts[nxt] - starts[cur] - timings[cur]["dur"] - tails.get(cur, DEFAULT_TAIL)
        if slack > OVERRUN_TOL and cur in order:
            over.append((cur, slack))
    if over:
        print("动画拖过语音（下一句的字幕会先于声音出现）：")
        for cur, slack in over:
            print(f"  {cur:8s} +{slack:.2f}s   -> 压缩这句里的动画，或给它加 tail")
    else:
        print("节奏：没有句子拖过语音")
    print("\n看图顺序：① 四条边、页眉、字幕带  ② 箭头两端与中段  ③ 框选/高亮与相邻行")
    print("          ④ 标注与被标注物的间距  ⑤ 相邻两帧里同一元素的位置是否连续")


if __name__ == "__main__":
    main()
