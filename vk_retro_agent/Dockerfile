FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default command uses module entrypoint; pass args as needed
ENTRYPOINT ["python", "-m", "vk_retro_agent"]
CMD ["--dry-run", "--sources", "sources.yaml", "--state", "state.json"]

