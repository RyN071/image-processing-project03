"""جعبه‌ابزار ساده پردازش تصویر (فقط با numpy؛ PIL فقط برای خواندن/ذخیره فایل)
نمونه اجرا:
  python image_tool.py info in.png
  python image_tool.py crop in.png out.png 10 10 200 150
  python image_tool.py resize in.png out.png 300 200 --method bilinear
  python image_tool.py gray in.png out.png
  python image_tool.py hsv in.png out_prefix
  python image_tool.py brightness in.png out.png --alpha 1.3 --beta 20
  python image_tool.py color in.png out.png --r 30 --g 0 --b -20
  python image_tool.py rotate in.png out.png 90
  python image_tool.py flip in.png out.png h
  python image_tool.py filter in.png out.png mean   (یا sobel)
"""
import argparse
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ---------- ورودی / خروجی ----------
def load(path):
    img = Image.open(path)
    print(f"فرمت: {img.format} | حالت: {img.mode}")
    return np.array(img.convert("RGB"))  # همیشه RGB سه‌کاناله


def save(arr, path):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(path)
    print("ذخیره شد:", path)


def info(img):
    h, w, c = img.shape
    print(f"ابعاد: {w}x{h} | کانال‌ها: {c} | نوع داده: {img.dtype}")


# ---------- برش ----------
def crop(img, x1, y1, x2, y2):
    h, w = img.shape[:2]
    if not (0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h):
        raise ValueError(f"مختصات نامعتبر است (اندازه تصویر {w}x{h})")
    return img[y1:y2, x1:x2]


# ---------- تغییر اندازه ----------
def resize_nearest(img, nw, nh):
    h, w = img.shape[:2]
    ys = (np.arange(nh) * h / nh).astype(int)
    xs = (np.arange(nw) * w / nw).astype(int)
    return img[ys][:, xs]


def resize_bilinear(img, nw, nh):
    h, w = img.shape[:2]
    ys = np.clip((np.arange(nh) + 0.5) * h / nh - 0.5, 0, h - 1)
    xs = np.clip((np.arange(nw) + 0.5) * w / nw - 0.5, 0, w - 1)
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    y1, x1 = np.minimum(y0 + 1, h - 1), np.minimum(x0 + 1, w - 1)
    wy = (ys - y0)[:, None, None]
    wx = (xs - x0)[None, :, None]
    f = img.astype(float)
    top = f[y0][:, x0] * (1 - wx) + f[y0][:, x1] * wx
    bot = f[y1][:, x0] * (1 - wx) + f[y1][:, x1] * wx
    return top * (1 - wy) + bot * wy


# ---------- فضای رنگ ----------
def to_gray(img):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    return 0.299 * r + 0.587 * g + 0.114 * b


def to_hsv(img):
    f = img.astype(float) / 255
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx, mn = f.max(-1), f.min(-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 0
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    h = h * 60  # 0..360
    s = np.where(mx > 0, d / np.where(mx > 0, mx, 1), 0)
    return np.stack([h, s, mx], -1)


# ---------- روشنایی / کنتراست / رنگ ----------
def brightness_contrast(img, alpha, beta):
    return np.clip(alpha * img.astype(float) + beta, 0, 255)


def color_adjust(img, dr, dg, db):
    return np.clip(img.astype(float) + np.array([dr, dg, db]), 0, 255)


def show_hist(before, after, path):
    fig, ax = plt.subplots(1, 2, figsize=(10, 3))
    for a, im, t in zip(ax, (before, after), ("before", "after")):
        a.hist(to_gray(im).ravel(), bins=256, range=(0, 255))
        a.set_title(t)
    plt.tight_layout()
    plt.savefig(path)
    print("هیستوگرام ذخیره شد:", path)


# ---------- چرخش و آینه (بدون تابع آماده) ----------
def rotate(img, angle):
    h, w = img.shape[:2]
    ii, jj = np.indices((h, w))
    if angle == 180:
        return img[::-1, ::-1]
    if angle == 90:
        out = np.empty((w, h, 3), img.dtype)
        out[jj, h - 1 - ii] = img[ii, jj]
        return out
    if angle == 270:
        out = np.empty((w, h, 3), img.dtype)
        out[w - 1 - jj, ii] = img[ii, jj]
        return out
    raise ValueError("زاویه باید 90، 180 یا 270 باشد")


def flip(img, mode):
    return img[:, ::-1] if mode == "h" else img[::-1]


# ---------- فیلترها ----------
def convolve(img, k):
    k = np.array(k, float)
    p = k.shape[0] // 2
    f = img.astype(float)
    pad = np.pad(f, [(p, p), (p, p)] + [(0, 0)] * (f.ndim - 2), mode="edge")
    h, w = f.shape[:2]
    out = np.zeros_like(f)
    for i in range(k.shape[0]):
        for j in range(k.shape[1]):
            out += k[i, j] * pad[i:i + h, j:j + w]
    return out


def mean_filter(img):
    return convolve(img, np.ones((3, 3)) / 9)


def sobel(img):
    g = to_gray(img)
    gx = convolve(g, [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    gy = convolve(g, [[-1, -2, -1], [0, 0, 0], [1, 2, 1]])
    return np.clip(np.hypot(gx, gy), 0, 255)


def gray3(g):
    return np.stack([g] * 3, -1)


# ---------- رابط خط فرمان ----------
def main():
    p = argparse.ArgumentParser(description="ابزار ساده پردازش تصویر")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, *args):
        s = sub.add_parser(name)
        s.add_argument("input")
        if name not in ("info",):
            s.add_argument("output")
        return s

    add("info", )
    s = add("crop"); [s.add_argument(a, type=int) for a in ("x1", "y1", "x2", "y2")]
    s = add("resize"); s.add_argument("width", type=int); s.add_argument("height", type=int)
    s.add_argument("--method", choices=["nearest", "bilinear"], default="nearest")
    add("gray")
    add("hsv")
    s = add("brightness"); s.add_argument("--alpha", type=float, default=1.0); s.add_argument("--beta", type=float, default=0)
    s = add("color"); [s.add_argument(f"--{c}", type=float, default=0) for c in "rgb"]
    s = add("rotate"); s.add_argument("angle", type=int, choices=[90, 180, 270])
    s = add("flip"); s.add_argument("mode", choices=["h", "v"])
    s = add("filter"); s.add_argument("kind", choices=["mean", "sobel"])

    a = p.parse_args()
    img = load(a.input)
    info(img)

    if a.cmd == "info":
        return
    elif a.cmd == "crop":
        out = crop(img, a.x1, a.y1, a.x2, a.y2)
    elif a.cmd == "resize":
        fn = resize_nearest if a.method == "nearest" else resize_bilinear
        out = fn(img, a.width, a.height)
    elif a.cmd == "gray":
        out = gray3(to_gray(img))
    elif a.cmd == "hsv":
        hsv = to_hsv(img)
        save(gray3(hsv[..., 0] / 360 * 255), a.output + "_H.png")
        save(gray3(hsv[..., 1] * 255), a.output + "_S.png")
        save(gray3(hsv[..., 2] * 255), a.output + "_V.png")
        return
    elif a.cmd == "brightness":
        out = brightness_contrast(img, a.alpha, a.beta)
        show_hist(img, out, a.output.rsplit(".", 1)[0] + "_hist.png")
    elif a.cmd == "color":
        out = color_adjust(img, a.r, a.g, a.b)
    elif a.cmd == "rotate":
        out = rotate(img, a.angle)
    elif a.cmd == "flip":
        out = flip(img, a.mode)
    elif a.cmd == "filter":
        out = mean_filter(img) if a.kind == "mean" else gray3(sobel(img))
    save(out, a.output)


if __name__ == "__main__":
    main()
