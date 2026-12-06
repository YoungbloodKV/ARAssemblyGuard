FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
COPY requirements.txt .
COPY THIRD_PARTY_NOTICES.md .
RUN pip install --no-cache-dir -r requirements.txt
COPY Backend ./Backend
COPY Scripts ./Scripts
COPY Frontend/studio/dist ./Frontend/studio/dist
COPY Dataset ./Dataset
COPY Evaluation ./Evaluation
COPY Results ./Results
RUN mkdir -p Reports Saved/Studio && useradd --uid 10001 --create-home studio && chown -R studio:studio Reports Results Saved
ENV AAG_DEPLOYMENT=public AAG_ENABLE_GENERATION=0
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 CMD ["python", "-m", "Backend.healthcheck"]
USER studio
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "Backend.studio:app", "--host", "0.0.0.0", "--port", "8000"]
