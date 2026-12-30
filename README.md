# fa-text-tools — ابزارهای متن فارسی

یک پکیج کوچک پایتون برای کارهای روزمره‌ی متن فارسی: نرمال‌سازی، تبدیل ارقام،
ساخت اسلاگ، اعتبارسنجی شماره موبایل ایران، قالب‌بندی عدد و تبدیل تاریخ
جلالی ↔ میلادی.

- **بدون هیچ وابستگی خارجی** — فقط کتابخانه‌ی استاندارد پایتون
- **پایتون ۳٫۹ به بالا**
- مجوز MIT

## نصب

از روی سورس (حالت توسعه):

```bash
git clone https://github.com/Arashsam2009/fa-text-tools.git
cd fa-text-tools
cd fa-text-tools
pip install -e .
```

## استفاده

```python
from fa_text_tools import (
    normalize_fa,
    to_persian_digits,
    to_english_digits,
    slugify_fa,
    normalize_ir_mobile,
    is_valid_ir_mobile,
    format_number_fa,
    gregorian_to_jalali,
    jalali_to_gregorian,
    is_jalali_leap_year,
)
```

### نرمال‌سازی متن فارسی — `normalize_fa`

حروف عربی به معادل فارسی تبدیل می‌شوند (`ي` ← `ی`، `ك` ← `ک`، `ة` ← `ه`)،
ارقام عربی (`٠١٢٣`) فارسی می‌شوند، کشیدگی و اعراب حذف می‌شوند و فاصله‌های
اطراف نیم‌فاصله و پیشوندهای «می/نمی» و پسوندهای «ها/های» اصلاح می‌شوند.
ارقام انگلیسی دست‌نخورده می‌مانند تا شناسه‌هایی مثل شماره مدل عوض نشوند؛
برای تبدیل همه‌ی ارقام از `to_persian_digits` استفاده کنید.

```python
normalize_fa("مي خواهم كتاب ها را بخوانم")
# 'می‌خواهم کتاب‌ها را بخوانم'

normalize_fa("سَلامٌ")                          # 'سلام' (اعراب حذف شد)
normalize_fa("سَلامٌ", remove_diacritics=False)  # 'سَلامٌ' (اعراب ماند)
```

حذف اعراب و کشیدگی با پارامترهای `remove_diacritics` و `remove_tatweel`
قابل خاموش‌کردن است.

### تبدیل ارقام — `to_persian_digits` / `to_english_digits`

```python
to_persian_digits("سال 1403")   # 'سال ۱۴۰۳'
to_english_digits("کد ۱۲۳")     # 'کد 123'
```

هر دو تابع ارقام عربی (`٠١٢٣٤٥٦٧٨٩`) را هم می‌شناسند.

### اسلاگ — `slugify_fa`

حروف فارسی به لاتین برگردانده می‌شوند تا خروجی یک اسلاگ ASCII مناسب URL
باشد. این برگردان **تقریبی و قطعی** است: چون مصوت‌های کوتاه در خط فارسی
نوشته نمی‌شوند، «تهران» می‌شود `thran` نه `tehran`. هدف، شناسه‌ی پایدار
است، نه آوانگاری دقیق. اگر از ورودی چیزی برای اسلاگ نماند (مثلاً فقط
ایموجی)، رشته‌ی خالی برمی‌گردد تا خودتان مقدار جایگزین انتخاب کنید.

```python
slugify_fa("سلام دنیا")        # 'slam-dnia'
slugify_fa("آموزش پایتون ۳")   # 'amozsh-paiton-3'
slugify_fa("Hello World!")     # 'hello-world'
```

### شماره موبایل ایران — `normalize_ir_mobile` / `is_valid_ir_mobile`

قالب‌های `09xxxxxxxxx`، `+98...` و `0098...` (و به‌صورت آزادانه‌تر
`98...` و `9xxxxxxxxx`) پذیرفته می‌شوند؛ فاصله، خط تیره و ارقام فارسی هم
اشکالی ندارند. خروجی همیشه قالب بین‌المللی `+98` است. بخش ملی باید دقیقاً
۱۰ رقم و با ۹ شروع شود؛ شماره‌ی ثابت رد می‌شود.

```python
normalize_ir_mobile("۰۹۱۲ ۳۴۵ ۶۷۸۹")   # '+989123456789'
is_valid_ir_mobile("+98-912-345-6789")  # True
is_valid_ir_mobile("02112345678")       # False
```

`normalize_ir_mobile` برای شماره‌ی نامعتبر `ValueError` می‌دهد و
`is_valid_ir_mobile` هیچ‌وقت خطا نمی‌دهد (ورودی غیررشته‌ای ← `False`).

### قالب‌بندی عدد — `format_number_fa`

جداکننده‌ی هزارگان `٬` و جداکننده‌ی اعشار `٫` با ارقام فارسی:

```python
format_number_fa(1234567)            # '۱٬۲۳۴٬۵۶۷'
format_number_fa(1234.5)             # '۱٬۲۳۴٫۵'
format_number_fa(1234.567, decimals=2)  # '۱٬۲۳۴٫۵۷'
format_number_fa(-2500)              # '-۲٬۵۰۰'
```

### تاریخ جلالی ↔ میلادی

تبدیل با الگوریتم حسابی تقویم جلالی (چرخه‌ی کبیسه‌ی بیرشک) و از مسیر
شماره‌ی روز ژولینی انجام می‌شود و در تست‌ها با تاریخ‌های شناخته‌شده
سنجیده شده است (مثلاً 2024-03-20 = 1403-01-01).

```python
gregorian_to_jalali(2024, 3, 20)   # (1403, 1, 1)
jalali_to_gregorian(1403, 1, 1)    # (2024, 3, 20)
is_jalali_leap_year(1403)          # True
```

`gregorian_to_jalali` یک `datetime.date` یا تاپل `(سال، ماه، روز)` هم
می‌پذیرد. تاریخ جلالی نامعتبر (مثل ۳۰ اسفند در سال غیرکبیسه)
`ValueError` می‌دهد.

## اجرای تست‌ها

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## سفارشی‌سازی و پشتیبانی

> این بخش جای نگه‌دارنده است و بعداً توسط نگه‌دارنده‌ی پروژه تکمیل می‌شود:
> اگر برای سازمان یا محصولتان به قابلیت اضافه، یکپارچه‌سازی یا پشتیبانی
> نیاز دارید، از راه ارتباطی مخزن (Issues) پیام بگذارید تا درباره‌ی
> شرایط صحبت کنیم.

## مجوز

MIT — متن کامل در فایل [LICENSE](LICENSE).

---

## English summary

**fa-text-tools** is a small, dependency-free Python package (3.9+,
standard library only) for everyday Persian text work:

- `normalize_fa` — map Arabic-script letters to Persian forms
  (`ي`→`ی`, `ك`→`ک`, `ة`→`ه`), convert Arabic-Indic digits to Persian
  digits (English digits are left untouched), optionally strip tatweel
  and diacritics, and fix basic ZWNJ spacing (verb prefixes `می/نمی`,
  suffixes `ها/های`).
- `to_persian_digits` / `to_english_digits` — digit conversion that
  also understands Arabic-Indic digits.
- `slugify_fa` — ASCII URL slugs by transliterating Persian letters to
  Latin. The transliteration is deterministic but approximate (short
  vowels are not written in Persian script), and returns `""` when
  nothing slug-able remains.
- `normalize_ir_mobile` / `is_valid_ir_mobile` — accept `09...`,
  `+98...`, and `0098...` forms (Persian digits, spaces, and dashes
  included), output `+98` format, and require a 10-digit national part
  starting with `9`.
- `format_number_fa` — Persian digits with `٬` thousands and `٫`
  decimal separators.
- `gregorian_to_jalali` / `jalali_to_gregorian` /
  `is_jalali_leap_year` / `jalali_month_days` — Jalali calendar
  conversion using the arithmetic (Birashk) leap cycle, validated
  against known anchor dates in the tests.

Install from source with `pip install -e .` and run the tests with
`PYTHONPATH=src python3 -m unittest discover -s tests -v`.
Licensed under MIT.


---

## حمایت و سفارش نسخه Pro

این پروژه رایگان و متن‌باز است. برای توسعه‌ی سفارشی، قابلیت جدید و پشتیبانی اختصاصی برای پروژه‌ی شما، قیمت‌های شروع:

| خدمت | قیمت |
|---|---|
| قابلیت سفارشی جدید | از ۲۹ USDT |
| کمک به یکپارچه‌سازی در پروژه‌ی شما | ۴۹ USDT |
| پشتیبانی اولویت‌دار ماهانه | ۱۹ USDT / ماه |

برای سفارش اول یک Issue باز کنید تا جزئیات را توافق کنیم؛ بعد پرداخت با USDT انجام می‌شود.

- **شبکه:** فقط BNB Chain (BEP20) — روی شبکه‌ی دیگری نفرستید، چون قابل بازیابی نیست.
- **آدرس USDT (BEP20):** `0x03F66F98A4f40FCCf3635dC67C055cf47Ec0153B`

حمایت مالی داوطلبانه هم به همین آدرس ممکن است. ممنون از حمایتتان! 🙏

## Support & Pro orders

This project is free and open source. For Pro/custom work, please open an Issue first so we can agree on scope and price before payment.

- **Network:** BNB Chain (BEP20) only — do not send on any other network.
- **USDT (BEP20) address:** `0x03F66F98A4f40FCCf3635dC67C055cf47Ec0153B`

Voluntary tips to the same address are welcome. Thank you!
