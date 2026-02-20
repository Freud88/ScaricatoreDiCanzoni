# PRD – "MusicDown" – YouTube to MP3 Downloader

## Obiettivo
Creare un'applicazione desktop **estremamente semplice** per scaricare l'audio (MP3) dai video di YouTube. L'utente target è una persona anziana, poco pratica di tecnologia. L'interfaccia deve essere **minimalista, con scritte grandi e passaggi minimi**.

---

## Piattaforma e Tecnologia

- **Tipo:** Applicazione desktop (Windows 10/11)
- **Stack consigliato:** Python + PyQt6 (o Tkinter) per la GUI, `yt-dlp` come backend per il download, `ffmpeg` per la conversione in MP3
- **Packaging:** Distribuire come singolo file `.exe` tramite PyInstaller, così l'utente non deve installare Python né dipendenze
- **Nessuna installazione complessa:** l'utente scarica l'exe, doppio click, e funziona

---

## Flusso Utente (UX)

L'intera esperienza deve essere completabile in **3 passaggi**:

### Passaggio 1 – Incolla il link
- L'utente apre l'app (doppio click sull'icona sul desktop)
- Vede una finestra con:
  - Un **grande campo di testo** con placeholder: `"Incolla qui il link di YouTube"`
  - Un **grande bottone** con scritto: `"📥 Scarica MP3"`

### Passaggio 2 – Download automatico
- L'utente clicca il bottone
- Appare una **barra di progresso** con testo: `"Sto scaricando... attendere"`
- Il file MP3 viene salvato automaticamente nella cartella **Desktop** dell'utente (o in una cartella "MusicDown" sul Desktop)
- Il nome del file è il titolo del video YouTube, pulito da caratteri speciali

### Passaggio 3 – Conferma
- A download completato, appare un messaggio: `"✅ Fatto! Il file è stato salvato sul Desktop"`
- Un bottone: `"📂 Apri cartella"` che apre la cartella dove è stato salvato il file
- Un bottone: `"🔄 Scarica un'altra canzone"` che resetta il campo di testo

---

## Requisiti Funzionali

### RF-01: Input URL
- Accettare URL di YouTube in tutti i formati comuni:
  - `https://www.youtube.com/watch?v=XXXXX`
  - `https://youtu.be/XXXXX`
  - `https://m.youtube.com/watch?v=XXXXX`
- Se l'utente incolla qualcosa che non è un URL YouTube valido, mostrare un messaggio chiaro: `"⚠️ Questo non sembra un link di YouTube. Prova a copiare il link dalla barra degli indirizzi del browser."`

### RF-02: Download e Conversione
- Usare `yt-dlp` per scaricare l'audio
- Convertire in formato MP3 a **192 kbps** (buona qualità, dimensione file ragionevole)
- Includere `ffmpeg` nell'exe o come file allegato nella stessa cartella

### RF-03: Salvataggio File
- Salvare nella cartella `Desktop/MusicDown/`
- Creare la cartella automaticamente se non esiste
- Nome file: titolo del video (ripulito da caratteri non validi per Windows)
- Se un file con lo stesso nome esiste già, aggiungere un numero: `canzone (2).mp3`

### RF-04: Gestione Errori (user-friendly)
- **Video non disponibile:** `"😕 Questo video non è disponibile. Potrebbe essere privato o rimosso."`
- **Nessuna connessione internet:** `"📡 Sembra che non ci sia connessione a Internet. Controlla il WiFi e riprova."`
- **Errore generico:** `"❕ Qualcosa è andato storto. Riprova tra qualche momento."`
- Mai mostrare errori tecnici (tracebacks, codici errore, ecc.)

### RF-05: Funzionalità "Incolla Automatico" (opzionale ma consigliata)
- All'apertura dell'app, se negli appunti c'è un URL YouTube, pre-compilare il campo automaticamente
- Questo riduce i passaggi: l'utente copia il link dal browser → apre l'app → il link è già lì → clicca Scarica

---

## Requisiti di Interfaccia (UI)

### Layout
```
┌──────────────────────────────────────────────────┐
│                                                  │
│           🎵  MusicDown                          │
│      Scarica musica da YouTube                   │
│                                                  │
│  ┌──────────────────────────────────────────┐    │
│  │  📌 COSA FARE:                           │    │
│  │                                          │    │
│  │  ① Vai su YouTube e cerca la canzone     │    │
│  │  ② Copia il link dalla barra in alto     │    │
│  │     del browser (tasto destro → Copia)   │    │
│  │  ③ Torna qui e incolla il link           │    │
│  │     nel campo qui sotto                  │    │
│  │  ④ Clicca il bottone "Scarica MP3"       │    │
│  │  ⑤ Troverai il file sul Desktop!        │    │
│  └──────────────────────────────────────────┘    │
│                                                  │
│  ┌──────────────────────────────────────────┐    │
│  │  Incolla qui il link di YouTube...       │    │
│  └──────────────────────────────────────────┘    │
│                                                  │
│        ┌────────────────────────┐                │
│        │    📥 Scarica MP3     │                │
│        └────────────────────────┘                │
│                                                  │
│  ░░░░░░░░░░░░░░░░░░░░  (barra progresso)       │
│  Stato: Pronto                                   │
│                                                  │
└──────────────────────────────────────────────────┘
```

### Guida Passo-Passo Integrata nell'UI

L'app deve mostrare **sempre visibile** in alto un riquadro con le istruzioni. Questo riquadro ha le seguenti caratteristiche:

- **Sfondo colorato morbido** (es. azzurro chiaro `#E3F2FD` o giallo chiaro `#FFF9C4`) per distinguerlo dal resto dell'interfaccia
- **Bordo arrotondato** per un aspetto amichevole
- **Testo grande** (minimo 15px) e chiaro
- **Numerazione con cerchi colorati** (①②③④⑤) per rendere evidente la sequenza
- Il **passo corrente si evidenzia** cambiando colore o con una freccia `👉` accanto, così l'utente sa sempre a che punto è

#### Comportamento Dinamico dei Passi

I passi devono **aggiornarsi visivamente** in base allo stato dell'app:

| Stato App | Passo evidenziato | Aspetto visivo |
|-----------|-------------------|----------------|
| App appena aperta | ① ② ③ | Passi 1-3 in evidenza (sono le azioni da fare), 4-5 grigi |
| Link incollato nel campo | ④ | Passi 1-3 con spunta verde ✅, passo 4 evidenziato con `👉` |
| Download in corso | ④ | Passo 4 mostra spinner/animazione `⏳ Sto scaricando...` |
| Download completato | ⑤ | Tutti i passi con spunta ✅, passo 5 evidenziato: `🎉 Fatto!` |

#### Testo Esatto dei Passi

```
① Vai su YouTube e cerca la canzone che vuoi scaricare
② Copia il link: clicca sulla barra in alto del browser, poi tasto destro → "Copia"
③ Torna qui e incolla il link nel campo qui sotto (tasto destro → "Incolla")
④ Clicca il bottone blu "Scarica MP3"
⑤ Troverai il file MP3 nella cartella "MusicDown" sul Desktop!
```

#### Note Implementative
- Se l'utente incolla un link valido, il passo ③ diventa automaticamente ✅ e il focus va al bottone Scarica
- Se l'app rileva un URL YouTube negli appunti all'apertura, i passi ①②③ diventano tutti ✅ automaticamente con un messaggio: `"Ho trovato un link di YouTube! Clicca Scarica per continuare."`
- La finestra dell'app va ingrandita a circa **550x550 pixel** per ospitare la guida senza scroll

### Stile Visivo
- **Font grande:** minimo 16px per il testo, 20px+ per i bottoni
- **Colori ad alto contrasto:** sfondo chiaro (#F5F5F5), testo scuro (#333), bottone principale blu (#2196F3) con testo bianco
- **Bottone grande e cliccabile:** minimo 200x60 pixel
- **Finestra fissa:** non ridimensionabile, circa 550x550 pixel (per ospitare la guida passo-passo)
- **Icona dell'app:** una nota musicale semplice con una freccia verso il basso
- **Niente menù, niente impostazioni, niente opzioni:** solo l'essenziale

---

## Requisiti Non Funzionali

- **Velocità:** il download di una canzone tipica (3-5 min) deve completarsi entro 30-60 secondi
- **Dimensione exe:** idealmente sotto i 50MB (incluso ffmpeg)
- **Compatibilità:** Windows 10 e 11
- **Nessun installer:** file .exe portabile, eventualmente in una cartella con ffmpeg allegato
- **Aggiornamento yt-dlp:** dato che YouTube cambia spesso, prevedere un meccanismo semplice. Opzione consigliata: all'avvio, tentare un auto-aggiornamento silenzioso di yt-dlp (se c'è connessione)

---

## Struttura del Progetto Suggerita

```
musicdown/
├── main.py              # Entry point
├── downloader.py        # Logica download con yt-dlp
├── ui.py                # Interfaccia grafica PyQt6/Tkinter
├── utils.py             # Utility (pulizia nomi file, validazione URL, ecc.)
├── assets/
│   └── icon.ico         # Icona app
├── requirements.txt     # yt-dlp, PyQt6
└── build.spec           # Config PyInstaller
```

---

## Note per lo Sviluppatore / AI

1. **Semplicità assoluta:** ogni volta che c'è un dubbio su un'opzione, scegli la via più semplice per l'utente
2. **Tutto in italiano:** tutti i messaggi, label, bottoni devono essere in italiano
3. **Thread separato per il download:** il download deve avvenire in un thread separato per non bloccare la UI (la finestra non deve "freezarsi")
4. **Testare con link reali** di video musicali YouTube
5. **Il target utente è un over-65** che sa usare il browser e copiare un link, ma nient'altro. Se un passaggio può essere eliminato, eliminalo
6. **Disclaimer legale:** questa applicazione è pensata per uso personale e per scaricare contenuti non protetti da copyright o per i quali si ha il diritto di download

---

## Milestones di Sviluppo

| Fase | Descrizione | Priorità |
|------|-------------|----------|
| M1 | GUI base con campo input + bottone download funzionante | 🔴 Alta |
| M2 | Barra di progresso e messaggi di stato | 🔴 Alta |
| M3 | Gestione errori user-friendly | 🔴 Alta |
| M4 | Auto-incolla dagli appunti | 🟡 Media |
| M5 | Auto-aggiornamento yt-dlp | 🟡 Media |
| M6 | Packaging in .exe con PyInstaller | 🔴 Alta |
