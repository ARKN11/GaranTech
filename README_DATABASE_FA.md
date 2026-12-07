# تحویل بخش Database — Feature 01 (GaranTech)

این بسته بر اساس `docs/design/data-model.md`، قرارداد `docs/features/feature-01-submit-repair-request.md` و تصمیم SQLite برای MVP آماده شده است. نام ستون‌ها مطابق پیام هماهنگی تیم است: `category`، `initial_description` و `current_status`.

## محتویات

- `backend/app/db/base.py`: کلاس پایه SQLAlchemy 2
- `backend/app/db/models.py`: مدل‌های Customer، Device و RepairRequest
- `backend/app/db/session.py`: ساخت Engine و فعال‌سازی Foreign Key در هر اتصال SQLite
- `backend/alembic/`: تنظیمات و Migration اولیه
- `backend/tests/`: تست Constraintها و روابط
- `backend/requirements-database.txt`: وابستگی‌ها

## نصب و اجرا در ویندوز PowerShell

از پوشه `backend` اجرا کن:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements-database.txt
```

ساخت دیتابیس از صفر با Migration:

```powershell
alembic upgrade head
```

اجرای تست‌ها:

```powershell
pytest -q
```

بررسی Migration فعلی:

```powershell
alembic current
```

برای ساخت فایل دیتابیس در مسیر دیگری، متغیر `DATABASE_URL` را قبل از اجرای Alembic تنظیم کن. نمونه:

```powershell
$env:DATABASE_URL = "sqlite:///./garantech_dev.db"
alembic upgrade head
```

## استفاده از مدل‌ها در Backend

از ریشه پوشه `backend`، مسیر import به شکل زیر است:

```python
from app.db.models import Customer, Device, RepairRequest
from app.db.session import make_engine, make_session_factory

engine = make_engine()
SessionLocal = make_session_factory(engine)
```

Backend مسئول منطق Repository، نرمال‌سازی شماره تلفن به E.164، تولید tracking_code تصادفی امن، deduplication و تراکنش ثبت درخواست است. این بسته صرفاً ستون `phone_number` را به‌صورت رشته ذخیره و یکتایی آن را اعمال می‌کند؛ اعتبارسنجی/نرمال‌سازی E.164 باید پیش از درج در Backend انجام شود.

## تصمیم‌های فیزیکی

- شناسه‌ها: `INTEGER PRIMARY KEY` با autoincrement در SQLite.
- زمان‌ها: `DateTime(timezone=True)` در مدل و مقدار پیش‌فرض UTC در Python. SQLite نوع timezone-aware بومی ندارد؛ در خواندن/نوشتن با SQLite باید رفتار timezone در لایه برنامه به UTC تفسیر/نرمال شود.
- شماره تلفن: ستون `TEXT` و ذخیره رشته E.164؛ UNIQUE.
- `brand`، `serial_number`، `cancelled_at` و `cancellation_reason` nullable هستند.
- وضعیت‌های مجاز از Data Model گرفته شده‌اند: REGISTERED، RECEIVED، INSPECTED، AWAITING_CUSTOMER_DECISION، READY_FOR_REPAIR، IN_REPAIR، COMPLETED، CANCELLED. مقدار پیش‌فرض REGISTERED است.
- وضعیت CANCELLED نیازمند `cancelled_at` است؛ این قید از IC-17 مدل داده پیروی می‌کند.
- قید مرکب `(device_id, customer_id)` تضمین می‌کند Device ارجاع‌شده متعلق به همان Customer درخواست باشد.
- ایندکس یکتای جزئی `(customer_id, serial_number) WHERE serial_number IS NOT NULL` چند NULL را مجاز می‌گذارد.

## نکات Integration

1. پیش از ادغام، Backend باید همین نام ستون‌ها را در Repository استفاده کند. نام فیلدهای API مثل `device_type` و `problem_description` می‌توانند در Schema/API به `category` و `initial_description` map شوند.
2. این Migration برای دیتابیس خالی است. اگر قبلاً فایل SQLite با جدول‌های قدیمی ساخته شده، آن را با این Migration روی همان فایل اجرا نکن؛ ابتدا از دیتابیس قبلی backup بگیر و یک فایل دیتابیس توسعه‌ای جدید بساز یا Migration تبدیل جداگانه بنویس.
3. چون پروژه فعلاً اسکلت Backend نداشت، این بسته ساختار پیشنهادی `backend/app/db` را مستقل آماده کرده است. قبل از ادغام در شاخه اصلی، Backend باید آن را در ساختار نهایی اپلیکیشن خود جای‌گذاری کند.
4. ORM modelها و Migration هر دو در این بسته نگهداری می‌شوند؛ پس از تغییر مدل‌ها، Migration جدید با `alembic revision --autogenerate -m "..."` ساخته و بازبینی شود.
5. در SQLite، فعال‌سازی FK فقط با تنظیمات مدل کافی نیست؛ `session.py` و `alembic/env.py` آن را برای هر اتصال فعال می‌کنند.

## خارج از محدوده این تحویل

API، Repository، normalization، تولید tracking_code، deduplication و منطق تراکنش ثبت درخواست در مسئولیت Backend باقی می‌مانند. جدول‌های Staff، StatusHistory و سایر موجودیت‌های مراحل بعدی در این Feature ایجاد نشده‌اند.
