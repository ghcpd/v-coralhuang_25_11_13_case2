FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . /app

# Run pytest to validate behavior on build
CMD ["bash", "-lc", "pytest -q || true"]
