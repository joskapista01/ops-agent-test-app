FROM python:3.15-alpine@sha256:13776e2caf0d34b5e76aedb7cec8682d4912b694e2cfda15ec7391124c1d211b
LABEL org.opencontainers.image.source=https://github.com/joskapista01/ops-agent-test-app
COPY src/ /app/
USER 65534
EXPOSE 8080
CMD ["python", "/app/app.py"]
