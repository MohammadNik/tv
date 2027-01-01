# TV (محلی، منتشر نشده)

پخش‌کننده آنلاین تلویزیون با حس رسیور: کاشی‌های بزرگ لوگو، صفحه‌بندی بدون اسکرول، کشوی دسته‌بندی از لبه راست، شماره کانال، منبع/کیفیت، علاقه‌مندی، اخیراً دیده‌شده، جست‌وجو، مرور بر اساس کشور و EPG.

## منابع
- ایرانی/فارسی: https://iptv-org.github.io/iptv/countries/ir.m3u
- همه کانال‌ها (منتخب خارجی): https://iptv-org.github.io/iptv/index.m3u
- بر اساس کشور: https://iptv-org.github.io/iptv/index.country.m3u
- فارسی nexa: https://raw.githubusercontent.com/itsyebekhe/nexa/main/playlist.m3u
- تلوبیون/فارسی + EPG: https://raw.githubusercontent.com/Samhouston010/persiana-tv-epg/main/final.m3u
- EPG: https://raw.githubusercontent.com/Samhouston010/persiana-tv-epg/main/final.xml.gz

همه فایل‌های بالا CORS باز (`Access-Control-Allow-Origin: *`) دارند و مستقیم از مرورگر قابل گرفتن‌اند. مرور کشور و EPG زنده از مرورگر گرفته می‌شوند؛ فهرست اصلی از `channels.json` می‌آید که با GitHub Actions روزانه ساخته و تست می‌شود تا کانال خراب وارد نشود.

## آپدیت روزانه (بعد از انتشار در ریپو)
`build_channels.py` منابع را می‌گیرد، کانال‌های هم‌شناسه را یکی می‌کند و لینک‌ها را «منبع ۱/۲» نگه می‌دارد، از استانی‌های تلوبیون فقط مازندران (تبرستان) را نگه می‌دارد، همه منابع را تست می‌کند (مانیفست HLS + سگمنت + https + CORS) و خراب‌ها را حذف می‌کند. ورک‌فلو در `.github/workflows/update-channels.yml` هر روز اجرا و `channels.json` را کامیت می‌کند.

## اجرا محلی
`python3 -m http.server 8765` و باز کردن http://localhost:8765

## محدودیت
تست از بیرون ایران انجام شده؛ کانال سالم اینجا ممکن است در ایران فیلتر باشد و برعکس. شبکه‌های تلوبیون مانیفست اصلی‌شان CORS باز دارد ولی فایل کیفیت‌ها فقط برای دامنه تلوبیون مجاز است؛ در مرورگرهای با پخش بومی HLS (مثل سافاری) ممکن است پخش شوند و در کروم با hls.js ممکن است نشوند. این کانال‌ها با برچسب «ممکن است در بعضی مرورگرها پخش نشود» مشخص‌اند.
