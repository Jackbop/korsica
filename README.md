# 🧠 Korsica

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**Korsica** non è un chatbot. È un **alter ego digitale** che ragiona con la tua voce, ricorda ogni conversazione e ti sfida a rimanere fedele a te stesso.

> *"Ho costruito Korsica per non perdere mai di vista chi sono. Ora è open source: puoi creare il tuo."*  
> — Jack

---

## ✨ Perché Korsica

- **Memoria persistente** – ogni dialogo viene salvato in un database SQLite locale (`war_log.db`).
- **Personalità modellabile** – Korsica impara da una **BIO** che scrivi tu (Markdown o testo semplice).
- **Streaming delle risposte** – vedi il pensiero di Korsica formarsi carattere per carattere, come in una vera conversazione.
- **Privacy-first** – tutto gira in locale. La tua API key e i tuoi dati personali **non lasciano mai il tuo computer** (a parte la chiamata a Claude, ovviamente anonimizzata).
- **Pronto per evolversi** – architettura modulare: puoi aggiungere strategist, memory a lungo termine, scraping e molto altro.

---

## 🚀 Quick Start

### 1. Clona il repository
```bash
git clone https://github.com/jackbop/korsica.git
cd korsica

2. Installa le dipendenze
bash

pip install anthropic

3. Configura la tua identità

Copia il file di configurazione d'esempio e personalizzalo:
bash

cp core/config.example.py core/config.py

Modifica core/config.py con il percorso della tua BIO:
python

BIO_PATH = "/home/tuo-utente/korsica/archive/BIO.md"   # percorso assoluto alla tua BIO
ENTITY_NAME = "Korsica"                                 # il nome del tuo alter ego

4. Imposta la tua API key di Anthropic
bash

export ANTHROPIC_API_KEY="sk-ant-la-tua-chiave-qui"

5. Scrivi la tua BIO

Crea un file archive/BIO.md e racconta chi sei, cosa vuoi, le tue contraddizioni, i tuoi principi. Korsica userà questo testo come fondamento della sua personalità.
6. Parla con Korsica
bash

python3 core/korsica_chat.py

Digita i tuoi pensieri. Korsica risponderà con la tua stessa voce.
Scrivi log per vedere gli ultimi scambi. esci per uscire.
📁 Struttura del progetto
text

korsica/
├── archive/                 # I tuoi dati personali (ignorati da Git)
│   └── BIO.md               # La tua biografia
├── core/
│   ├── korsica_chat.py      # Motore principale della chat
│   ├── config.example.py    # Template di configurazione pubblica
│   └── data/                # Database locale (war_log.db)
├── .gitignore               # Esclude dati sensibili dal versionamento
├── LICENSE
└── README.md

    Nota: I file config.py, archive/ e data/ sono esclusi dal repository per proteggere la tua privacy.

🛠️ Personalizzazione avanzata

Korsica è progettata per essere estesa. Puoi aggiungere nuovi moduli:

    strategist.py – genera piani d'azione settimanali.

    scout.py – cerca opportunità (lavori, trend, exploit).

    vault.py – gestisce conoscenza a lungo termine.

L'architettura è ispirata ai principi di separation of concerns: ogni modulo si occupa di un aspetto specifico della tua "mente digitale".
🔒 Privacy & Sicurezza

    La tua API key non viene mai salvata nel codice (usiamo variabili d'ambiente).

    La BIO e il database delle conversazioni rimangono locali e non vengono mai inviati a server esterni.

    Il file config.py e la cartella archive/ sono esclusi da Git per evitare commit accidentali di dati sensibili.

🤝 Contributing

Hai idee per migliorare Korsica? Ottimo! Apri una issue o manda una pull request.
Prima di contribuire, leggi il codice di condotta (in arrivo).
📄 Licenza

MIT © Jack B.
⭐ Supporta il progetto

Se Korsica ti è utile, lascia una stella su GitHub ⭐ e condividilo con chi potrebbe averne bisogno.
Seguimi su LinkedIn e Twitter per aggiornamenti sul progetto.
