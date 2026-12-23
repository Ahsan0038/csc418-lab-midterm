FROM python:3.12-slim

WORKDIR /app

ENV DATA_DIR=/data
ENV PORT=5000
ENV PYTHONUNBUFFERED=1

COPY portal.py index.html test_portal.py ./

RUN mkdir -p /data

EXPOSE 5000

CMD ["python", "portal.py"]