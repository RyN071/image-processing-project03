# پروژه ۱: پردازش تصویر

یک جعبه‌ابزار ساده پردازش تصویر با پایتون. بیشتر عملیات از صفر و فقط با NumPy نوشته شده‌اند.
کتابخانه Pillow فقط برای خواندن و ذخیره فایل تصویر و Matplotlib فقط برای رسم هیستوگرام استفاده شده است.

- نام دانشجو: رامین ریحانی
- استاد: استاد حمیدرضا حسینی

## نصب

```
pip install -r requirements.txt
```

## اجرا

ساختار کلی دستور: `python image_tool.py <عملیات> <تصویر ورودی> <تصویر خروجی> [گزینه‌ها]`

| عملیات | دستور نمونه |
|---|---|
| نمایش اطلاعات (ابعاد، کانال، نوع داده) | `python image_tool.py info images/input/sample.png` |
| برش | `python image_tool.py crop in.png out.png 60 90 200 190` |
| تغییر اندازه (Nearest یا Bilinear) | `python image_tool.py resize in.png out.png 400 300 --method bilinear` |
| تبدیل به خاکستری | `python image_tool.py gray in.png out.png` |
| تبدیل به HSV (سه کانال جدا) | `python image_tool.py hsv in.png out_prefix` |
| روشنایی و کنتراست (به‌همراه هیستوگرام) | `python image_tool.py brightness in.png out.png --alpha 1.4 --beta -30` |
| تغییر رنگ کانال‌ها | `python image_tool.py color in.png out.png --r 50 --b -50` |
| چرخش ۹۰، ۱۸۰ یا ۲۷۰ درجه | `python image_tool.py rotate in.png out.png 90` |
| آینه افقی (h) یا عمودی (v) | `python image_tool.py flip in.png out.png h` |
| فیلتر میانگین ۳×۳ یا سوبل | `python image_tool.py filter in.png out.png sobel` |

## الگوریتم‌ها به‌صورت خلاصه

- **برش:** `image[y1:y2, x1:x2]` با بررسی معتبر بودن مختصات.
- **Nearest:** برای هر پیکسل خروجی، نزدیک‌ترین پیکسل تصویر اصلی انتخاب می‌شود.
- **Bilinear:** میانگین وزن‌دار ۴ پیکسل اطراف.
- **خاکستری:** `Gray = 0.299 R + 0.587 G + 0.114 B`
- **HSV:** محاسبه از بیشترین و کمترین مقدار کانال‌ها؛ H بین ۰ تا ۳۶۰، S و V بین ۰ تا ۱.
- **روشنایی و کنتراست:** `خروجی = α × ورودی + β` و سپس محدود کردن به بازه ۰ تا ۲۵۵.
- **تغییر رنگ:** جمع یا کم کردن یک عدد از هر کانال R و G و B.
- **چرخش و آینه:** فقط با جابه‌جایی اندیس‌ها، بدون تابع آماده.
- **فیلترها:** کانولوشن با هسته ۳×۳ (میانگین و سوبل).

## نمونه نتیجه‌ها

تصویر ورودی: `images/input/sample.png`

| عملیات | خروجی |
|---|---|
| برش | `images/output/crop.png` |
| Nearest | `images/output/resize_nearest.png` |
| Bilinear | `images/output/resize_bilinear.png` |
| خاکستری | `images/output/gray.png` |
| HSV | `images/output/hsv_H.png`، `hsv_S.png`، `hsv_V.png` |
| روشنایی و کنتراست | `images/output/brightness.png` |
| هیستوگرام قبل و بعد | `images/output/brightness_hist.png` |
| افکت رنگی | `images/output/color_warm.png` |
| چرخش | `images/output/rotate_90.png`، `rotate_180.png`، `rotate_270.png` |
| آینه | `images/output/flip_horizontal.png`، `flip_vertical.png` |
| فیلتر میانگین | `images/output/filter_mean.png` |
| فیلتر سوبل | `images/output/filter_sobel.png` |
