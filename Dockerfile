FROM python:3.11.15-slim-bookworm
WORKDIR /project
COPY requirements-lock.txt .
RUN pip install --no-cache-dir -r requirements-lock.txt
COPY . .
ENV OPENMM_CPU_THREADS=2 OMP_NUM_THREADS=2
CMD ["python", "scripts/inspect_compute.py"]
