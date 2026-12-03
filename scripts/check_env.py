# -*- coding: utf-8 -*-
"""环境自检：确认这个视频项目能跑通流水线（依赖、ffmpeg、字体）。

用法（用哪个 Python 都行；不在项目的虚拟环境里时，会自动改用 <项目>/.venv 里的 Python）：
  python check_env.py <项目目录>

全部通过时退出码为 0，否则为 1。
"""
import importlib
import importlib.util
import os
import shutil
import subprocess
import sys

OK, WARN, FAIL = "通过", "注意", "失败"
VERIFIED_MANIM = "0.19"   # 流水线和 references/manim-pitfalls.md 都是在这个版本上验证的
# kit/toolkit.py 默认使用的三种字体，以及缺了之后怎么办
WANT_FONTS = [
    ("Noto Sans SC", "中文正文和字幕", "kit/toolkit.py 的 FONT_CN"),
    ("STZhongsong", "标题和关键句（华文中宋，随 Office 安装）", "kit/toolkit.py 的 FONT_SERIF"),
    ("Consolas", "代码", "kit/toolkit.py 的 FONT_CODE"),
]
# 机器上至少要有其中一种中文字体，否则中文会显示成方块
CJK_FONTS = ("Noto Sans SC", "Microsoft YaHei", "PingFang SC", "Source Han Sans SC", "Noto Sans CJK SC",
             "Hiragino Sans GB", "SimHei", "WenQuanYi Micro Hei")


def venv_python(project):
    for rel in ((".venv", "Scripts", "python.exe"), (".venv", "bin", "python")):
        p = os.path.join(project, *rel)
        if os.path.exists(p):
            return p
    return None


def check_dependency(mod, label):
    if importlib.util.find_spec(mod) is None:
        return FAIL, f"没有安装 {label}：在项目里执行 pip install -r requirements.txt"
    return OK, ""


def check_manim_version():
    v = importlib.import_module("manim").__version__
    if v.split(".")[:2] != VERIFIED_MANIM.split("."):
        return WARN, f"manim {v}；流水线是在 {VERIFIED_MANIM}.x 上验证的，其它版本的行为可能不同"
    return OK, f"manim {v}"


def check_fonts():
    import manimpango
    names = set(manimpango.list_fonts())
    if not any(f in names for f in CJK_FONTS):
        return FAIL, "机器上没有找到任何中文字体，中文会显示成方块。先安装 Noto Sans SC"
    missing = [f"缺 {f}（{why}）—— 换成你有的字体，并修改 {where}" for f, why, where in WANT_FONTS if f not in names]
    if missing:
        return WARN, "；".join(missing)
    return OK, "三种字体都在"


def check_cm_fonts():
    import matplotlib
    d = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
    need = [fn for fn in ("cmr10.ttf", "cmb10.ttf", "cmmi10.ttf", "cmti10.ttf")
            if not os.path.exists(os.path.join(d, fn))]
    if need:
        return WARN, f"matplotlib 自带字体目录里缺 {need}，章节号和数值会退回其它字体"
    return OK, "Computer Modern 可用（章节号、数值）"


def on_path(exe):
    if shutil.which(exe) is None:
        return FAIL, f"PATH 里找不到 {exe}：安装 ffmpeg 并加入 PATH"
    return OK, ""


def main():
    project = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not os.path.exists(os.path.join(project, "build.py")):
        sys.exit(f"{project} 不是视频项目（里面没有 build.py）。先运行 init_project.py。")
    py = venv_python(project)
    in_venv = sys.prefix != sys.base_prefix
    if py and not in_venv:
        sys.exit(subprocess.call([py, os.path.abspath(__file__), project]))  # 自动切到项目的虚拟环境里再检查

    checks = [
        ("Python >= 3.9", lambda: (OK, sys.version.split()[0]) if sys.version_info >= (3, 9)
         else (FAIL, sys.version.split()[0])),
        ("依赖 manim", lambda: check_dependency("manim", "manim")),
        ("依赖 edge-tts", lambda: check_dependency("edge_tts", "edge-tts")),
        ("依赖 numpy", lambda: check_dependency("numpy", "numpy")),
        ("依赖 scipy", lambda: check_dependency("scipy", "scipy")),
        ("依赖 matplotlib", lambda: check_dependency("matplotlib", "matplotlib")),
        ("依赖 Pillow", lambda: check_dependency("PIL", "Pillow")),
        ("manim 版本", check_manim_version),
        ("ffmpeg", lambda: on_path("ffmpeg")),
        ("ffprobe", lambda: on_path("ffprobe")),
        ("字体", check_fonts),
        ("数学字体", check_cm_fonts),
    ]
    print(f"项目：{project}")
    print(f"解释器：{sys.executable}" + ("" if in_venv else "   （警告：当前不在虚拟环境里，也没有 <项目>/.venv）"))
    results = []
    for name, fn in checks:
        try:
            level, msg = fn()
        except Exception as e:  # 任何检查抛异常都算失败，不让自检本身崩掉
            level, msg = FAIL, f"{type(e).__name__}: {e}"
        results.append((level, name))
        print(f"[{level}] {name}" + (f"：{msg}" if msg else ""))

    bad = [name for level, name in results if level == FAIL]
    print()
    if bad:
        sys.exit(f"自检未通过：{'、'.join(bad)}。按上面的提示处理后重新运行。")
    if any(level == WARN for level, _ in results):
        print("自检通过，但有需要注意的地方（见上面标“注意”的行）。")
    print("可以新建一期了。")


if __name__ == "__main__":
    main()
