# Note per chi lavora su questo repo

Repo dedicato al braccialetto **Fit-Here** (chip PhyPlus PHY62xx) e al firmware nostro che gira
sopra (la demo si annuncia come `FH-DEMO`, `C0:00:A1:B1:02:64`). Nato dalla cartella
`devices/Fit-Here/` del repo `id115plus`, da cui è stato copiato il 2026-11-30.

- **All'inizio della sessione leggere `TODO.md`.** Se `dump/flash.final.bin` non esiste (un PC
  nuovo), chiedere subito all'utente di ripristinare il dump da `dump-2026-11-09.tar.gz.gpg`,
  procedura in `DOSSIER.md` ("Ripartire da un altro PC"). La password la digita l'utente a `gpg`:
  non chiederla in chat.
- Prima di qualunque comando OTA che scrive o cancella, leggere la sezione OTA del `README.md`:
  alcuni comandi (es. `01` nell'updater `PPlusOTA`) cancellano subito la tabella dell'app e il
  banco app.
- **MorseOS non si modifica qui**: `firmware/morseos` è un submodule del repository `morseos`
  (copia locale in `../morseos`). Il codice portabile e il port `ports/fit-here` si cambiano lì, si fa
  il commit, poi qui si aggiorna il puntatore del submodule. Qui restano strumenti, OTA, dump,
  dossier e documentazione dell'hardware.
- Gli script in `tools/` usano `hci1` (dongle CSR `00:1A:7D:DA:71:13`); un altro adattatore con
  la variabile `HCI` (es. `HCI=hci0`).
- `btedge` disturba l'adattatore durante OTA e dump. Non va fermato: `btedge release` gli fa lasciare
  la radio, `btedge on` gliela restituisce. (`wrish`, che faceva lo stesso danno, è stato disinstallato
  il 2026-12-01: btedge lo sostituisce.)
