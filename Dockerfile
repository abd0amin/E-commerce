
FROM python:3.10-slim

# 2. إعدادات بايثون لضمان رؤية الـ Logs فوراً ومنع إنشاء ملفات مؤقتة
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 3. تحديد مكان العمل (فولدر المشروع جوه الحاوية)
WORKDIR /app

# 4. تثبيت مكتبات النظام الضرورية جداً
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*


COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt


COPY . /app/


CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]