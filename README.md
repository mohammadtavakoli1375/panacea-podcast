# پاناسیا | هر قرص، یه قصه

فید RSS و صفحه‌ی پادکست «پاناسیا»، میزبانی‌شده روی GitHub Pages.

- مخزن: https://github.com/mohammadtavakoli1375/panacea-podcast
- سایت (بعد از فعال‌شدن Pages): https://mohammadtavakoli1375.github.io/panacea-podcast/
- فید: https://mohammadtavakoli1375.github.io/panacea-podcast/feed.xml
- کاور: https://mohammadtavakoli1375.github.io/panacea-podcast/cover.jpg

## یک‌بار: فعال‌کردن GitHub Pages

کانکتور GitHub و توکن Actions اجازه‌ی ساخت سایت Pages را ندارند (`403 Resource not accessible by integration`). بعد از این کار، ورک‌فلو `Deploy GitHub Pages` خودش دیپلوی می‌کند:

1. برو به [Settings → Pages](https://github.com/mohammadtavakoli1375/panacea-podcast/settings/pages)
2. در بخش Build and deployment، Source را روی **GitHub Actions** بگذار و ذخیره کن
3. از تب Actions، ورک‌فلوی «Deploy GitHub Pages» را با **Run workflow** دوباره اجرا کن

تا آن لحظه آدرس‌های `github.io` خطای 404 می‌دهند. فایل‌ها روی شاخه‌ی `main` آماده‌اند.

## افزودن قسمت جدید

فایل `episodes.json` را ویرایش کنید (آرایه‌ای از اشیاء) و بعد `feed.xml` را بازتولید کنید:

```bash
python3 build_feed.py
```

هر قسمت این فیلدها را می‌خواهد:

| فیلد | توضیح |
| --- | --- |
| `title` | عنوان قسمت |
| `description` | توضیح / شو نوت |
| `mp3` یا `mp3_url` | آدرس فایل صوتی |
| `length` یا `length_bytes` | حجم فایل به بایت |
| `duration` | مدت، مثلاً `00:12:34` یا ثانیه |
| `pubDate` یا `pub_date` | تاریخ انتشار (RFC 2822 یا ISO-8601) |
| `guid` | شناسه‌ی پایدار (اختیاری؛ پیش‌فرض همان آدرس mp3 است) |

فیلدهای اختیاری: `link`, `image`, `explicit`, `episode`, `season`, `episodeType`, `author`, `mime`.

Castbox و Apple Podcasts معمولاً قبل از پذیرش فید، حداقل یک قسمت با فایل صوتی می‌خواهند.
