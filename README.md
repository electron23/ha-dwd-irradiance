# ha-dwd-irradiance

Echte, satellitengemessene Globalstrahlung (SIS/GHI, W/m²) vom Deutschen
Wetterdienst als Home-Assistant-Sensor — richtungsunabhängig und ohne
Umweg über grobe Wetter-Kategorien (sunny/rainy/...).

Gebaut für die adaptive Rollladensteuerung (`adaptive_cover`s
`irradiance_entity`), funktioniert aber für jeden Anwendungsfall, der
wissen will "wie viel Sonne kommt gerade tatsächlich an".

Dieses Repo enthält **zwei Teile**, die zusammenarbeiten:

```
ha-dwd-irradiance/
├── repository.yaml              ← macht das Repo als Add-on-Repository nutzbar
├── dwd_irradiance/               ← das Add-on selbst (holt die DWD-Daten)
│   ├── config.yaml
│   ├── Dockerfile
│   ├── DOCS.md
│   ├── requirements.txt
│   └── rootfs/
│       ├── app.py                (Flask-API)
│       └── run.sh
├── hacs.json                     ← macht das Repo als HACS-Integration nutzbar
└── custom_components/
    └── dwd_irradiance/           ← die Integration (liest das Add-on aus, erstellt Sensor)
```

**Warum zwei Teile?** Das Add-on holt die eigentlichen Wetterdaten (braucht
native netCDF/HDF5-Bibliotheken, gehört in einen eigenen Container). Die
Integration liest nur das Add-on über HTTP aus und legt dafür sauber eine
`sensor.*`-Entity in Home Assistant an — kein manuelles YAML mehr nötig.

> Hinweis: In der Praxis trennt man Add-on-Repos und HACS-Integration-Repos
> meist in zwei separate GitHub-Repos, weil beide Stores unterschiedlich
> scannen. Hier bewusst kombiniert, damit du nur ein Repo pflegen musst -
> beide Scanner finden ihren Teil trotzdem (Add-on-Store sucht
> `repository.yaml`, HACS sucht `hacs.json` + `custom_components/`).

## Installation

### 1. Add-on

1. In Home Assistant: **Einstellungen → Add-ons → Add-on-Store → ⋮ → Repositories**
2. URL dieses Repos eintragen: `https://github.com/<DEIN-GITHUB-USER>/ha-dwd-irradiance`
3. "DWD Irradiance" erscheint in der Liste → installieren → starten
4. Optional: In den Add-on-Optionen `latitude`/`longitude`/`location_name`
   anpassen, falls nicht Heuchelheim a.d. Lahn

### 2. Integration (HACS)

1. In HACS: **⋮ → Custom repositories**
2. URL dieses Repos eintragen, Kategorie **Integration**
3. "DWD Irradiance" installieren, Home Assistant neu starten
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → DWD Irradiance**
5. Host = `localhost` (Add-ons laufen im selben Docker-Netz wie Home
   Assistant bei Supervisor-Installationen; sonst die IP des Docker-Hosts),
   Port = `5050`

Danach existiert `sensor.dwd_irradiance_irradiance` (Name je nach Gerät),
den du z. B. direkt bei jeder `adaptive_cover`-Instanz als
`irradiance_entity` eintragen kannst.

## Ohne Add-on-Unterstützung (Core/Container-Installation)

Falls dein Home Assistant keinen Supervisor hat: Den Ordner
`dwd_irradiance/` trotzdem als eigenständigen Docker-Container betreiben
(Dockerfile + `rootfs/app.py` + `requirements.txt` funktionieren
eigenständig, Umgebungsvariablen `LATITUDE`/`LONGITUDE`/`LOCATION_NAME`/
`FETCH_INTERVAL_SECONDS` statt `config.yaml`-Optionen). Die Integration
funktioniert unverändert, sie braucht nur Host+Port.

## Wichtiger Hinweis zum Testen

Dieses Repo wurde nach der offiziell dokumentierten API des
[`dwd_global_radiation`](https://pypi.org/project/dwd-global-radiation/)-Pakets
gebaut, konnte aber **nicht live gegen den echten DWD-Server getestet
werden** (keine Netzwerkfreigabe zu `opendata.dwd.de` in der Bau-Umgebung).
Nach dem Deployment unbedingt prüfen:

```bash
curl http://<host>:5050/irradiance
```

und bei Problemen die Add-on-Logs bzw. `docker logs` konsultieren.

## Lizenz

MIT. Nutzt Daten des Deutschen Wetterdienstes (DWD) über dessen
Open-Data-Schnittstelle; DWD ist nicht Urheber oder Mitwirkender dieses
Projekts.
