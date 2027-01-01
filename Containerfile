FROM quay.io/fedora/fedora-minimal:45 AS bzfs
ENV BZFLAG_VERSION="2.4.32"
RUN dnf install --assumeyes --setopt=install_weak_deps=False \
    autoconf automake c-ares-devel findutils gcc-c++ gzip libcurl-devel libtool make tar zlib-devel \
  && dnf clean all
WORKDIR /build
RUN curl --fail --silent --show-error --location --output=/tmp/bzflag.tar.gz \
    "https://github.com/BZFlag-Dev/bzflag/archive/refs/tags/v${BZFLAG_VERSION}.tar.gz" \
  && tar --extract --gzip --strip-components=1 --file=/tmp/bzflag.tar.gz \
  && rm /tmp/bzflag.tar.gz
RUN ./autogen.sh \
  && ./configure --disable-bzadmin --disable-client \
  && make --jobs="$(nproc)" \
  && make install-strip

FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM quay.io/fedora/fedora-minimal:45
RUN dnf install --assumeyes --setopt=install_weak_deps=False c-ares libcurl libstdc++ zlib \
  && dnf clean all
COPY --from=uv /uv /usr/local/bin/uv
COPY --from=bzfs /usr/local/bin/bzfs /usr/local/bin/bzfs
COPY --from=bzfs /usr/local/lib/bzflag /usr/local/lib/bzflag
ARG HOST_UID=1000
RUN useradd --create-home --uid="${HOST_UID}" dev
USER dev
ENV PYTHON_VERSIONS="3.11.18 3.12.16 3.13.18 3.14.11 3.15.3"
ENV PYTHONDONTWRITEBYTECODE="1"
ENV HYPOTHESIS_STORAGE_DIRECTORY="/tmp/hypothesis"
ENV VENVS="/home/dev/venvs"
ENV PATH="${VENVS}/3.15.3/bin:${PATH}"
COPY pyproject.toml /home/dev/pyproject.toml
RUN printf "%s\n" ${PYTHON_VERSIONS} | xargs --max-procs=0 --replace={} bash -c \
    'uv venv --managed-python --python="{}" "${VENVS}/{}" \
    && uv pip install --python="${VENVS}/{}" --group="/home/dev/pyproject.toml:dev"'
WORKDIR /work
