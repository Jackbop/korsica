#!/usr/bin/env python3
"""
Korsica Archivist v0.1 - Il Testimone Primitivo
Registra ogni tua azione/pensiero in un flusso di coscienza giornaliero.
"""

import os
from datetime import datetime

def get_today_folder():
    """Restituisce il percorso della cartella per oggi."""
    today = datetime.now().strftime("%Y-%m-%d")
    return os.path.join("archive", today)

def ensure_folder(path):
    """Crea la cartella se non esiste."""
    os.makedirs(path, exist_ok=True)

def save_entry(text):
    """Salva una voce nel flusso di coscienza di oggi."""
    folder = get_today_folder()
    ensure_folder(folder)

    filepath = os.path.join(folder, "flusso.txt")
    timestamp = datetime.now().strftime("%H:%M:%S")

    with open(filepath, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {text}\n")

def main():
    print("🧠 Korsica Archivist — Registra ciò che fai/pensi.")
    print("Scrivi 'esci' per terminare.\n")

    while True:
        entry = input("Cosa stai facendo/pensando? ").strip()
        if entry.lower() == "esci":
            print("Korsica: Flusso archiviato. A dopo.")
            break
        if entry:
            save_entry(entry)
            print("→ Archiviato.\n")

if __name__ == "__main__":
    main()
