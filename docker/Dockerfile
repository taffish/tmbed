ARG PYTHON_IMAGE=python:3.11.13-slim-bookworm

FROM ${PYTHON_IMAGE} AS builder

ARG TARGETARCH
ARG TMBED_VERSION=1.0.2
ARG TMBED_COMMIT=e87e5dd49738766ad3952fe043c25996827c056d
ARG TMBED_SOURCE_URL=https://github.com/BernhoferM/TMbed/archive/refs/tags/v1.0.2.tar.gz
ARG TMBED_SOURCE_SHA256=526f3d5c7714fe3049d77b41574a2f0b830c8c8e5aceddff20be2e3dfd0bebe7
ARG TORCH_VERSION=2.7.0

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONNOUSERSITE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DEFAULT_TIMEOUT=120 \
    PIP_RETRIES=5

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    mkdir -p /opt/tmbed/source /opt/tmbed/share/doc/tmbed /opt/tmbed/share/testdata; \
    curl -fL --retry 8 --retry-delay 5 --connect-timeout 30 \
        "${TMBED_SOURCE_URL}" -o /tmp/tmbed-source.tar.gz; \
    echo "${TMBED_SOURCE_SHA256}  /tmp/tmbed-source.tar.gz" | sha256sum -c -; \
    tar -xzf /tmp/tmbed-source.tar.gz -C /opt/tmbed/source --strip-components=1; \
    test "$(python -c 'import tomllib; print(tomllib.load(open("/opt/tmbed/source/pyproject.toml", "rb"))["project"]["version"])')" = "${TMBED_VERSION}"; \
    cp /opt/tmbed/source/LICENSE /opt/tmbed/share/doc/tmbed/UPSTREAM-LICENSE; \
    cp /opt/tmbed/source/README.md /opt/tmbed/share/doc/tmbed/UPSTREAM-README.md; \
    cp \
        /opt/tmbed/source/examples/sample.fasta \
        /opt/tmbed/source/examples/sample.h5 \
        /opt/tmbed/source/examples/sample.pred \
        /opt/tmbed/share/testdata/; \
    { \
      printf "upstream_repo=https://github.com/BernhoferM/TMbed\n"; \
      printf "upstream_tag=v%s\n" "${TMBED_VERSION}"; \
      printf "upstream_version=%s\n" "${TMBED_VERSION}"; \
      printf "upstream_commit=%s\n" "${TMBED_COMMIT}"; \
      printf "source_url=%s\n" "${TMBED_SOURCE_URL}"; \
      printf "source_sha256=%s\n" "${TMBED_SOURCE_SHA256}"; \
      printf "prot_t5_model=Rostlab/prot_t5_xl_half_uniref50-enc\n"; \
      printf "model_boundary=External; not redistributed in this image. Use tmbed download/embed/predict with --model-dir.\n"; \
      printf "platform_note=linux/amd64 includes PyTorch CUDA 12.8; linux/arm64 uses native CPU PyTorch.\n"; \
    } > /opt/tmbed/share/doc/tmbed/source.txt; \
    rm -f /tmp/tmbed-source.tar.gz

COPY docker/python-requirements.txt /tmp/tmbed-python-requirements.txt

RUN --mount=type=cache,target=/root/.cache/pip set -eux; \
    export PIP_NO_CACHE_DIR=off; \
    python -m pip install --upgrade \
        "pip==25.1.1" \
        "setuptools==80.9.0" \
        "wheel==0.45.1"; \
    case "${TARGETARCH}" in \
      amd64) \
        python -m pip install \
          --index-url https://download.pytorch.org/whl/cu128 \
          "torch==${TORCH_VERSION}+cu128" \
        ;; \
      arm64) \
        python -m pip install \
          --index-url https://download.pytorch.org/whl/cpu \
          "torch==${TORCH_VERSION}+cpu" \
        ;; \
      *) \
        echo "unsupported TARGETARCH: ${TARGETARCH}" >&2; \
        exit 1 \
        ;; \
    esac; \
    python -m pip install --prefer-binary \
        --requirement /tmp/tmbed-python-requirements.txt; \
    mkdir -p /tmp/tmbed-wheel; \
    python -m pip wheel \
        --no-deps \
        --no-build-isolation \
        --wheel-dir /tmp/tmbed-wheel \
        /opt/tmbed/source; \
    python -m pip install --no-deps /tmp/tmbed-wheel/tmbed-${TMBED_VERSION}-py3-none-any.whl; \
    python -m pip check; \
    rm -rf \
        /opt/tmbed/source \
        /tmp/* \
        /usr/local/lib/python3.11/site-packages/pip \
        /usr/local/lib/python3.11/site-packages/pip-*.dist-info \
        /usr/local/lib/python3.11/site-packages/setuptools_scm \
        /usr/local/lib/python3.11/site-packages/setuptools_scm-*.dist-info \
        /usr/local/lib/python3.11/site-packages/wheel \
        /usr/local/lib/python3.11/site-packages/wheel-*.dist-info \
        /usr/local/lib/python3.11/site-packages/torch/include \
        /usr/local/lib/python3.11/site-packages/torch/share/cmake \
        /usr/local/lib/python3.11/site-packages/nvidia/*/include; \
    rm -f \
        /usr/local/bin/pip \
        /usr/local/bin/pip3 \
        /usr/local/bin/pip3.11 \
        /usr/local/bin/wheel; \
    if [ "${TARGETARCH}" = arm64 ]; then \
        rm -rf \
          /usr/local/lib/python3.11/site-packages/setuptools \
          /usr/local/lib/python3.11/site-packages/setuptools-*.dist-info \
          /usr/local/lib/python3.11/site-packages/pkg_resources \
          /usr/local/lib/python3.11/site-packages/_distutils_hack \
          /usr/local/lib/python3.11/site-packages/distutils-precedence.pth; \
    fi; \
    find /usr/local/lib/python3.11/site-packages \
        -type d \( -name test -o -name tests \) \
        -prune -exec rm -rf '{}' +; \
    find /usr/local/lib/python3.11/site-packages \
        -type d \( -name '__pycache__' -o -name '.pytest_cache' \) \
        -prune -exec rm -rf '{}' +; \
    find /usr/local/lib/python3.11/site-packages \
        -type f \( -name '*.pyc' -o -name '*.pyo' -o -name '*.a' \) -delete; \
    python -c 'import importlib.metadata as m; print("\n".join(sorted({f"{d.metadata['\''Name'\'']}=={d.version}" for d in m.distributions() if d.metadata['\''Name'\'']})))' \
        > /opt/tmbed/share/doc/tmbed/python-packages.txt

FROM ${PYTHON_IMAGE}

ARG TARGETARCH

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONNOUSERSITE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    CUBLAS_WORKSPACE_CONFIG=:4096:8 \
    TOKENIZERS_PARALLELISM=false

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        libgomp1; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local /usr/local
COPY --from=builder /opt/tmbed /opt/tmbed
COPY LICENSE /opt/tmbed/share/doc/tmbed/TAFFISH-LICENSE
COPY docker/tmbed-smoke.py /opt/tmbed/share/testdata/tmbed-smoke.py

RUN set -eux; \
    chmod 0755 /opt/tmbed/share/testdata/tmbed-smoke.py; \
    rm -rf \
        /usr/local/lib/python3.11/site-packages/pip \
        /usr/local/lib/python3.11/site-packages/pip-*.dist-info \
        /usr/local/lib/python3.11/site-packages/setuptools_scm \
        /usr/local/lib/python3.11/site-packages/setuptools_scm-*.dist-info \
        /usr/local/lib/python3.11/site-packages/wheel \
        /usr/local/lib/python3.11/site-packages/wheel-*.dist-info; \
    rm -f \
        /usr/local/bin/pip \
        /usr/local/bin/pip3 \
        /usr/local/bin/pip3.11 \
        /usr/local/bin/wheel; \
    if [ "${TARGETARCH}" = arm64 ]; then \
        rm -rf \
          /usr/local/lib/python3.11/site-packages/setuptools \
          /usr/local/lib/python3.11/site-packages/setuptools-*.dist-info \
          /usr/local/lib/python3.11/site-packages/pkg_resources \
          /usr/local/lib/python3.11/site-packages/_distutils_hack \
          /usr/local/lib/python3.11/site-packages/distutils-precedence.pth; \
    fi; \
    find /usr/local/lib/python3.11/site-packages \
        -type d \( -name test -o -name tests \) \
        -prune -exec rm -rf '{}' +; \
    python /opt/tmbed/share/testdata/tmbed-smoke.py identity; \
    tmbed --help 2>&1 | grep -F "Transmembrane protein predictor using embeddings" >/dev/null; \
    tmbed download --help 2>&1 | grep -F -- "--model-dir" >/dev/null; \
    tmbed embed --help 2>&1 | grep -F -- "--embeddings" >/dev/null; \
    tmbed predict --help 2>&1 | grep -F -- "--out-format" >/dev/null; \
    : > /tmp/tmbed-ldd.txt; \
    find \
        /usr/local/lib/python3.11/site-packages/h5py \
        /usr/local/lib/python3.11/site-packages/sentencepiece \
        /usr/local/lib/python3.11/site-packages/torch \
        -type f -name '*.so' -exec ldd '{}' \; >> /tmp/tmbed-ldd.txt 2>&1; \
    if grep -F "not found" /tmp/tmbed-ldd.txt \
        | grep -Fv "libcuda.so.1 => not found"; then exit 1; fi; \
    rm -rf /tmp/tmbed-ldd.txt /root/.cache /tmp/torchinductor_root

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=tmbed

LABEL org.opencontainers.image.title="TAFFISH TMbed" \
      org.opencontainers.image.description="TMbed 1.0.2 transmembrane topology prediction runtime" \
      org.opencontainers.image.source="https://github.com/taffish/tmbed" \
      org.opencontainers.image.licenses="Apache-2.0"
