FROM node:24-bookworm-slim AS node-runtime

FROM python:3.12-slim-bookworm

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY --from=node-runtime /usr/local/bin/node /usr/local/bin/node
COPY --from=node-runtime /usr/local/lib/node_modules /usr/local/lib/node_modules

RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && apt-get update \
    && apt-get install -y --no-install-recommends git nginx \
    && rm -rf /var/lib/apt/lists/*

# Build with the repository root as context. Only the package and demo inputs
# listed in Dockerfile.dockerignore are sent to the builder.
COPY pyproject.toml README.md LICENSE /opt/safrs/
COPY safrs /opt/safrs/safrs
COPY examples/docker_fastapi_demo/backend/requirements.txt /app/backend/requirements.txt
RUN python -m pip install --no-cache-dir '/opt/safrs[fastapi]' -r /app/backend/requirements.txt \
    && python -m pip check

WORKDIR /app/frontend
COPY examples/docker_fastapi_demo/frontend/package*.json ./
RUN npm ci --no-audit --no-fund

WORKDIR /app
COPY examples/docker_fastapi_demo/backend /app/backend
COPY examples/docker_fastapi_demo/examples /app/examples
COPY examples/docker_fastapi_demo/frontend /app/frontend
COPY examples/docker_fastapi_demo/reference /app/reference
COPY examples/docker_fastapi_demo/site /usr/share/nginx/html
COPY examples/docker_fastapi_demo/vendor/safrs-jsonapi-client /app/vendor/safrs-jsonapi-client
COPY examples/docker_fastapi_demo/nginx.conf /etc/nginx/sites-enabled/default
COPY examples/docker_fastapi_demo/entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

EXPOSE 80

CMD ["/app/entrypoint.sh"]
