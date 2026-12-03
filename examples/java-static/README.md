# 范例：Java 静态字段与静态方法

一期完整成片的源码：6 分 50 秒、48 句旁白、7 章。成片、旁白缓存和字幕在视频仓库
[kami-ay1/3blue1brown-style-video](https://github.com/kami-ay1/3blue1brown-style-video) 的 `episodes/java-static/` 下。

一句话总结：**实例成员属于对象，静态成员属于类；静态方法没有 `this`，所以访问不了实例字段。**

## 它示范了什么

| 章节 | 用到的手法 |
|---|---|
| ① 从一个问题说起 | 三个对象各自计数：`Obj`、`val_change`、对象色的箭头 |
| ② 静态字段 | `insert_token` 手写出 `static`、`outline` / `hl` 框选、`ClassBox`、用类名访问的箭头 |
| ③ 换个角度看内存 | 三个面板（栈 / 堆 / 方法区）、`Frame` 栈帧、多对一的汇流总线、`pulse` 流光 |
| ④ 静态方法 | 栈帧里有没有 `this`：`reveal_anim`、`error_panel` 编译错误 |
| ⑤ 你早就用过 static | 徽章、卡片、`check` / `cross` |
| ⑥ 三个坑 | 警告图标、多线程的竞态示意、`dim` 让旧内容退后 |
| ⑦ 总结 | 对比表 + 衬线关键句 + 片尾 |

每句的动画都按 `self.cue("词")` 对位旁白，是照着写新一期的最佳模板。

## 怎么用

把它拷进一个视频项目就能重新构建（`$SKILL` 是本 skill 的目录）：

```bash
python "$SKILL/scripts/init_project.py" my-videos            # 先有一个项目
mkdir -p my-videos/episodes/java-static
cp -r "$SKILL/examples/java-static/." my-videos/episodes/java-static/
cd my-videos && python build.py episodes/java-static         # 首次构建会联网合成 48 句旁白
```

直接克隆视频仓库则不需要联网：那边带着全部旁白缓存。
