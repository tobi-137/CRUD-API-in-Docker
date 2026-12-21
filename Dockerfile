FROM python:3.11-slim AS build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=build /install /usr/local
COPY *.py ./
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3000"]