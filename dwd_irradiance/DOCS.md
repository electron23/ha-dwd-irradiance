# DWD Irradiance Add-on

Ruft alle `fetch_interval_seconds` Sekunden die aktuelle, satellitengemessene
Globalstrahlung (SIS/GHI, W/m²) vom Deutschen Wetterdienst für die
konfigurierten Koordinaten ab und stellt sie unter `http://<host>:5050/irradiance`
als JSON bereit.

## Konfiguration

| Option | Beschreibung | Standard |
|---|---|---|
| `latitude` | Breitengrad | `50.5837` (Heuchelheim a.d. Lahn) |
| `longitude` | Längengrad | `8.6244` |
| `location_name` | Anzeigename | `Heuchelheim` |
| `fetch_interval_seconds` | Abrufintervall (DWD aktualisiert alle ~15 Min.) | `900` |

## Nutzung

- Direkt: `curl http://<HA-Host>:5050/irradiance`
- Über die passende HACS-Integration aus diesem Repository (empfohlen) —
  die legt automatisch eine `sensor.dwd_irradiance_*`-Entity an, die sich
  z. B. direkt als `irradiance_entity` in `adaptive_cover` eintragen lässt.
- Oder manuell per `rest`-Sensor in `configuration.yaml`.

## Endpunkte

- `GET /irradiance` — aktueller Wert + Metadaten
- `GET /health` — `200` sobald der erste erfolgreiche Abruf passiert ist, sonst `503`
