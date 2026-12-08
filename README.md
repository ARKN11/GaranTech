# GaranTech

### سامانه مدیریت گارانتی و تعمیرات موبایل و لپ‌تاپ

GaranTech یک سامانه وب برای مدیریت فرایند گارانتی و تعمیرات دستگاه‌های موبایل و لپ‌تاپ است. این پروژه در چارچوب درس **آزمایشگاه مهندسی نرم‌افزار** و به‌صورت تیمی توسعه داده می‌شود.

## وضعیت فعلی پروژه

در نسخه فعلی، قابلیت **ثبت درخواست تعمیر (Feature 01)** به‌صورت سرتاسری پیاده‌سازی شده است: کاربر فرم فرانت‌اند را تکمیل می‌کند، درخواست از طریق API به Backend ارسال می‌شود و اطلاعات مشتری، دستگاه و درخواست در پایگاه داده SQLite ذخیره می‌شوند. قابلیت‌های دیگر سامانه در اسناد تحلیل و طراحی تعریف شده‌اند و نباید با قابلیت‌های پیاده‌سازی‌شده اشتباه گرفته شوند.

## قابلیت پیاده‌سازی‌شده

- ثبت درخواست تعمیر برای موبایل و لپ‌تاپ
- اعتبارسنجی اطلاعات ورودی در فرانت‌اند و Backend
- ایجاد یا استفاده مجدد از مشتری و دستگاه طبق قواعد Feature 01
- تولید کد رهگیری و ثبت درخواست با وضعیت اولیه `REGISTERED`
- ذخیره اتمیک داده‌ها با SQLAlchemy و Unit of Work
- مدیریت خطاهای اعتبارسنجی، تعارض و خطاهای پایگاه داده
- تست‌های واحد، یکپارچگی، API و Migration برای Backend و تست‌های فرانت‌اند

## فناوری‌ها

| بخش | فناوری |
|---|---|
| Backend | Python 3.14، FastAPI |
| معماری Backend | Modular Monolith با لایه‌های Presentation، Application، Domain و Infrastructure |
| ORM و دسترسی داده | SQLAlchemy 2 |
| Migration | Alembic |
| پایگاه داده MVP | SQLite |
| Frontend | HTML، CSS و JavaScript بدون فریم‌ورک |
| تست Backend | pytest، Ruff و MyPy |
| تست Frontend | Node.js و npm |

## راه‌اندازی سریع در محیط توسعه

پیش‌نیازها: Python 3.14، [uv](https://docs.astral.sh/uv/)، و Node.js برای اجرای تست‌های Frontend.

### ۱. اجرای Backend

در Git Bash و ترمینال اول:

```bash
cd backend
uv sync --locked --dev
uv run alembic upgrade head
uv run fastapi dev app/main.py --port 8067
```

API روی `http://localhost:8067` اجرا می‌شود. مستندات تعاملی API در `http://localhost:8067/docs` و Health Check در `http://localhost:8067/api/v1/health` در دسترس است.

### ۲. اجرای Frontend

در ترمینال دوم، از ریشه مخزن:

```bash
cd frontend
python -m http.server 5173
```

سپس `http://localhost:5173` را در مرورگر باز کنید. فرانت‌اند در حالت واقعی به Backend روی پورت 8067 متصل می‌شود.

### ۳. اجرای تست‌ها

Backend، از پوشه `backend`:

```bash
uv run ruff check .
uv run mypy app
uv run pytest -q
```

Frontend، از پوشه `frontend`:

```bash
npm test
```

راهنمای جزئیات پایگاه داده، Migration، تست و مشاهده رکوردهای ذخیره‌شده در [راهنمای پایگاه داده](README_DATABASE_FA.md) آمده است. راهنمای اختصاصی Frontend نیز در [frontend/README.md](frontend/README.md) قرار دارد.

## مستندات تحلیل و طراحی

### تحلیل نیازمندی‌ها
1. [سند نیازمندی‌های نرم‌افزار (SRS)](docs/srs.md)
2. [مستند موارد کاربرد (Use Cases)](docs/usecases.md)
3. [نمودار فعالیت (Activity Diagram)](docs/activity-diagram.md)

### طراحی
4. [مدل داده منطقی](docs/design/data-model.md)
5. [نمودار موجودیت‌ـ‌رابطه (ERD)](docs/design/erd.md)
6. [نمودار کلاس UML](docs/design/class-diagram.md)
7. [وایرفریم‌های رابط کاربری](docs/design/ui-wireframes/README.md)
8. [مستندات معماری](docs/design/architecture/README.md)
9. [سناریوی سرتاسری و سناریوی خطا](docs/design/end-to-end-scenario.md)
10. [قراردادهای Feature](docs/features/README.md)
11. [سناریوهای پذیرش Gherkin](docs/features/)

این اسناد دامنه کلی و قابلیت‌های هدف سامانه را توصیف می‌کنند؛ وجود یک قابلیت در سند به‌تنهایی به معنی پیاده‌سازی آن در نسخه فعلی نیست.

## محدوده نسخه فعلی

تمرکز پیاده‌سازی فعلی بر ثبت درخواست تعمیر (Feature 01) است. پیگیری درخواست، احراز هویت کارکنان، کارشناسی، پیشنهاد هزینه، مدیریت تعمیر و سایر فرایندهای تعریف‌شده در اسناد، در این نسخه به‌عنوان قابلیت‌های تکمیل‌شده معرفی نمی‌شوند.

## اعضای تیم

**نام تیم:** توکیو (Tokyo)

| ردیف | نام و نام خانوادگی |
|---:|---|
| ۱ | آرش فرهادی‌راد |
| ۲ | طاها رزم‌آذر |
| ۳ | امیررضا کردنائیج |

## مخزن

[مشاهده مخزن GaranTech در GitHub](https://github.com/ARKN11/GaranTech)
