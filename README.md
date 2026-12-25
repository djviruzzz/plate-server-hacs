# Plate Server for Home Assistant

A local, read-only custom integration for a running Plate Server instance. No cloud API, no MQTT broker, no control of access hardware. The recognition service, data and photos are administered on the separate server.

## Install using HACS

1. Open HACS, choose the menu and **Custom repositories**.
2. Add `https://github.com/djviruzzz/plate-server-hacs` with category **Integration**.
3. Download Plate Server and restart Home Assistant.
4. Open Settings > Devices & services > Add integration > Plate Server.
5. Enter the server hostname or IP, HTTPS port (default 8443), read-only API key and SHA-256 certificate fingerprint. Obtain the key and fingerprint in the server administration panel. For a certificate issued by a CA trusted by Home Assistant, the fingerprint can be left blank. Never turn off certificate checking.

The initial form validates the actual HTTPS connection, prevents duplicate servers and registers the server and its two camera devices. Reconfigure the integration to update connection details or renew the certificate/key. The server must have the compatible `/plate-ha/v1/state` and `/plate-ha/v1/events` read-only API enabled, and permit connections from your HA instance. Install the separate Plate Server project first; this repository does not include that application.

## Entities

- Server: recognition state, latest admission assessment (binary sensor: on = permitted, off = denied, unknown = no recognition yet), CPU, estimated GPU activity, RAM, disk utilisation/free space, temperature and uptime.
- Entry and exit: stream availability, latest recognized plate, recognition count today, independent latest admission assessment (binary sensor) and recognition event. Event attributes contain event ID, observed plate, evaluation result, direction and observation time.

Events use a persistent WebSocket; the last admission assessment updates on every fresh observation and snapshots update every few seconds. Each camera retains its own latest assessment independently; two successive permitted observations keep that camera binary state on; use the recognition event for per-observation notifications. Reconnecting does not replay historical events. A recognized plate is an observation, not proof of identity. Use events for monitoring and notifications, not as the sole authorization for physical access.

## Updating an existing manual installation

Back up Home Assistant before replacing a manually installed component. A legacy installation might require reauthentication to supply the server's SHA-256 certificate fingerprint. Use Reconfigure or Reauthenticate; do not disable certificate validation. The separate server is not updated by HACS.

## Security

The API key is scoped to read-only API access. Keep it private. Do not include real license plates, credentials, names, photos, certificates or network details in issues, logs or pull requests. The integration receives plate strings and recognition events; configure Home Assistant's recorder and retention according to your organisation's rules. No employee/visitor records or photos are fetched. Supported Home Assistant version: 2026.12.0 and later (current release tested against this family).


## Русский

1. HACS > меню > пользовательские репозитории. Добавь URL репозитория, тип «Интеграция».
2. Установи Plate Server и перезапусти Home Assistant.
3. Настройки > Устройства и службы > Добавить интеграцию > Plate Server.
4. Укажи имя или IP-адрес сервера, порт (8443 по умолчанию), ключ API только для чтения и SHA-256 отпечаток HTTPS-сертификата. Эти данные доступны в администрировании своего сервера.
5. Устройства «Въезд», «Выезд» и «Plate Server» появятся автоматически. Для изменения адреса, ключа или отпечатка используй повторную настройку интеграции.

Требуется отдельно установленный Plate Server с включённым API версии 1. В этом репозитории нет сервера распознавания, его базы, камер или конфигурации сети.
