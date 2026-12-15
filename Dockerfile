FROM python:3.14@sha256:a2f0ffaafb5db81c0583026054d9290ef210a6bd614acad35ea483fea0cbcab2
RUN groupadd --gid 10001 group1 \
    && useradd --uid 10001 --gid group1 --create-home user1
WORKDIR /app
COPY requirements.txt .
RUN pip install --only-binary :all: --require-hashes --no-cache-dir -r requirements.txt
COPY project.py .
COPY hivebox.py .
USER 10001:10001
CMD ["python", "-m", "flask", "--app", "./hivebox.py", "run", "--host=0.0.0.0"]
