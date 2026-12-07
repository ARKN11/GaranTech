# تحویل بخش Database — Feature 01 (GaranTech)

این بخش اکنون علاوه بر مدل‌ها و Migration، پیاده‌سازی SQLAlchemy برای Repositoryها و Unit of Work را نیز در بر می‌گیرد.

## ساختار

- `backend/app/infrastructure/database/base.py`: کلاس پایه SQLAlchemy 2
- `backend/app/infrastructure/database/models.py`: مدل‌های Customer، Device و RepairRequest
- `backend/app/infrastructure/database/session.py`: ساخت Engine و Session Factory و فعال‌سازی Foreign Key در SQLite
- `backend/app/infrastructure/database/repositories.py`: تبدیل Entityهای Domain به مدل‌های ORM و برعکس
- `backend/app/infrastructure/database/unit_of_work.py`: مدیریت یک Session و تراکنش مشترک برای سه Repository
- `backend/alembic/`: تنظیمات و Migration اولیه
- `backend/tests/`: تست‌های Domain، API، Constraint، Migration و Integration

## نصب و راه‌اندازی

تمام دستورات از پوشه `backend` اجرا می‌شوند:

```bash
uv sync --dev
cp .env.example .env
uv run alembic upgrade head
uv run fastapi dev app/main.py --port 8067
```

**پورت Backend در محیط توسعه GaranTech برابر 8067 است.** پورت‌های پیش‌فرض 8000 و 8001 در محیط توسعه فعلی قابل استفاده نبودند؛ بنابراین هنگام اجرای محلی، گزینه `--port 8067` را حذف نکنید. این پورت با مقدار `API_BASE_URL` در Frontend هماهنگ است:

```text
http://localhost:8067
```

برای بررسی در دسترس بودن API می‌توانید این نشانی را باز کنید:

```text
http://localhost:8067/health
```

مقدار پیش‌فرض دیتابیس SQLite است:

```env
DATABASE_URL=sqlite:///./garantech.db
```

مسیر نسبی SQLite نسبت به پوشه کاری تفسیر می‌شود. اجرای دستورات از پوشه `backend` فایل دیتابیس را در همان پوشه می‌سازد.

## قرارداد Repositoryها

- شماره تلفن با Value Object لایه Domain به E.164 تبدیل می‌شود و سپس CustomerRepository با مقدار canonical جست‌وجو می‌کند.
- Customer موجود با همان شماره تلفن استفاده می‌شود و نام ثبت‌شده قبلی تغییر نمی‌کند.
- Device فقط برای ترکیب Customer و Serial Number موجود بازیابی می‌شود.
- Device بدون Serial Number همیشه یک رکورد جدید است.
- اطلاعات متفاوت برای Serial Number ثبت‌شده باعث خطای Conflict می‌شود.
- فیلد Domain با نام `problem_description` به ستون `initial_description` نگاشت می‌شود.
- `DeviceCategory` و `RepairRequestStatus` به مقدار رشته‌ای ذخیره می‌شوند.
- زمان‌های naive برگشتی SQLite به‌عنوان UTC تفسیر و در Domain به datetime آگاه از timezone تبدیل می‌شوند.

## تراکنش و کد رهگیری

هر اجرای Use Case یک Unit of Work جدید و یک Session مشترک برای تمام Repositoryها می‌سازد. Customer، Device و RepairRequest در یک تراکنش ذخیره می‌شوند؛ هر خطا پیش از Commit باعث Rollback می‌شود.

اگر کد رهگیری تولیدشده به‌علت برخورد تصادفی با قید یکتایی دیتابیس مواجه شود، کل تراکنش Rollback شده و Use Case با Unit of Work جدید حداکثر سه بار تلاش می‌کند. پس از اتمام تلاش‌ها، خطای موقت قابل‌نمایش به API برگردانده می‌شود.

## Migration

برای دیتابیس خالی:

```bash
uv run alembic upgrade head
uv run alembic current
```

Migration اولیه برای دیتابیس خالی طراحی شده است. پیش از استفاده از فایل دیتابیس قدیمی، از آن Backup بگیر و ساختار آن را با Migrationها تطبیق بده.

## تست و کنترل کیفیت

```bash
uv run ruff check .
uv run mypy app
uv run pytest -q
```

GitHub Actions نیز همین سه بررسی را برای تغییرات Backend اجرا می‌کند.

## یکپارچگی و محدودیت‌ها

- قید یکتایی شماره تلفن Customer و tracking code در دیتابیس enforce می‌شود.
- ایندکس یکتای جزئی روی `(customer_id, serial_number)` فقط برای Serial Number غیر NULL اعمال می‌شود.
- Foreign Key مرکب تضمین می‌کند Device متعلق به Customer همان درخواست باشد.
- SQLite نوع timezone-aware بومی ندارد؛ Repository مقدار naive را UTC تفسیر می‌کند.
- مقدار `DATABASE_URL` باید با درایور نصب‌شده SQLAlchemy سازگار باشد. برای استفاده از PostgreSQL باید درایور مناسب آن جداگانه به وابستگی‌های پروژه افزوده شود.
