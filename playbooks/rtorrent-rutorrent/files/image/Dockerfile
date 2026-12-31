# syntax=docker/dockerfile:1
# Keep upstream ruTorrent, PHP and matching nginx/DAV/GeoIP packages.
# Build the BitTorrent engine's bitfield DoS fix and refresh runtime packages
# within the pinned Alpine branch. Give recipe changes a new image tag.
ARG APP_IMAGE=crazymax/rtorrent-rutorrent@sha256:75bf0a8193b43b2837d0d4d84d5425725c30da890eecd7f44c1a109e22418b50
FROM ${APP_IMAGE} AS builder
USER root
RUN apk upgrade --no-cache \
    && apk add --no-cache autoconf automake build-base curl-dev libtool ncurses-dev openssl-dev pkgconf
ADD --checksum=050777513bc3d91382a7f0bf9ddae8c330b63aa3 https://github.com/rakshasa/libtorrent.git#v0.16.33 /src/libtorrent
ADD --checksum=adcc91711545bcdabb8a38663fecfe4ded05426e https://github.com/rakshasa/rtorrent.git#v0.16.33 /src/rtorrent
WORKDIR /src/libtorrent
RUN autoreconf -vfi \
    && ./configure --enable-aligned \
    && make -j4 \
    && make install \
    && make DESTDIR=/dist install
WORKDIR /src/rtorrent
RUN autoreconf -vfi \
    && ./configure --with-xmlrpc-tinyxml2 --with-ncurses \
    && make -j4 \
    && make DESTDIR=/dist install

FROM ${APP_IMAGE}
USER root
RUN apk upgrade --no-cache \
    && apk add --no-cache 'musl>=1.2.6-r9' 'nginx>=1.30.9-r0' 'php85>=8.5.14-r0'
COPY --from=builder /dist/usr/local/ /usr/local/
RUN rtorrent -h | head -2 && nginx -v && php -r 'echo PHP_VERSION, PHP_EOL;'
LABEL local.rtorrent.version="0.16.33" \
      local.rutorrent.version="5.3.30"
