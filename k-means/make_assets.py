"""Generate every image used by the deck (all original, no external artwork)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

for f in (OUT / "fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": "Inter", "mathtext.fontset": "dejavusans"})

NAVY, PANEL = "#080D1B", "#111A31"
BLUE, CYAN, PURPLE, ORANGE, GREEN = "#3B82F6", "#22D3EE", "#8B5CF6", "#FB923C", "#34D399"
WHITE, MUTED = "#FFFFFF", "#9FB0CC"
rng = np.random.default_rng(7)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


# ---------------------------------------------------------------- backgrounds
def background():
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    t = ((xx / w) * 0.4 + (yy / h) * 0.6)[..., None]
    img = rgb(NAVY) * (1 - t) + rgb("#0B1226") * t
    for cx, cy, r, col, a in [(w, 0, 800, BLUE, .12), (0, h, 700, PURPLE, .10)]:
        g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r / 2)))[..., None]
        img = img + (rgb(col) - img) * g * a
    img[24::48, 24::48] += 14
    # fine noise prevents banding in video encodes
    img += rng.normal(0, 0.7, img.shape[:2])[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(OUT / "bg_content.png")


CENTRES = [((0.73, 0.25), BLUE), ((0.88, 0.66), ORANGE), ((0.60, 0.76), PURPLE)]


def canvas():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1920)
    ax.set_ylim(1080, 0)
    ax.axis("off")
    return fig, ax


def title_art():
    background_img = Image.open(OUT / "bg_content.png").convert("RGBA")
    # faint far-field dust
    fig, ax = canvas()
    n = 1500
    x, y = rng.uniform(0, 1920, n), rng.uniform(0, 1080, n)
    ax.scatter(x, y, s=rng.uniform(1, 7, n), c=rng.choice([CYAN, BLUE, PURPLE, WHITE], n),
               alpha=np.clip(.10 + .30 * x / 1920, 0, 1), linewidths=0)
    fig.savefig(OUT / "_dust.png", transparent=True)
    plt.close(fig)
    background_img.alpha_composite(Image.open(OUT / "_dust.png").convert("RGBA"))
    background_img.convert("RGB").save(OUT / "bg_title.png")
    (OUT / "_dust.png").unlink()

    for i, ((fx, fy), col) in enumerate(CENTRES, 1):
        cx, cy = fx * 1920, fy * 1080
        fig, ax = canvas()
        n = 850
        pts = rng.normal(0, 1, (n, 2)) * [92, 72] + [cx, cy]
        links = pts[rng.choice(n, 70, replace=False)]
        ax.add_collection(LineCollection([[(cx, cy), tuple(p)] for p in links], colors=col, linewidths=.8, alpha=.30))
        ax.scatter(*pts.T, s=rng.uniform(4, 34, n), c=col, alpha=.75, linewidths=0)
        ax.scatter(*pts[::11].T, s=7, c=WHITE, alpha=.8, linewidths=0)
        for r, a in [(62, .10), (44, .16), (28, .30)]:
            ax.add_patch(Circle((cx, cy), r, color=col, alpha=a, lw=0))
        ax.scatter([cx], [cy], marker="X", s=1500, c=col, edgecolors=WHITE, linewidths=2.6, zorder=5)
        if i == 1:
            for (ox, oy), _ in CENTRES[1:]:
                ax.plot([cx, ox * 1920], [cy, oy * 1080], color=CYAN, lw=1, ls=(0, (6, 6)), alpha=.35)
        fig.savefig(OUT / "_layer.png", transparent=True)
        plt.close(fig)
        sharp = Image.open(OUT / "_layer.png").convert("RGBA")
        glow = sharp.filter(ImageFilter.GaussianBlur(14))
        glow.alpha_composite(sharp)
        glow.save(OUT / f"title_cluster_{i}.png")
        (OUT / "_layer.png").unlink()


# ---------------------------------------------------------------- formulas
def formula(name, tex, color=WHITE, size=40):
    fig = plt.figure(figsize=(0.1, 0.1), dpi=300)
    fig.text(0, 0, f"${tex}$", fontsize=size, color=color)
    fig.savefig(OUT / f"f_{name}.png", transparent=True, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def formulas():
    formula("euclid", r"d=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}")
    formula("euclid_ab", r"d(A,B)=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}")
    formula("cx", r"C_x=\dfrac{x_1+x_2+\cdots+x_n}{n}")
    formula("cy", r"C_y=\dfrac{y_1+y_2+\cdots+y_n}{n}")
    formula("mu", r"\mu=\dfrac{1}{n}\,\sum_{i=1}^{n}\,x_i")
    formula("J", r"J=\sum_{j=1}^{K}\ \sum_{x\,\in\,C_j}\ \Vert x-\mu_j\Vert^{2}")
    formula("s1", r"d=\sqrt{(5-2)^2+(7-3)^2}")
    formula("s2", r"d=\sqrt{3^2+4^2}")
    formula("s3", r"d=\sqrt{9+16}")
    formula("s4", r"d=\sqrt{25}")
    formula("s5", r"d=5", GREEN)


# ---------------------------------------------------------------- flow icons
def icon(name, color, draw):
    fig = plt.figure(figsize=(2, 2), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(Circle((5, 5), 4.8, color=color, alpha=.16, lw=0))
    ax.add_patch(Circle((5, 5), 4.8, fill=False, ec=color, lw=3))
    draw(ax, color)
    fig.savefig(OUT / f"icon_{name}.png", transparent=True)
    plt.close(fig)


def arrow(ax, a, b, color, lw=3.5, rad=0.0, scale=18):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=scale, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def icons():
    def sel(ax, c):
        ax.text(5, 4.9, "K", ha="center", va="center", fontsize=58, color=WHITE, family="Poppins", weight="bold")

    def init(ax, c):
        for x, y in [(3.2, 6.6), (7, 5.8), (4.4, 3.1)]:
            ax.scatter(x, y, marker="X", s=360, c=c, edgecolors=WHITE, linewidths=1.5)

    def dist(ax, c):
        ax.plot([2.8, 7.2], [3.2, 6.8], color=WHITE, lw=3.5, ls=(0, (2, 1.4)))
        ax.scatter([2.8, 7.2], [3.2, 6.8], s=300, c=c, edgecolors=WHITE, linewidths=1.5, zorder=3)

    def assign(ax, c):
        ax.scatter(7, 5, marker="X", s=520, c=c, edgecolors=WHITE, linewidths=1.5, zorder=3)
        for p in [(2.4, 7.2), (2, 4.6), (3, 2.6)]:
            ax.scatter(*p, s=160, c=WHITE)
            d = np.array([7, 5]) - p
            arrow(ax, p + d * .15, p + d * .68, c, 2.5, scale=13)

    def update(ax, c):
        ax.scatter(3, 3.5, marker="X", s=380, c="none", edgecolors=WHITE, linewidths=1.8)
        ax.scatter(7, 6.5, marker="X", s=440, c=c, edgecolors=WHITE, linewidths=1.5)
        arrow(ax, (3.7, 4.0), (6.1, 5.85), WHITE)

    def rep(ax, c):
        arrow(ax, (2.6, 5.4), (7.3, 6.0), WHITE, 4, -.6, 22)
        arrow(ax, (7.4, 4.6), (2.7, 4.0), c, 4, -.6, 22)

    for name, col, fn in [("select", CYAN, sel), ("init", PURPLE, init), ("distance", BLUE, dist),
                          ("assign", ORANGE, assign), ("update", GREEN, update), ("repeat", "#F472B6", rep)]:
        icon(name, col, fn)


# ---------------------------------------------------------------- application art
def kmeans(X, k, seed=1, iters=40):
    r = np.random.default_rng(seed)
    C = [X[r.integers(len(X))]]
    for _ in range(k - 1):  # k-means++ seeding
        d2 = np.min([((X - c) ** 2).sum(1) for c in C], axis=0)
        C.append(X[r.choice(len(X), p=d2 / d2.sum())])
    C = np.array(C, float)
    for _ in range(iters):
        lab = ((X[:, None] - C[None]) ** 2).sum(2).argmin(1)
        C = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
    return lab, C


def app_canvas():
    fig = plt.figure(figsize=(7, 3), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 70)
    ax.set_ylim(0, 30)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 70, 30, color="#0B1328"))
    return fig, ax


def save_app(fig, name):
    fig.savefig(OUT / f"app_{name}.png")
    plt.close(fig)


def person(ax, x, y, c, s=1.0):
    ax.add_patch(Circle((x, y + 2.5 * s), 1.25 * s, color=c, lw=0))
    ax.add_patch(FancyBboxPatch((x - 1.5 * s, y - 1.8 * s), 3 * s, 2.6 * s,
                                boxstyle=f"round,pad=0,rounding_size={1.3 * s}", color=c, lw=0))


def bag(ax, x, y, c):
    ax.add_patch(Polygon([(x, y), (x + 8, y), (x + 7.2, y + 8), (x + .8, y + 8)], color=c))
    ax.add_patch(matplotlib.patches.Arc((x + 4, y + 8), 4.2, 5, theta1=0, theta2=180, color=WHITE, lw=2.5))


def retail():
    fig, ax = app_canvas()
    for row, col in enumerate([BLUE, ORANGE, PURPLE]):
        for i in range(5):
            person(ax, 4.5 + i * 4.6, 23.5 - row * 9, col)
    bag(ax, 30, 3, CYAN)
    for i, (h, col) in enumerate([(10, BLUE), (19, ORANGE), (14, PURPLE)]):
        ax.add_patch(Rectangle((45 + i * 7.5, 4), 5, h, color=col))
    ax.plot([43, 68], [4, 4], color=MUTED, lw=1.5)
    ax.text(55.5, 26.5, "Spend by customer segment", ha="center", fontsize=15, color=MUTED)
    save_app(fig, "retail")


def segmentation():
    h, w = 150, 170
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    img = rgb("#60A5FA") + (yy / h)[..., None] * 40          # sky
    img[(xx - 130) ** 2 + (yy - 35) ** 2 < 18 ** 2] = rgb("#FDE047")
    img[yy > 105 - 45 * np.exp(-((xx - 55) / 34) ** 2)] = rgb("#6D5BA8")   # mountain
    img[yy > 108 + 7 * np.sin(xx / 25)] = rgb("#2F9E57")     # meadow
    img = np.clip(img + rng.normal(0, 17, img.shape), 0, 255)
    lab, C = kmeans(img.reshape(-1, 3), 4, seed=3)
    seg = C[lab].reshape(img.shape)
    fig, ax = app_canvas()
    ax.imshow(img.astype(np.uint8), extent=(2, 31, 1.5, 24.5), aspect="auto", zorder=2)
    ax.imshow(seg.astype(np.uint8), extent=(39, 68, 1.5, 24.5), aspect="auto", zorder=2,
              interpolation="nearest")
    ax.set_xlim(0, 70)
    ax.set_ylim(0, 30)
    arrow(ax, (32.2, 13), (37.8, 13), CYAN, 3, scale=16)
    ax.text(16.5, 26.3, "Original pixels", ha="center", fontsize=15, color=MUTED)
    ax.text(53.5, 26.3, "K-Means on colour, K = 4", ha="center", fontsize=15, color=MUTED)
    save_app(fig, "segmentation")


def healthcare():
    fig, ax = app_canvas()
    x = np.linspace(2, 34, 900)
    y = np.full_like(x, 15.0)
    for c in (8, 18, 28):
        for off, amp, wd in [(-1.8, 2, .5), (-.45, -2.5, .18), (0, 11, .2), (.5, -4.5, .2), (2.3, 3, .6)]:
            y += amp * np.exp(-((x - c - off) / wd) ** 2)
    ax.plot(x, y, color=GREEN, lw=2.2)
    ax.add_patch(Rectangle((3.5, 22.5), 2, 6.4, color="#F43F5E"))
    ax.add_patch(Rectangle((1.3, 24.7), 6.4, 2, color="#F43F5E"))
    for (mx, my), col in zip([(45, 21), (61, 17), (48, 7)], [BLUE, ORANGE, PURPLE]):
        p = rng.normal(0, 1, (28, 2)) * [2.6, 2.2] + [mx, my]
        ax.scatter(*p.T, s=22, c=col, linewidths=0)
        ax.add_patch(matplotlib.patches.Ellipse(p.mean(0), 13, 11, fill=False, ec=col, lw=1.4, ls="--"))
    ax.text(53.5, 27.3, "Similar patient profiles", ha="center", fontsize=15, color=MUTED)
    save_app(fig, "healthcare")


def geography():
    fig, ax = app_canvas()
    t = np.linspace(0, 2 * np.pi, 80, endpoint=False)
    rad = 1 + .09 * np.sin(3 * t + 1) + .07 * np.sin(5 * t) + .05 * np.sin(9 * t + 2)
    land = np.c_[35 + 30 * rad * np.cos(t), 15 + 12 * rad * np.sin(t)]
    ax.add_patch(Polygon(land, color="#1B2A4A", ec=CYAN, lw=1.2))
    for gx in range(10, 70, 10):
        ax.plot([gx, gx], [0, 30], color=MUTED, lw=.4, alpha=.25)
    for gy in (7.5, 15, 22.5):
        ax.plot([0, 70], [gy, gy], color=MUTED, lw=.4, alpha=.25)
    pts = np.vstack([rng.normal(0, 1, (22, 2)) * [4, 2.3] + m for m in [(19, 17), (38, 9), (51, 19)]])
    lab, C = kmeans(pts, 3, seed=2)
    cols = [BLUE, ORANGE, PURPLE]
    for j in range(3):
        for p in pts[lab == j]:
            ax.plot([p[0], C[j, 0]], [p[1], C[j, 1]], color=cols[j], lw=.6, alpha=.55)
        ax.scatter(*pts[lab == j].T, s=22, c=cols[j], linewidths=0, zorder=3)
        ax.scatter(*C[j], marker="X", s=190, c=cols[j], edgecolors=WHITE, linewidths=1.3, zorder=4)
    save_app(fig, "geography")


if __name__ == "__main__":
    background()
    title_art()
    formulas()
    icons()
    retail()
    segmentation()
    healthcare()
    geography()
    print(f"{len(list(OUT.glob('*.png')))} images written to {OUT}")
