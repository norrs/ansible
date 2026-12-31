# Runtime package image builds

This recipe refreshes a declared base image's OS C runtime while retaining its
application files, entrypoint, command and original runtime user. Inventory
consumes a new immutable local tag through the normal component playbooks.
Build records with exact bases and users are kept in the private operational
notes; they contain no credentials. Existing local tags must be reused, never
silently overwritten.

```bash
docker build \
  --build-arg BASE_IMAGE=registry.example/app@sha256:<verified-digest> \
  --build-arg RUNTIME_USER=<original-user-or-0> \
  --build-arg MIN_LIBC_VERSION=<vendor-fixed-package-revision> \
  -t localhost/app:<new-immutable-tag> images/runtime-packages
```

Use the distribution's revision, including backports. Unsupported old bases
need a compatible supported image first. This recipe does not change database
majors or rebuild static application binaries. Verify package revisions in the
result, then reconcile the declared image with the normal component playbook.

On Dalaran, build sequentially and reserve at least 35 GiB of free Docker storage;
check before each build. Retain the previous images for rollback.

Each component's normal playbook also exposes a scoped image tag (for example
`diun-images`, `pocket-id-images`, `mailserver-images`, `webmail-images`,
`rtorrent-rutorrent-images` or `clonarr-images`). These reconcile inventory's
image references against existing Compose configuration, validate the result
and recreate only those services. They retain existing secret values and other
settings. `media-stack-images` renders the usual media template;
`nginx-proxy-acme` reconciles the usual companion systemd unit.

Local images must exist on their destination host before reconciliation. Build
once using the recorded base digest and original runtime user, verify package
revisions and application compatibility, then declare the new tag. A restart or
registry pull alone does not refresh an immutable local build. PostgreSQL
updates in these playbooks check and retain the existing data major; major
migrations require a separate backup, restore and application compatibility plan.
