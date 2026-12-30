FROM python:3.12-slim
WORKDIR /app
RUN useradd -m appuser
COPY pyproject.toml ./
COPY pharmafin ./pharmafin
COPY prompts ./prompts
RUN pip install --no-cache-dir ".[azure]"
USER appuser
EXPOSE 8000
CMD ["uvicorn", "pharmafin.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
