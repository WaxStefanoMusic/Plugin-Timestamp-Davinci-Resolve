# Timestamp – plugin per DaVinci Resolve

Esporta in un file `.txt` tutti i marcatori (timestamp) della timeline aperta,
con accanto il testo che hai scritto nel marcatore.

Ogni riga del file ha questo formato:

```
01:00:12 Intervista Mario
01:00:48 Stacco musica
```

Il testo usato è il campo **Note** del marcatore (quello che vedi nella colonna
"Note" dell'Indice degli Edit). Se le Note sono vuote viene usato il **Nome**.

## Installazione

1. Scarica `Timestamp.py` e `Installa.ps1` dall'ultima Release.
2. Mettili nella stessa cartella.
3. Tasto destro su `Installa.ps1` → **Esegui con PowerShell**.

Lo script viene copiato in:

```
%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\Timestamp.py
```

Se DaVinci Resolve era aperto durante l'installazione, **riavvialo** per far
comparire la voce nel menu.

## Uso

1. Apri il progetto e la **timeline** con i marcatori.
2. Menu **Workspace → Scripts → Utility → Timestamp**.
3. Il file viene salvato sul **Desktop** come `Timestamp_<nome timeline>.txt`
   e si apre automaticamente.

## Aggiornamenti automatici

A ogni avvio il plugin controlla su GitHub se è disponibile una versione più
recente. Se sì compare un popup **Aggiornamento Disponibile** con due pulsanti:

- **Aggiorna ora** – scarica la nuova versione e la installa al posto di quella
  attuale (nessuna scelta di percorso richiesta). Dopo l'aggiornamento riapri
  lo script per usare la nuova versione.
- **Più Tardi** – ignora l'aggiornamento e procede con l'esportazione.

Per disattivare il controllo: in cima a `Timestamp.py` imposta
`CHECK_FOR_UPDATES = False`.

## Configurazione (facoltativa)

In cima a `Timestamp.py` puoi cambiare:

- `OUTPUT_DIR` – cartella di salvataggio. `None` = Desktop.
- `OPEN_FILE_WHEN_DONE` – `True`/`False` per aprire o no il txt al termine.
- `CHECK_FOR_UPDATES` – `True`/`False` per attivare il controllo aggiornamenti.

## Note tecniche

- Vengono letti i marcatori **della timeline** (non quelli sui singoli clip).
- I timecode partono dal timecode di inizio timeline (di norma `01:00:00`).
- Lo script usa l'API ufficiale di scripting di DaVinci Resolve.
