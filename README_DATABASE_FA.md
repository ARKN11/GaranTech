# راهنمای Backend و پایگاه داده GaranTech

این راهنما روش نصب، اجرای Backend، ساخت پایگاه داده، اجرای Migration و تست‌ها و مشاهده داده‌های ذخیره‌شده در Feature 01 را توضیح می‌دهد.

## ساختار پایگاه داده

پایگاه داده MVP از SQLite استفاده می‌کند و مدل‌های اصلی آن عبارت‌اند از:

- `customers`: اطلاعات مشتریان
- `devices`: اطلاعات دستگاه‌های متعلق به مشتریان
- `repair_requests`: درخواست‌های تعمیر و کد رهگیری
- `alembic_version`: نسخه Migration اعمال‌شده توسط Alembic

فایل پیش‌فرض دیتابیس `backend/garantech.db` است؛ این مسیر زمانی ایجاد می‌شود که دستورهای Backend را از پوشه `backend` اجرا کنید.

## پیش‌نیازها

- Python 3.14
- ابزار [uv](https://docs.astral.sh/uv/)
- Git Bash در ویندوز یا ترمینال معادل

## نصب و راه‌اندازی

تمام دستورهای این بخش از پوشه `backend` اجرا می‌شوند:

```bash
cd backend
uv sync --locked --dev
```

در صورت نیاز به تنظیمات محلی، فایل نمونه را کپی کنید:

```bash
cp .env.example .env
```

مقادیر پیش‌فرض برای اجرای محلی کافی‌اند. سپس Migrationها را اعمال کنید:

```bash
uv run alembic upgrade head
uv run alembic current
```

Backend را روی پورت مورد استفاده Frontend اجرا کنید:

```bash
uv run fastapi dev app/main.py --port 8067
```

- API: `http://localhost:8067`
- مستندات API: `http://localhost:8067/docs`
- Health Check: `http://localhost:8067/api/v1/health`

مقدار پیش‌فرض اتصال پایگاه داده:

```env
DATABASE_URL=sqlite:///./garantech.db
```

مسیر نسبی SQLite نسبت به پوشه کاری تفسیر می‌شود. برای اطمینان از استفاده از فایل درست، دستورهای Migration و اجرای Backend را از پوشه `backend` اجرا کنید.

## مشاهده داده‌های ذخیره‌شده با DB Browser for SQLite

برای مشاهده رکوردها بدون نوشتن SQL می‌توانید از ابزار رایگان [DB Browser for SQLite](https://sqlitebrowser.org/dl/) استفاده کنید.

1. ابتدا Backend را با `Ctrl + C` متوقف کنید تا اتصال نوشتن برنامه بسته شود.
2. DB Browser for SQLite را باز کنید.
3. از **Open Database** فایل `backend/garantech.db` را انتخاب کنید.
4. به تب **Browse Data** بروید.
5. از فهرست جدول‌ها، جدول موردنظر را انتخاب کنید:
   - `customers` برای مشتریان
   - `devices` برای دستگاه‌ها
   - `repair_requests` برای درخواست‌های تعمیر
6. برای مشاهده تغییرات ذخیره‌شده، در صورت نیاز دیتابیس را دوباره باز کنید.

برای حذف یا ویرایش یک رکورد، ردیف موردنظر را انتخاب و از ابزارهای DB Browser استفاده کنید؛ سپس برای ثبت تغییرات روی **Write Changes** کلیک کنید. پیش از حذف یا ویرایش داده‌ها، از فایل دیتابیس یک نسخه پشتیبان تهیه کنید.

**نکته مهم درباره قفل SQLite:** SQLite هم‌زمانی نوشتن محدودی دارد. هنگام کار با برنامه، DB Browser را روی همان فایل باز و در حالت ویرایش نگه ندارید. برای جلوگیری از خطای `database is locked`، ابتدا Backend را متوقف کنید، دیتابیس را بررسی کنید، DB Browser را کاملاً ببندید و سپس Backend را دوباره اجرا کنید.

## مشاهده داده‌ها با sqlite3 (اختیاری)

اگر ابزار خط فرمان `sqlite3` نصب است، از پوشه `backend` اجرا کنید:

```bash
sqlite3 garantech.db
.tables
SELECT * FROM customers;
SELECT * FROM devices;
SELECT * FROM repair_requests;
.quit
```

## ساختار پیاده‌سازی Database

- `app/infrastructure/database/base.py`: پایه مدل‌های SQLAlchemy
- `app/infrastructure/database/models.py`: مدل‌های ORM
- `app/infrastructure/database/session.py`: Engine و Session Factory و فعال‌سازی Foreign Key در SQLite
- `app/infrastructure/database/repositories.py`: پیاده‌سازی Repositoryها
- `app/infrastructure/database/unit_of_work.py`: مدیریت Session و تراکنش مشترک
- `alembic/`: تنظیمات و Migrationها
- `tests/`: تست‌های Domain، API، Constraint، Migration و Integration

## قرارداد داده و تراکنش

- شماره تلفن پیش از جست‌وجو و ذخیره‌سازی نرمال می‌شود.
- مشتری موجود با همان شماره تماس دوباره استفاده می‌شود.
- دستگاه دارای شماره سریال با ترکیب مشتری و شماره سریال شناسایی می‌شود.
- دستگاه بدون شماره سریال می‌تواند به‌عنوان رکورد جدید ثبت شود.
- تعارض مشخصات دستگاه دارای سریال با خطای Conflict مدیریت می‌شود.
- فیلد Domain با نام `problem_description` در ستون `initial_description` ذخیره می‌شود.
- ایجاد مشتری، دستگاه و درخواست در یک Unit of Work و تراکنش انجام می‌شود؛ خطا پیش از Commit باعث Rollback می‌شود.
- کد رهگیری در پایگاه داده یکتا است و برخورد احتمالی با قید یکتایی دوباره تلاش می‌شود.

## تست و کنترل کیفیت

از پوشه `backend`:

```bash
uv run ruff check .
uv run mypy app
uv run pytest -q
```

همین بررسی‌ها در GitHub Actions برای تغییرات Backend اجرا می‌شوند.

## محدودیت‌ها

- این نسخه از SQLite برای محیط توسعه و MVP استفاده می‌کند.
- SQLite نوع timezone-aware بومی ندارد؛ مقادیر زمان در لایه دسترسی داده به‌صورت UTC مدیریت می‌شوند.
- برای مهاجرت به PostgreSQL باید درایور مناسب به وابستگی‌های پروژه افزوده و تنظیمات اتصال و Migration بررسی شوند.
