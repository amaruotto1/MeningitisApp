# ---------------------------------------------------- #
# ---------------- STAGE 1: BUILDER ------------------ # 
# ---------------------------------------------------- #
FROM cgr.dev/chainguard/python:latest-dev AS builder

# Working directory and requirements copy
WORKDIR /app

RUN mkdir -p /app/logs

COPY requirements.txt .

RUN ["python", "-m", "pip", "install", "--no-cache-dir", "-r", "requirements.txt"]

# ---------------------------------------------------- #
# ------------------ STAGE 2: FINAL ------------------ #
# ---------------------------------------------------- #
FROM cgr.dev/chainguard/python:latest

# Working directory and requirements copy
WORKDIR /app

COPY --from=builder /home/nonroot/.local /home/nonroot/.local
COPY --from=builder --chown=nonroot:nonroot /app/logs /app/logs

ENV PATH="/home/nonroot/.local/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Software file copy
COPY --chown=nonroot:nonroot data /app/data
COPY --chown=nonroot:nonroot models /app/models
COPY --chown=nonroot:nonroot meningitis_app.py /app/meningitis_app.py
COPY --chown=nonroot:nonroot meningitis_classifier.py /app/meningitis_classifier.py

# Streamlit default port exposed
EXPOSE 8501

# Streamlit Ingress point 
ENTRYPOINT ["streamlit", "run"]
CMD ["meningitis_app.py"]