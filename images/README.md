# Container image builds

Inventory declares immutable images; normal component playbooks reconcile those
references. Build the two local proxy images separately and deliver them to the
target Docker daemon before running the normal nginx-proxy playbook. ruTorrent's
normal playbook builds its declared local image only when the tag is absent.
Existing tags are reused; assign a new tag whenever the recipe or base changes.

The December 2026 updates use official nginx 1.31.11 with Debian glibc
2.41-12+deb13u6. The proxy recipe preserves each host's proxy template, forego
and docker-gen versions. Build from the repository root:

```bash
docker build --pull -t localhost/nginx-proxy:1.31.11-bdb00dfb079a-r1 images/nginx-proxy

docker build --pull \
  --build-arg PROXY_IMAGE=nginxproxy/nginx-proxy@sha256:452f458e74bee0da7083faab6896034ae6b8be9167627956e314d055ad329edd \
  --build-arg PROXY_VERSION=1.7.1-45-g4f70a63 \
  --build-arg DOCKER_GEN_VERSION=0.14.7 \
  -t localhost/nginx-proxy:1.31.11-452f458e74be-r1 images/nginx-proxy
```

The ruTorrent recipe now uses the pinned upstream 5.3.30 application image with
its security-fixed nginx 1.30.9 and matching DAV/GeoIP modules, PHP 8.5.14,
and Alpine 3.25 packages. It refreshes runtime packages, requires musl
1.2.6-r9 or newer, and builds rTorrent/libtorrent 0.16.33 from verified commit
pins for the upstream bitfield denial-of-service fix. Its normal startup hook
supports both s6 v2 and v3 password-file protection.

```bash
ansible-playbook -i inventory.yaml playbooks/rtorrent-rutorrent/playbook.yaml \
  --limit dalaran --tags rtorrent-rutorrent-image
```

After validating a build, run the normal component playbook to apply its declared
image. The shared proxy supports `--tags nginx-proxy-runtime` to reconcile its
unit/image and restore declared dependents while retaining existing certificate
configuration. Webmail supports `--tags webmail-nginx` to reconcile only its
frontend, preserving mail and database containers and their existing secrets.
The media playbook supports `--tags media-stack-images` and optional
`media_stack_reconcile_services: [jellyfin-proxy]` for service-scoped reconciliation.

Digest-pinned bases do not advance with `--pull`; update the declared base digest
when promoting a newer base. Verify actual runtime package revisions and service
health after recreation. Host kernels require separate host maintenance.

Sources: [nginx advisories](https://nginx.org/en/security_advisories.html),
[rTorrent 0.16.33](https://github.com/rakshasa/rtorrent/releases/tag/v0.16.33),
[Alpine musl status](https://security.alpinelinux.org/srcpkg/musl).

Other components can retain their application build while receiving corrected OS
runtime libraries using [runtime-packages](runtime-packages/README.md). Declare
the resulting immutable tag in inventory and use the normal component's image
reconciliation tag. Build records are retained in private operational notes.
