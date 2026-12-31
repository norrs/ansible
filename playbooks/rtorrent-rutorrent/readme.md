# rTorrent/ruTorrent playbook

This playbook runs `crazymax/rtorrent-rutorrent` and
`crazymax/geoip-updater` as a Docker Compose service under
`/service/rtorrent-rutorrent`.

Concrete host paths, ports, UID/GID values, and media mounts belong in private
vars.

## Container image

`rtorrent_rutorrent_image` declares the desired application image. Changing it
updates the Compose definition and restarts the service through the normal
playbook. Registry images are pulled when missing. Set
`rtorrent_rutorrent_build_image: true` to build a declared `localhost/...`
image on the host from [files/image](files/image/) when it is missing. An
existing image is reused, so give recipe updates a new image tag rather than replacing a tag
already in use. Repeated runs do not rebuild or restart an unchanged image.
The current custom image uses upstream nginx 1.30.9 with matching WebDAV/GeoIP
modules, PHP 8.5.14, rTorrent 0.16.33 and updated Alpine runtime packages.
See [the build notes](../../images/README.md).

## ruTorrent web UI

Set `rtorrent_rutorrent_auth_provider: tinyauth` and
`rtorrent_rutorrent_web_hostname` to publish the ruTorrent web interface through
`nginx-proxy` and protect it with TinyAuth. Add extra browser names with
`rtorrent_rutorrent_web_aliases`. In that mode,
set `rtorrent_rutorrent_publish_rutorrent_port: false` so the browser UI is only
reachable through the TinyAuth-protected virtual hosts.

The playbook renders nginx-proxy vhost snippets that call TinyAuth's
`/api/auth/nginx` endpoint. Group access is supplied through TinyAuth app ACLs,
usually in private host vars:

```yaml
rtorrent_rutorrent_auth_provider: tinyauth
tinyauth_apps:
  - id: rtorrent
    domain: "{{ rtorrent_rutorrent_web_hostname }}"
    oauth_groups: rt,RT
```

Set `rtorrent_rutorrent_auth_provider: oauth2-proxy` to render the older
oauth2-proxy nginx snippets instead. `rtorrent_rutorrent_tinyauth_enabled` and
`rtorrent_rutorrent_oauth2_proxy_enabled` are still accepted as compatibility
inputs when `rtorrent_rutorrent_auth_provider` is unset.

## 1Password

When GeoIP updates are enabled, the MaxMind license key is read from:

```text
vault: infra.norrs
item: rtorrent-rutorrent/geoip-updater
field: license_key
```

The auth passwd files are created empty only if missing. Existing credential
contents are never replaced; ownership follows the configured PUID/PGID and
Ansible enforces mode `0640`:

```text
/service/rtorrent-rutorrent/passwd/rpc.htpasswd
/service/rtorrent-rutorrent/passwd/rutorrent.htpasswd
/service/rtorrent-rutorrent/passwd/webdav.htpasswd
```

Upstream configuration resets password-file modes to `0644` at startup. A
root-owned `99-protect-htpasswd.sh` runs after configuration and before
services start to restore `0640` on exactly these three regular files. The
managed scripts are bind-mounted read-only outside `/etc/cont-init.d`; a small
entrypoint installs a container-local s6 v2 hook or an s6 v3 oneshot dependency
after `config` and before nginx, PHP and rTorrent. It then execs the upstream
`/init`, forwarding its arguments. This avoids s6 v2 chown/chmod
errors on a read-only bind without skipping any upstream initialization.
The hook refuses symlinks or missing files and never modifies
password hashes or other files. nginx runs as PUID/PGID, so it retains read
access without exposing password hashes to other host users. No credentials
are rotated by this fix. A container recreation is required when first adding
the mount; simply restarting an existing container does not add new mounts.

Run offline regression tests with:

```sh
python3 playbooks/rtorrent-rutorrent/test_htpasswd_permissions.py
```

Sources:

- https://github.com/crazy-max/docker-rtorrent-rutorrent
- https://crazymax.dev/geoip-updater/install/docker/

For the modern engine, set `rtorrent_rutorrent_modern_config: true` with an
explicit `rtorrent_rutorrent_config_path`. The normal playbook backs up the
persisted file, removes the obsolete `encoding.add` line and renames top-level
`schedule2` commands to `schedule`, preserving arguments and other settings.
The full playbook waits for runtime health before reporting success.
