# Refresh OS runtime libraries without changing the application in the base.
# BASE_IMAGE is an immutable registry digest or a verified local build tag.
ARG BASE_IMAGE
FROM ${BASE_IMAGE}
ARG RUNTIME_USER=0
ARG MIN_LIBC_VERSION
USER root
RUN set -eu; \
    test -n "$MIN_LIBC_VERSION"; \
    if command -v apt-get >/dev/null 2>&1; then \
      export DEBIAN_FRONTEND=noninteractive; \
      apt-get update; \
      apt-get install -y --no-install-recommends --only-upgrade libc6 libc-bin; \
      dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libc6 | head -1)" ge "$MIN_LIBC_VERSION"; \
      rm -rf /var/lib/apt/lists/*; \
    elif command -v apk >/dev/null 2>&1; then \
      apk add --no-cache "musl>=$MIN_LIBC_VERSION"; \
      if apk info -e musl-utils >/dev/null 2>&1; then apk add --no-cache musl-utils; fi; \
    else \
      echo 'This base needs its own supported build recipe; no package manager found.' >&2; exit 1; \
    fi
USER ${RUNTIME_USER}
