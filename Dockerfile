FROM python:3.13-alpine@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e
LABEL org.opencontainers.image.source=https://github.com/joskapista01/ops-agent-test-app
COPY src/ /app/
USER 65534
EXPOSE 8080
CMD ["python", "/app/app.py"]
