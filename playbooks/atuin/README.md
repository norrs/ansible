# Atuin

The existing deployment remains at the private `atuin_service_dir`; credentials,
volumes and settings stay in its rendered Compose file. Inventory declares
`atuin_image` and `atuin_db_image`. The normal playbook reconciles those two image
fields and services without printing secrets or resetting application settings.
It checks the existing data major and the proposed server version, refusing any
PostgreSQL major change. This installation stays on PostgreSQL 14.

Back up the database and roles and verify restoration before a minor update.
The December 2026 update has a private on-host backup under
`backups/20261230-security`. PostgreSQL 14 remains end-of-life; a separately
planned and tested major migration is still needed.
