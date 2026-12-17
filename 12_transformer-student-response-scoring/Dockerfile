FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml .
COPY aes ./aes
RUN pip install --no-cache-dir .
RUN useradd --create-home appuser
USER appuser
ENTRYPOINT ["python", "-m", "aes.predict"]
