# تحویل بخش Database — Feature 01 (GaranTech)

این بسته بر اساس `docs/design/data-model.md`، قرارداد `docs/features/feature-01-submit-repair-request.md` و تصمیم SQLite برای MVP آماده شده است. نام ستون‌ها مطابق قرارداد Backend است: `category`، `initial_description` و `current_status`.

## محتویات

- `backend/app/infrastructure/database/base.py`: کلاس پایه SQLAlchemy 2
- `backend/app/infrastructure/database/models.py`: مدل‌های Customer، Device و RepairRequest
- `backend/app/infrastructure/database/session.py`: ساخت Engine و فعال‌سازی Foreign Key در هر اتصال SQLite
- `backend/alembic/`: تنظیمات و Migration اولیه
- `backend/tests/`: تست Constraintها و Migration
- `backend/requirements-database.txt`: وابستگی‌های مستقل بخش Database

## نصب وابستگی‌ها

برای اجرای مستقل همین PR، از پوشه `backend` اجرا کن:

```bash
python -m pip install -r requirements-database.txt
```

پس از ادغام Backend Bootstrap و استفاده از `pyproject.toml` مشترک پروژه، روش پیشنهادی نصب و همگام‌سازی محیط این است:

```bash
uv sync --dev
```

## ساخت دیتابیس و اجرای Migration

تمام دستورات زیر باید از پوشه `backend` اجرا شوند. Migration فعلی برای دیتابیس خالی طراحی شده است:

```bash
uv run alembic upgrade head
uv run alembic current
```

برای اجرای مستقل با نصب pip نیز می‌توان از `alembic upgrade head` و `alembic current` استفاده کرد.

## اجرای تست‌ها

```bash
uv run pytest -q
```

در نصب مستقل pip:

```bash
pytest -q
```

تست‌ها هم Constraintهای ORM/SQLite و هم اجرای واقعی Alembic Migration روی یک دیتابیس موقت را بررسی می‌کنند.

## تنظیمات

برنامه و Alembic هر دو از `DATABASE_URL` در Settings مشترک استفاده می‌کنند. مقدار پیش‌فرض:

```env
DATABASE_URL=sqlite:///./garantech.db
```

مسیر نسبی SQLite نسبت به پوشه کاری زمان اجرای دستور تفسیر می‌شود؛ بنابراین اجرای دستورات از پوشه `backend` باعث می‌شود فایل دیتابیس در همان پوشه ساخته شود.

تنظیمات CORS نیز در Settings تعریف شده‌اند و مقدار پیش‌فرض آن‌ها برای Frontend محلی شامل این دو Origin است:

- `http://localhost:5173`
- `http://127.0.0.1:5173`

برای محیط‌های دیگر، `CORS_ORIGINS` را به‌صورت JSON list در متغیر محیطی یا فایل `.env` تنظیم کن.

## استفاده از مدل‌ها در Backend

Importها از ریشه پوشه `backend`:

```python
from app.infrastructure.database.models import Customer, Device, RepairRequest
from app.infrastructure.database.session import make_engine, make_session_factory

engine = make_engine()
SessionLocal = make_session_factory(engine)
```

Backend مسئول Repositoryها، نرمال‌سازی شماره تلفن به E.164، تولید tracking_code تصادفی امن، deduplication و مدیریت تراکنش ثبت درخواست است. این بسته صرفاً ساختار ذخیره‌سازی و Constraintهای دیتابیس را فراهم می‌کند.

## تصمیم‌های فیزیکی و یکپارچگی

- شناسه‌ها: `INTEGER PRIMARY KEY` با autoincrement در SQLite.
- شماره تلفن: ستون `TEXT`، ذخیره رشته E.164 و دارای قید UNIQUE.
- `brand`، `serial_number`، `cancelled_at` و `cancellation_reason` nullable هستند.
- وضعیت‌های مجاز: REGISTERED، RECEIVED، INSPECTED، AWAITING_CUSTOMER_DECISION، READY_FOR_REPAIR، IN_REPAIR، COMPLETED و CANCELLED.
- وضعیت CANCELLED نیازمند `cancelled_at` است.
- قید مرکب `(device_id, customer_id)` تضمین می‌کند Device ارجاع‌شده متعلق به همان Customer درخواست باشد.
- ایندکس یکتای جزئی `(customer_id, serial_number) WHERE serial_number IS NOT NULL` چند مقدار NULL را مجاز می‌گذارد.
- فعال‌سازی Foreign Key در SQLite هم در Engine برنامه و هم در اتصال Alembic انجام می‌شود.

SQLite نوع timezone-aware بومی ندارد؛ ممکن است مقدار `DateTime(timezone=True)` پس از خواندن از SQLite بدون tzinfo برگردد. Repository هنگام تبدیل ORM به Domain باید چنین مقادیری را UTC تفسیر کند و در ورودی‌ها نیز datetimeهای UTC-aware بگیرد.

## نکات Integration

1. نام فیلدهای API مثل `device_type` و `problem_description` در Repository به ستون‌های `category` و `initial_description` نگاشت می‌شوند.
2. Migration برای دیتابیس خالی است. اگر فایل SQLite قدیمی با ساختار متفاوت وجود دارد، قبل از اجرای Migration از آن Backup بگیر و از دیتابیس توسعه‌ای جدید استفاده کن یا Migration تبدیل جداگانه بنویس.
3. Repository و Unit of Work در مسئولیت لایه Backend هستند و در این بسته پیاده‌سازی نشده‌اند.
4. پس از تغییر مدل‌ها، Migration جدید با `alembic revision --autogenerate -m "..."` ساخته و حتماً بازبینی شود.
5. عملیات ایجاد/بازیابی Customer، Device و ایجاد RepairRequest باید در یک تراکنش اتمیک انجام شود.

## خارج از محدوده این تحویل

API، Repository، normalization، تولید tracking_code، deduplication و منطق تراکنش ثبت درخواست در مسئولیت Backend باقی می‌مانند. جدول‌های Staff، StatusHistory و سایر موجودیت‌های مراحل بعدی در این Feature ایجاد نشده‌اند.
