#!/bin/sh
set -eu

if [ -d /etc/s6-overlay/s6-rc.d/config ]; then
  # s6 v3: run after upstream config resets permissions, before any app service.
  protection=/etc/s6-overlay/s6-rc.d/protect-htpasswd
  mkdir -p "$protection/dependencies.d"
  printf 'oneshot\n' > "$protection/type"
  printf '/command/with-contenv /bin/sh /usr/local/share/rtorrent/99-protect-htpasswd.sh\n' > "$protection/up"
  touch "$protection/dependencies.d/config"
  for service in nginx php-fpm rtorrent; do
    test -d "/etc/s6-overlay/s6-rc.d/$service/dependencies.d"
    touch "/etc/s6-overlay/s6-rc.d/$service/dependencies.d/protect-htpasswd"
  done
else
  # s6 v2 changes init-script attributes; keep its copy container-local.
  cp /usr/local/share/rtorrent/99-protect-htpasswd.sh /etc/cont-init.d/99-protect-htpasswd.sh
  chmod 0755 /etc/cont-init.d/99-protect-htpasswd.sh
fi
exec /init "$@"
