FROM python:3.15@sha256:d7b6a37ac99f6b70421289ab39653d5afa3442dbf8da38fe9da1faed005561d8
RUN groupadd --gid 10001 group1 \
    && useradd --uid 10001 --gid group1 --create-home user1
WORKDIR /app
COPY requirements.txt .
RUN pip install --only-binary :all: --require-hashes --no-cache-dir -r requirements.txt
COPY project.py .
COPY hivebox.py .
USER 10001:10001
CMD ["python", "-m", "flask", "--app", "./hivebox.py", "run", "--host=0.0.0.0"]
