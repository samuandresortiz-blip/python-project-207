# Imagen para desplegar en Render. No hace falta modificarla: el build llama a `make build`,
# el arranque llama a `make render-start`, y todo lo que cambia en los pasos vive en el Makefile.
FROM python:3.14-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends make nodejs npm postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

COPY . .
RUN make build

CMD ["make", "render-start"]
