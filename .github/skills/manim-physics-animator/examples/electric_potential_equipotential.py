# -*- coding: utf-8 -*-
"""电势与等势面 · 讲解动画（16:9 / 1280×720）

讲解思路（概念先行，先给全貌再拆细节）：
  01 全貌   一张「电势地图」：板间颜色由暖到冷 + 一串等势线 —— 空间每点都有一个电势
  02 类比   山的海拔：海拔 = 每千克的重力势能（gh）⇒ 电势 = 每库仑的电势能
  03 对照   一张四行对照表：高度↔电势、mgh↔qφ、等高线↔等势线、Δh↔U
  04 定义   φ = Eₚ/q；把 +1 C 放在该点，电势能是几焦，电势就是几伏
  05 高低   匀强场里 A、B 两点：沿电场线方向电势降低
  06 等势面 等势面 ⟂ 电场线；同一面上移动 W = 0
  （3D 收尾，另一个场景）：同心球面 → 径向场线 → 电势「山」→ 收口

风格：深色舞台、底部字幕条、无角标、公式逐条出现、0.4 倍速、结论给精确式。

渲染：
  manim -qm electric_potential_equipotential.py ElectricPotentialEquipotentialScene
  manim -qm electric_potential_equipotential.py Potential3DSurfaceScene
  python build/manim-test/concat_pot.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import *

ROOT = Path(__file__).resolve().parents[4]
config.media_dir = str(ROOT / "build" / "videos" / "manim")
config.frame_width = 14.222
config.frame_height = 8.0
config.pixel_width = 1280
config.pixel_height = 720
config.background_color = "#0a0f15"

FONT = "Microsoft YaHei"
MATH_FONT = "Cambria"

INK = "#e8eef7"
MUTED = "#8ea3bd"
POS = "#e0566a"
NEG = "#5b8def"
FIELD = "#34d399"
HOT = "#f472b6"
PATH_C = "#ffd166"
EQ = "#7fd6e4"

FX = 3.9
PL, PR = -5.9, -1.1
MIDY = 0.35


def cn(text, size=30, color=INK, weight=NORMAL):
    return Text(text, font=FONT, font_size=size, color=color, weight=weight)


def mth(markup, size=40, color=INK):
    return MarkupText(markup, font=MATH_FONT, font_size=size, color=color)


def frac(num, den, size=36, color=INK, pad=0.20, buff=0.08):
    a, b = mth(num, size, color), mth(den, size, color)
    w = max(a.width, b.width) + pad
    bar = Line(LEFT * w / 2, RIGHT * w / 2, color=color, stroke_width=2.2)
    a.next_to(bar, UP, buff=buff)
    b.next_to(bar, DOWN, buff=buff)
    return VGroup(a, bar, b)


class ElectricPotentialEquipotentialScene(Scene):
    SPEED = 0.4

    def play(self, *args, **kwargs):
        kwargs["run_time"] = kwargs.get("run_time", 1.0) / self.SPEED
        return super().play(*args, **kwargs)

    def construct(self):
        self.cap = None
        self.cues = []
        self.beat_overview()
        self.beat_analogy()
        self.beat_table()
        self.beat_define()
        self.beat_compare()
        self.beat_equipotential()
        self.write_srt()

    # ---------------- 字幕 ----------------
    def say(self, text, hold=0.4):
        label = cn(text, 30, "#f4f8fc")
        if label.width > 12.0:
            label.scale_to_fit_width(12.0)
        bg = RoundedRectangle(width=label.width + 0.7, height=label.height + 0.32,
                              corner_radius=0.14, fill_color="#070c12", fill_opacity=0.86,
                              stroke_width=0)
        box = VGroup(bg, label).move_to([0.0, -3.42, 0.0])
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=0.1)
            self.remove(self.cap)
        self.play(FadeIn(box, shift=UP * 0.08), run_time=0.18)
        self.cap = box
        self.cues.append((self.renderer.time, text))
        self.wait(hold)

    def clear(self, run_time=0.3):
        keep = {self.cap} if self.cap is not None else set()
        victims = [m for m in self.mobjects if m not in keep]
        if victims:
            self.play(*[FadeOut(v) for v in victims], run_time=run_time)

    # ---------------- 公用 ----------------
    def plates(self, h=3.1):
        left = Rectangle(width=0.13, height=h, fill_color=POS, fill_opacity=0.8,
                         stroke_color="#0b0f14", stroke_width=2).move_to([PL, MIDY, 0])
        right = Rectangle(width=0.13, height=h, fill_color=NEG, fill_opacity=0.8,
                          stroke_color="#0b0f14", stroke_width=2).move_to([PR, MIDY, 0])
        marks = VGroup(
            cn("+", 26, POS, BOLD).move_to([PL, MIDY + h / 2 + 0.30, 0]),
            cn("−", 26, NEG, BOLD).move_to([PR, MIDY + h / 2 + 0.30, 0]),
        )
        return VGroup(left, right, marks)

    def field_arrows(self, ys=(-0.75, -0.15, 0.45, 1.05)):
        return VGroup(*[
            Arrow([PL + 0.16, y, 0], [PR - 0.16, y, 0], buff=0, color=FIELD,
                  stroke_width=3, max_tip_length_to_length_ratio=0.05)
            for y in ys
        ])

    def e_label(self):
        return mth("<i>E</i>", 28, FIELD).move_to([(PL + PR) / 2, 1.72, 0])

    # ---------------- 01 全貌：电势地图 ----------------
    def beat_overview(self):
        self.say("咱们先看这张图。", 0.6)

        cols = ["#d94a5a", "#d97a5a", "#b98f6a", "#5f9ab0", "#4a6bd9"]
        bands = VGroup()
        w = (PR - PL) / len(cols)
        for i, c in enumerate(cols):
            r = Rectangle(width=w, height=2.7).set_fill(c, 0.55).set_stroke(width=0)
            r.move_to([PL + w * (i + 0.5), MIDY, 0])
            bands.add(r)

        plates = self.plates()
        xs = np.linspace(PL + 0.55, PR - 0.55, 5)
        lines = VGroup(*[
            DashedLine([x, MIDY - 1.3, 0], [x, MIDY + 1.3, 0], color="#eef4ff",
                       dash_length=0.11, stroke_width=2.6, stroke_opacity=0.85)
            for x in xs
        ])

        self.play(FadeIn(bands, run_time=0.8), FadeIn(plates), run_time=0.8)
        self.play(FadeIn(lines), run_time=0.5)
        self.say("颜色越红，电势越高；越蓝，电势越低。", 0.7)
        self.say("这几条虚线连起来的，是电势一样高的点。", 0.9)
        self.clear()

    # ---------------- 02 海拔类比 ----------------
    def beat_analogy(self):
        self.say("那电势到底是什么？你先把它当成“高度”。", 0.4)

        # 匀强重力场：高度随位置均匀升高 —— 一段斜坡，而不是起伏的山
        y0, x0, x1 = -1.3, -6.2, -1.4
        slope = 1.85 / (x1 - x0)
        top = np.array([x1, y0 + slope * (x1 - x0), 0])
        ramp = Line([x0, y0, 0], [x1, y0 + slope * (x1 - x0), 0], color=INK, stroke_width=3.5)
        ramp_fill = Polygon([x0, y0, 0], top, [x1, y0, 0], color="#243040", stroke_width=0)
        ramp_fill.set_fill("#243040", 0.35)
        ground = Line([-6.4, y0, 0], [-1.0, y0, 0], color=MUTED, stroke_width=2)

        marks = VGroup()
        for (x, t) in [(-5.75, "0 m"), (-4.05, "300 m"), (-2.35, "600 m")]:
            y = y0 + slope * (x - x0)
            d = Dot([x, y, 0], radius=0.075, color=PATH_C)
            lab = cn(t, 18, PATH_C).next_to(d, LEFT, buff=0.12)
            marks.add(VGroup(d, lab))

        f1 = cn("海拔 = 每千克的重力势能 = gh", 24, PATH_C).move_to([FX, 1.5, 0])
        f2 = cn("电势 = 每库仑的电势能", 26, HOT).move_to([FX, 0.55, 0])

        self.play(FadeIn(ramp_fill), Create(ramp), Create(ground), run_time=0.8)
        self.play(FadeIn(marks), run_time=0.5)
        self.play(FadeIn(f1), run_time=0.5)
        self.play(FadeIn(f2), run_time=0.5)
        self.say("石头举得越高，重力势能越大 —— 这个你熟。", 0.9)
        self.say("匀强场里，这个“高度”随位置均匀升高：一段斜坡。", 1.2)
        self.clear()

    # ---------------- 03 对照表 ----------------
    def beat_table(self):
        self.say("换到电场里：电势越高的地方，正电荷的电势能越大。", 1.0)

        header = VGroup(cn("重力场", 18, MUTED), cn("电场", 18, MUTED), cn("含义", 18, MUTED))
        header.arrange(RIGHT, buff=2.9).move_to([0.0, 2.6, 0])

        rows = [
            (cn("高度 h", 24), mth("<i>φ</i>", 30, EQ), cn("电的高度", 18, MUTED)),
            (mth("<i>mgh</i>", 26), mth("<i>qφ</i>", 30, EQ), cn("电势能", 18, MUTED)),
            (cn("等高线", 24), cn("等势线", 26, EQ), cn("面上数值相同", 18, MUTED)),
            (VGroup(cn("高度差 ", 24), mth("Δ<i>h</i>", 26)).arrange(RIGHT, buff=0.08),
             mth("<i>U</i>", 30, EQ), cn("电势差", 18, MUTED)),
        ]

        cols = []
        for i, (a, b, c) in enumerate(rows):
            y = 1.75 - i * 1.0
            a.move_to([-3.9, y, 0])
            b.move_to([-0.4, y, 0])
            c.move_to([3.1, y, 0])
            cols.append(VGroup(a, b, c))

        self.play(FadeIn(header), run_time=0.5)
        for line in cols:
            self.play(FadeIn(line, shift=RIGHT * 0.2), run_time=0.3)
        self.say("你看，两个公式长得一模一样。", 0.8)
        self.clear()

    # ---------------- 04 定义 ----------------
    def beat_define(self):
        self.say("把 m 换成 q，把 gh 换成 φ，就换过来了。", 1.0)

        f1 = VGroup(mth("<i>φ</i> =", 42), frac("<i>E</i><sub>p</sub>", "<i>q</i>", 38)) \
            .arrange(RIGHT, buff=0.14).move_to([FX, 1.9, 0])
        f2 = VGroup(mth("[<i>φ</i>] =", 28), frac("J", "C", 26), mth("= V", 28)) \
            .arrange(RIGHT, buff=0.12).move_to([FX, 0.8, 0])

        one1 = cn("把 +1 C 的正电荷放在这一点，", 20).move_to([FX, -0.30, 0])
        one2 = VGroup(cn("它的电势能是几焦，这一点电势就是几伏", 20)).move_to([FX, -0.80, 0])

        note = cn("零势点选在哪里，哪里就是 0 V", 20, FIELD).move_to([FX, -1.45, 0])

        self.play(FadeIn(f1, shift=LEFT * 0.15), run_time=0.6)
        self.play(FadeIn(f2, shift=LEFT * 0.15), run_time=0.5)
        self.play(FadeIn(one1, shift=LEFT * 0.15), FadeIn(one2, shift=LEFT * 0.15), run_time=0.6)
        self.play(FadeIn(note), run_time=0.4)
        self.say("所以电势就是：每单位正电荷的电势能。", 1.0)
        self.say("说直白点：把 +1 C 放这儿，它有几焦的电势能，这儿就是几伏。", 1.2)
        self.say("这个数只跟电场和零势点有关，跟放什么电荷没关系。", 1.2)
        self.clear()

    # ---------------- 05 沿电场线降低 ----------------
    def beat_compare(self):
        self.say("匀强电场里，零势点咱们选在负板。", 0.8)

        plates = self.plates()
        arrows = self.field_arrows()
        e_lab = self.e_label()

        a = Dot([-4.6, MIDY, 0], radius=0.11, color=PATH_C)
        b = Dot([-2.6, MIDY, 0], radius=0.11, color=PATH_C)
        a_lab = mth("A", 26, PATH_C).next_to(a, UP, buff=0.18)
        b_lab = mth("B", 26, PATH_C).next_to(b, UP, buff=0.18)
        zero = cn("φ = 0", 20, MUTED).move_to([PR, MIDY - 1.95, 0])


        f1 = mth("<i>φ</i><sub>A</sub> = <i>E</i>·<i>d</i><sub>A</sub>", 32).move_to([FX, 1.95, 0])
        f2 = mth("<i>φ</i><sub>B</sub> = <i>E</i>·<i>d</i><sub>B</sub>", 32).move_to([FX, 1.25, 0])
        f3 = mth("<i>d</i><sub>A</sub> &gt; <i>d</i><sub>B</sub>  ⇒  <i>φ</i><sub>A</sub> &gt; <i>φ</i><sub>B</sub>",
                 30, HOT).move_to([FX, 0.35, 0])

        self.play(FadeIn(plates), FadeIn(arrows), FadeIn(e_lab), run_time=0.7)
        self.play(Create(a), FadeIn(a_lab), Create(b), FadeIn(b_lab), run_time=0.5)
        self.play(FadeIn(zero), run_time=0.4)
        self.play(FadeIn(f1, shift=LEFT * 0.15), run_time=0.4)
        self.play(FadeIn(f2, shift=LEFT * 0.15), run_time=0.4)
        self.play(FadeIn(f3, shift=LEFT * 0.15), run_time=0.5)
        self.say("A 点离得远，所以 φ_A 比 φ_B 高；顺着电场线走，电势降低。", 1.0)

        nq = Dot([-4.6, MIDY, 0], radius=0.13, color=NEG)
        nq_lab = mth("−<i>q</i>", 26, NEG).next_to(nq, LEFT, buff=0.18)
        f4 = VGroup(cn("同一个 φ，", 21, HOT), cn("负电荷的电势能反而更小", 21, HOT))
        f4.arrange(RIGHT, buff=0.06).move_to([FX, -0.55, 0])
        self.play(FadeIn(nq), FadeIn(nq_lab), run_time=0.4)
        self.play(FadeIn(f4), run_time=0.4)
        self.say("换成负电荷呢？φ_A 还是高，但它的电势能反而小了。", 1.2)
        self.clear()

    # ---------------- 06 等势面 ----------------
    def beat_equipotential(self):
        self.say("把电势一样高的点连起来 —— 这就是等势线。", 0.8)

        plates = self.plates()
        arrows = self.field_arrows()
        e_lab = self.e_label()

        xs = (-5.2, -4.4, -3.6, -2.8, -2.0)
        planes = VGroup(*[
            DashedLine([x, MIDY - 1.5, 0], [x, MIDY + 1.5, 0], color=EQ,
                       dash_length=0.10, stroke_width=2.4)
            for x in xs
        ])
        labels = VGroup(*[
            mth(f"<i>φ</i><sub>{i + 1}</sub>", 20, EQ).move_to([x, MIDY - 1.78, 0])
            for i, x in enumerate(xs)
        ])
        b = Dot([-3.6, MIDY + 0.55, 0], radius=0.09, color=PATH_C)
        c = Dot([-3.6, MIDY - 0.55, 0], radius=0.09, color=PATH_C)
        b_lab = mth("B", 20, PATH_C).next_to(b, RIGHT, buff=0.1)
        c_lab = mth("C", 20, PATH_C).next_to(c, RIGHT, buff=0.1)
        walk = Arrow([-3.6, MIDY + 0.55, 0], [-3.6, MIDY - 0.55, 0], buff=0.13,
                     color=HOT, stroke_width=3, max_tip_length_to_length_ratio=0.28)

        f1 = mth("<i>φ</i><sub>B</sub> = <i>φ</i><sub>C</sub>", 32).move_to([FX, 1.95, 0])
        f2 = cn("等势面 垂直于 电场线", 24, FIELD).move_to([FX, 1.15, 0])
        f3 = mth("<i>W</i><sub>BC</sub> = <i>q</i>(<i>φ</i><sub>B</sub> − <i>φ</i><sub>C</sub>) = 0", 30, HOT) \
            .move_to([FX, 0.2, 0])

        self.play(FadeIn(plates), FadeIn(arrows), FadeIn(e_lab), run_time=0.7)
        self.play(FadeIn(planes), FadeIn(labels), run_time=0.8)
        self.play(Create(b), Create(c), FadeIn(b_lab), FadeIn(c_lab), run_time=0.4)
        self.play(GrowArrow(walk), run_time=0.4)
        self.play(FadeIn(f1, shift=LEFT * 0.15), run_time=0.4)
        self.play(FadeIn(f2), run_time=0.4)
        self.play(FadeIn(f3, shift=LEFT * 0.15), run_time=0.5)
        self.say("等势面跟电场线垂直；沿着它走，电势不变，电场力不做功。", 1.0)
        self.say("匀强场的势像斜坡；点电荷的势可不是 —— 3D 里就见分晓。", 1.2)
        self.clear()

    # ---------------- SRT ----------------
    def write_srt(self):
        def ts(sec):
            ms = int(round(sec * 1000))
            h, ms = divmod(ms, 3600_000)
            m, ms = divmod(ms, 60_000)
            s, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

        path = ROOT / "build" / "videos" / "manim" / "electric_potential_equipotential_2d.srt"
        blocks = []
        for i, (t0, text) in enumerate(self.cues):
            t1 = self.cues[i + 1][0] if i + 1 < len(self.cues) else self.renderer.time
            blocks.append(f"{i + 1}\n{ts(t0)} --> {ts(t1)}\n{text}\n")
        path.write_text("\n".join(blocks), encoding="utf-8")


# ============================================================================
# 3D 收尾：同心球面 → 径向场线 → 电势「山」→ 收口
# ============================================================================
class Potential3DSurfaceScene(ThreeDScene):
    SPEED = 0.4

    def play(self, *args, **kwargs):
        kwargs["run_time"] = kwargs.get("run_time", 1.0) / self.SPEED
        return super().play(*args, **kwargs)

    def say3d(self, text, hold=0.4):
        label = cn(text, 30, "#f4f8fc")
        if label.width > 12.0:
            label.scale_to_fit_width(12.0)
        bg = RoundedRectangle(width=label.width + 0.7, height=label.height + 0.32,
                              corner_radius=0.14, fill_color="#070c12", fill_opacity=0.86,
                              stroke_width=0)
        box = VGroup(bg, label).move_to([0.0, -3.42, 0.0])
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=0.1)
            self.remove_fixed_in_frame_mobjects(self.cap)
            self.remove(self.cap)
        self.add_fixed_in_frame_mobjects(box)
        self.play(FadeIn(box, shift=UP * 0.08), run_time=0.18)
        self.cap = box
        self.cues.append((self.renderer.time, text))
        self.wait(hold)

    def construct(self):
        self.cap = None
        self.cues = []

        self.set_camera_orientation(phi=64 * DEGREES, theta=-58 * DEGREES, zoom=0.95)
        self.begin_ambient_camera_rotation(rate=0.10)

        core = Sphere(radius=0.17, resolution=(18, 14)).set_fill(POS, 0.95).set_stroke(POS, 1.2)

        def shell(r):
            a = Circle(radius=r, color=EQ, stroke_width=1.6, stroke_opacity=0.55)
            b = Circle(radius=r, color=EQ, stroke_width=1.6, stroke_opacity=0.40).rotate(PI / 2, axis=RIGHT)
            c = Circle(radius=r, color=EQ, stroke_width=1.6, stroke_opacity=0.40).rotate(PI / 2, axis=UP)
            return VGroup(a, b, c)

        shells = VGroup(*[shell(r) for r in (0.667, 0.800, 1.000, 1.333, 2.000)])
        self.say3d("点电荷的等势面，是一圈圈同心球面。", 0.6)
        self.play(FadeIn(core), run_time=0.4)
        self.play(Create(shells), run_time=1.6)
        self.wait(0.7)

        dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        rays = VGroup(*[
            Arrow3D(ORIGIN + 0.22 * np.array(d), ORIGIN + 2.2 * np.array(d),
                    color=FIELD, thickness=0.012)
            for d in dirs
        ])
        self.say3d("电场线从电荷出发，跟每个球面都垂直。", 0.6)
        self.play(Create(rays), run_time=1.2)
        self.wait(0.8)

        self.say3d("这张曲面画的是电势高低，不是等势面本身。", 1.2)
        self.say3d("这些球面按相同的电势差画，越靠近电荷越密。", 1.0)
        axes = ThreeDAxes(x_range=[-2.4, 2.4, 0.8], y_range=[-2.4, 2.4, 0.8],
                          z_range=[0, 3.4, 0.8], x_length=5.4, y_length=5.4, z_length=3.0)
        axes.set_stroke(MUTED, 1.2)

        def h(u, v):
            # φ = kQ/r 在原点发散：用 sqrt(r²+r0²) 做平滑 + tanh 饱和，
            # 这样峰值附近是圆滑的，不会因为网格采样被切成锯齿尖峰
            r = np.hypot(u, v)
            return 2.6 * np.tanh((1.0 / np.sqrt(r * r + 0.09)) / 2.6)

        surf = Surface(
            lambda u, v: np.array([u, v, h(u, v)]),
            u_range=[-2.35, 2.35], v_range=[-2.35, 2.35],
            resolution=(30, 30), fill_opacity=0.85, shade_in_3d=True,
        )
        surf.set_fill_by_value(axes=axes, colorscale=[NEG, EQ, FIELD, PATH_C, HOT], axis=2)

        self.play(FadeOut(shells), FadeOut(rays), FadeOut(core), run_time=0.6)
        self.play(Create(axes), run_time=0.8)
        self.play(Create(surf), run_time=2.2)
        self.wait(0.6)

        self.say3d("把电势画成高度，就是一座“山”。", 0.8)

        f = VGroup(mth("<i>φ</i> =", 34), frac("<i>kQ</i>", "<i>r</i>", 30)) \
            .arrange(RIGHT, buff=0.14).to_corner(UR, buff=0.7)
        fnote = VGroup(
            cn("取无穷远处 φ = 0", 18, MUTED),
            cn("电荷附近作平滑截断", 18, MUTED),
        ).arrange(DOWN, buff=0.12, aligned_edge=RIGHT).next_to(f, DOWN, buff=0.18)
        self.add_fixed_in_frame_mobjects(f, fnote)
        self.play(FadeIn(f), run_time=0.5)
        self.play(FadeIn(fnote), run_time=0.4)

        self.stop_ambient_camera_rotation()
        rows = VGroup(
            VGroup(cn("定义", 18, MUTED), mth("<i>φ</i> = <i>E</i><sub>p</sub>/<i>q</i>", 24)),
            VGroup(cn("高低", 18, MUTED),
                   VGroup(cn("沿电场线", 22), mth("<i>φ</i>", 22), cn("降低", 22))
                   .arrange(RIGHT, buff=0.10)),
            VGroup(cn("等势面", 18, MUTED),
                   VGroup(cn("垂直电场线；", 22),
                          mth("<i>φ</i><sub>A</sub> = <i>φ</i><sub>B</sub> ⇒ <i>W</i> = 0", 22))
                   .arrange(RIGHT, buff=0.10)),
        )
        for r in rows:
            r.arrange(RIGHT, buff=0.35)
        rows.arrange(DOWN, buff=0.42, aligned_edge=LEFT).move_to([-3.25, -1.75, 0])
        self.add_fixed_in_frame_mobjects(rows)
        self.say3d("两点间的电势差，决定单位正电荷移动时电场力做的功。", 1.2)
        self.play(FadeIn(rows, shift=RIGHT * 0.2), run_time=0.9)
        self.wait(1.4)

        self.write_srt()

    def write_srt(self):
        def ts(sec):
            ms = int(round(sec * 1000))
            h, ms = divmod(ms, 3600_000)
            m, ms = divmod(ms, 60_000)
            sec, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

        path = ROOT / "build" / "videos" / "manim" / "electric_potential_equipotential_3d.srt"
        blocks = []
        for i, (t0, text) in enumerate(self.cues):
            t1 = self.cues[i + 1][0] if i + 1 < len(self.cues) else self.renderer.time
            blocks.append(f"{i + 1}\n{ts(t0)} --> {ts(t1)}\n{text}\n")
        path.write_text("\n".join(blocks), encoding="utf-8")
