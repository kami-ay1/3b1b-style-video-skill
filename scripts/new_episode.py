# -*- coding: utf-8 -*-
"""在视频项目里新建一期：从 assets/episode-template 生成 episodes/<期名>/{script.py, scene.py, README.md}。

用法：
  python new_episode.py <项目目录> <期名> --title "<视频标题>"

<期名> 用小写字母、数字和连字符（比如 python-decorators），它会成为目录名；
场景类名由它转成驼峰（PythonDecorators），成片文件名也是这个类名。
目录已经存在时不会覆盖，直接退出。
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(os.path.dirname(HERE), "assets", "episode-template")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def class_name(slug):
    return "".join(part[:1].upper() + part[1:] for part in slug.split("-"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", help="视频项目目录（含 build.py）")
    ap.add_argument("slug", help="期名，比如 python-decorators")
    ap.add_argument("--title", help="视频标题；不填就用期名")
    a = ap.parse_args()
    project = os.path.abspath(a.project)
    if not os.path.exists(os.path.join(project, "build.py")):
        sys.exit(f"{project} 不是视频项目（里面没有 build.py）。先运行 init_project.py。")
    if not SLUG_RE.match(a.slug):
        sys.exit(f"期名只能包含小写字母、数字和连字符：{a.slug!r}")
    ep = os.path.join(project, "episodes", a.slug)
    if os.path.exists(ep):
        sys.exit(f"已经存在，不覆盖：{ep}")

    title = a.title or a.slug
    if any(ch in title for ch in '"\\'):
        sys.exit(f"标题里不要有英文双引号或反斜杠（它会写进 script.py / scene.py 的字符串）：{title!r}")
    subs = {"{{SLUG}}": a.slug, "{{TITLE}}": title, "{{CLASS}}": class_name(a.slug)}
    for name in ("README.md", "script.py", "scene.py"):
        with open(os.path.join(TEMPLATE, name), encoding="utf-8") as f:
            text = f.read()
        for key, val in subs.items():
            text = text.replace(key, val)
        os.makedirs(ep, exist_ok=True)
        with open(os.path.join(ep, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    print(f"已创建 episodes/{a.slug}/（场景类 {subs['{{CLASS}}']}，标题《{title}》）")
    print("下一步：")
    print("  1. 编辑 script.py，把 BEATS 换成你的讲解稿（一句一个 B(...)）")
    print("  2. 编辑 scene.py，让每一句都有对应的画面")
    py = os.path.join(".venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(".venv", "bin", "python")
    print(f"  3. 在项目根目录：{py} build.py episodes/{a.slug} --preview 1 --stop intro_1     # 先看一帧")
    print(f"     整期低清审片：{py} build.py episodes/{a.slug} --quality l --fps 10 --audit --no-music")


if __name__ == "__main__":
    main()
