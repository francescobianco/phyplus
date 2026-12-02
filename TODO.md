# Fit-Here: da dove ripartire

Contesto: [`DOSSIER.md`](DOSSIER.md). Prima di qualunque comando OTA che scrive: sezione OTA del
[`README.md`](README.md).

**Si riparte da (2026-12-02 sera):** sul braccialetto c'è ancora MorseOS 0.8.17-fh4. La **fh5** (sveglie,
comandi `52`–`55`, `tools/fh_alarms.py`) è compilata, nel submodule e provata a vuoto con `phy_flash.py`,
ma **non installata**. Piano deciso: due OTA separate, prima la fh5 (solo sveglie, MorseOS ancora con
`50 01`), prova di una sveglia al polso, poi la fh6 con l'avvio automatico di MorseOS (`want_mos = true`
in fondo ad `app_init`). Il dump è ripristinato su Yoga7.

**Batteria, da guardare prima dell'OTA:** dopo lo spegnimento per batteria scarica il braccialetto
segnava 3,95 V alle 22:00 e 3,82 V alle 22:17, sempre con `P15` = 0 anche se era "in carica": la carica
non arriva (contatti o caricatore, vedi fase 5 di `TODO_MORSEOS.md`). Non fare OTA sotto ~3,7 V.
Il consumo alto viene dalla CPU sempre accesa (`PWR_MODE_NO_SLEEP`) e dall'annuncio ogni 100 ms: è la
fase 6, da fare con le regole di `docs/INCIDENTE-0.5.5.md` (sospensione attivata da comando BLE).

**Collegamento su Yoga7 (`hci0`):** con `btedge` in `released` i tool falliscono lo stesso con
`le-connection-abort-by-local`. Funziona collegarsi prima con
`bluetoothctl --timeout 20 connect C0:00:A1:B1:02:64`, poi lanciare il tool (`HCI=hci0`).

Ancora da provare al polso con la fh4: SCACCHI (`E4`, risposta del motore entro 1,5 s), TAN, INFO
e l'emergenza col tasto (fase 5 di [`TODO_MORSEOS.md`](TODO_MORSEOS.md)).

## Prima di iniziare

- [ ] **Se `dump/flash.final.bin` non esiste: ripristinare il dump.** Su un PC nuovo
      è così. Procedura nel dossier, sezione "Ripartire da un altro PC". La password la inserisce
      l'utente a `gpg`, non va scritta in chat.
- [ ] Sul nuovo PC: `gpg`, Docker, `bluez`, `python3-dbus`, `python3-gi`.
- [ ] Sul portatile si usa il Bluetooth di bordo: tenere il braccialetto vicino e controllare RSSI
      (verso -60 dBm) e tenuta del collegamento prima di qualunque scrittura OTA.
- [ ] Liberare l'adattatore: `btedge release` (btedge lascia la radio senza fermarsi; chiede sudo da
      solo). A fine lavoro: `btedge on`.
- [ ] Controllare che si veda `FH-DEMO`: `tools/scan.py 10`. Se non si vede, batteria scarica.

## Subito: la rete di sicurezza

- [x] **Ricarica**: la tensione sale sul caricatore col nostro firmware (`tools/fh_power.py`). Verificato
      il 2026-11-10, non seguita fino alla carica completa.
- [x] **Ritorno all'updater**: `MAC=C0:00:A1:B1:02:64 tools/phy_ota.py 4c500002=04` porta a
      `PPlusOTA`, poi `MAC=C0:00:A1:B1:02:62 tools/phy_ota.py 5833ff02=0401` torna alla demo.
      Verificato il 2026-11-09.
- [x] **Watchdog**: il comando `7f a5` blocca il ciclo principale, il braccialetto ricompare da
      solo come `PPlusOTA` dopo circa 9 s. Verificato il 2026-11-09. Copre solo i blocchi del ciclo
      principale con il watchdog già avviato.

## Poi: hardware

- [ ] Finire gli impulsi sui pin mancanti: `P17`, `P24`, `P27`, `P32`, `P33`.
      Esclusi per sicurezza: `P07` (test mode), `P09`/`P10` (UART).
- [x] Analisi delle chiamate rifatta sul codice stock: batteria, `P15`, I2C (tabella nel README,
      sezione "Pin dal codice stock"). Sono risultati statici, da provare sul dispositivo.
- [x] Luce dello schermo: `P34`, attivo alto.
- [x] Pin del display: RST `P01`, SCK `P31`, MOSI `P25`, DC `P00`, luce `P34` (README, "Pin dal
      codice stock"; trovati con `tools/fh_display_search.py`).
- [x] Display: init con inversione, BGR e gamma, area visibile a colonna 26, riga 1. Disegni via BLE con
      `tools/fh_draw.py`. Verificato il 2026-11-10.
- [x] Display: CS `P02`. Tasto: zona touch su `P03`, attiva alta. Verificati il 2026-11-10.
- [x] Tensione su `P14` e caricatore su `P15` letti via BLE, provati mettendo e togliendo il caricatore.
- [ ] Identificare il controller del display e portare il driver (l'LP715 usa un JD9850).

## Poi: firmware

- [ ] Demo che vibra da sola all'avvio, la prova più semplice senza PC.
- [x] Prima schermata sul display.

- [ ] MorseOS: piano e regole di sicurezza in [`TODO_MORSEOS.md`](TODO_MORSEOS.md).

## Facoltativo

- [ ] Studiare lo stock dal dump in Ghidra (`0x20000`–`0x39aff` a `0x11020000`), sapendo che manca la
      parte SRAM.
- [ ] Correggere il dumper per non mandare frame misti, se servirà rileggere la flash.
