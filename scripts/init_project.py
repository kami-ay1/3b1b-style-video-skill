# -*- coding: utf-8 -*-
"""新建或更新一个视频项目。

视频项目 = 这套流水线代码（build.py、kit/、requirements.txt）+ episodes/ 下的一期期视频。
本 skill 自带的流水线代码在 runtime/ 里，每个项目拿一份副本，项目之间互不影响。

用法：
  python init_project.py <目录>            新建视频项目
  python init_project.py <目录> --sync    把 runtime/ 里的流水线代码更新到已有的项目
                                          （只替换 build.py、kit/、requirements.txt，不动 episodes/）

新建完之后：
  1. 在项目里建虚拟环境并安装依赖（要联网下载，先征得用户同意）：
       python -m venv .venv
       .venv/Scripts/pip install -r requirements.txt       # macOS / Linux 用 .venv/bin/pip
  2. 环境自检：  python <本脚本所在目录>/check_env.py <目录>
  3. 新建一期：  python <本脚本所在目录>/new_episode.py <目录> <期名> --title "<标题>"
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
RUNTIME = os.path.join(SKILL, "runtime")
RUNTIME_FILES = ("build.py", "requirements.txt", "kit")  # --sync 时只替换这些


def copy_runtime(target, names):
    for name in names:
        src, dst = os.path.join(RUNTIME, name), os.path.join(target, name)
        if os.path.isdir(src):
            for root, _, files in os.walk(src):
                if "__pycache__" in root:
                    continue
                os.makedirs(os.path.join(dst, os.path.relpath(root, src)), exist_ok=True)
                for fn in files:
                    shutil.copy2(os.path.join(root, fn), os.path.join(dst, os.path.relpath(root, src), fn))
        else:
            shutil.copy2(src, dst)
        print("   ", os.path.relpath(dst, target))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="视频项目目录")
    ap.add_argument("--sync", action="store_true", help="项目已存在：只更新流水线代码")
    a = ap.parse_args()
    target = os.path.abspath(a.target)
    is_project = os.path.exists(os.path.join(target, "build.py"))

    if is_project:
        if not a.sync:
            sys.exit(f"{target} 已经是视频项目。要更新它里面的流水线代码，请加 --sync。")
        print(f"更新 {target} 的流水线代码（episodes/ 不会被改动）：")
        copy_runtime(target, RUNTIME_FILES)
        print("完成。注意：build.py 和 kit/ 里如果有过本地修改，会被覆盖。")
        return

    if os.path.exists(target) and os.listdir(target):
        sys.exit(f"{target} 不是空的，也不是视频项目（里面没有 build.py），不覆盖。请换一个目录。")
    os.makedirs(os.path.join(target, "episodes"), exist_ok=True)
    print(f"新建视频项目 {target}：")
    copy_runtime(target, ("build.py", "requirements.txt", ".gitignore", "kit"))
    readme = open(os.path.join(SKILL, "assets", "project-template", "README.md"), encoding="utf-8").read()
    readme = readme.replace("{{PROJECT}}", os.path.basename(target.rstrip("/\\")))
    with open(os.path.join(target, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)
    print("    README.md")

    py = os.path.join(".venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(".venv", "bin", "python")
    print("\n下一步：")
    print(f"  1. cd {target}")
    print("     python -m venv .venv")
    print("     " + py.replace("python.exe", "pip").replace("bin/python", "bin/pip") +
          " install -r requirements.txt        # 要联网下载，先征得用户同意")
    print(f"  2. {py} check_env.py".replace("check_env.py", f'"{os.path.join(HERE, "check_env.py")}" {target}'))
    print(f'  3. {py} "{os.path.join(HERE, "new_episode.py")}" {target} <期名> --title "<视频标题>"')


if __name__ == "__main__":
    main()
