FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# Install system libraries required for building some Python packages
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential \
       libpq-dev \
       libjpeg-dev \
       zlib1g-dev \
       libopenjp2-7-dev \
       libtiff5-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy package manifests first for layer caching
COPY requirement.txt /app/requirement.txt

RUN pip install --upgrade pip setuptools wheel
RUN pip install -r requirement.txt

# Copy project
COPY . /app

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
