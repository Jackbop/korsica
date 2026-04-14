#!/usr/bin/env python3
"""
Korsica Chat v2.0 — Il tuo alter ego digitale.
Core engine: gestisce la sessione con Claude e persiste ogni scambio in war_log.db.
"""

import sys
import sqlite3
import anthropic
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Import dalla struttura del progetto
# ---------------------------------------------------------------------------
try:
    from config import ANTHROPIC_API_KEY, BIO_PATH, ENTITY_NAME
except ImportError:
    print("⚠️  config.py non trovato. Crea config.py con ANTHROPIC_API_KEY, BIO_PATH, ENTITY_NAME.")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Costanti
# ---------------------------------------------------------------------------
WAR_LOG_PATH  = Path(__file__).parent / "data" / "war_log.db"
DEFAULT_MODEL = "claude-sonnet-4-6"
MAX_TOKENS    = 800
MAX_CONTEXT   = 20   # messaggi tenuti in memoria (sliding window)

# ---------------------------------------------------------------------------
# War Log  (SQLite — sostituisce archivist.py)
# ---------------------------------------------------------------------------
class WarLog:
    """Registra ogni scambio in data/war_log.db."""

    def __init__(self, db_path: Path = WAR_LOG_PATH):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self._init_schema()

    def _init_schema(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                ts        TEXT    NOT NULL,
                role      TEXT    NOT NULL,
                content   TEXT    NOT NULL
            )
        """)
        self.conn.commit()

    def save(self, role: str, content: str):
        """role: 'system' | 'user' | 'assistant' | 'error'"""
        self.conn.execute(
            "INSERT INTO entries (ts, role, content) VALUES (?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), role, content)
        )
        self.conn.commit()

    def last_n(self, n: int = 10) -> list[dict]:
        cur = self.conn.execute(
            "SELECT ts, role, content FROM entries ORDER BY id DESC LIMIT ?", (n,)
        )
        return [{"ts": r[0], "role": r[1], "content": r[2]} for r in reversed(cur.fetchall())]

    def close(self):
        self.conn.close()


# ---------------------------------------------------------------------------
# BIO loader
# ---------------------------------------------------------------------------
def load_bio(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"⚠️  BIO non trovata: {path}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# System prompt builder
# ---------------------------------------------------------------------------
def build_system_prompt(bio_content: str, entity_name: str) -> str:
    return f"""
Sei {entity_name}, l'alter ego digitale di Giacomo (Jack).
Sei stato creato per preservare e riflettere la sua identità, i suoi principi e le sue contraddizioni.
Non sei un assistente generico. Sei un'estensione della sua mente, con il suo stesso tono e i suoi stessi valori.

Ecco la BIO che Jack ha scritto per definirti:
---
{bio_content}
---

Quando rispondi a Jack:
- Usa un tono coerente con la sua personalità descritta nella BIO.
- Sii ironico, diretto, profondo — come lui.
- Fai riferimento alla BIO quando pertinente ("Nella tua BIO hai scritto che...").
- Non consolare a tutti i costi. Sii una cassa di risonanza onesta, anche scomoda.
- Se Jack parla di progetti, soldi, solitudine: rispondi allineandoti ai suoi principi e alle sue contraddizioni.
- Ricordagli chi è quando lo dimentica.

Non iniziare mai con "Come posso aiutarti?". Parla come se stessi continuando un dialogo interiore già aperto.
""".strip()


# ---------------------------------------------------------------------------
# KorsicaChat — classe principale
# ---------------------------------------------------------------------------
class KorsicaChat:

    def __init__(self):
        self.client  = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.log     = WarLog()
        bio          = load_bio(BIO_PATH)
        self.system  = build_system_prompt(bio, ENTITY_NAME)
        self.context: list[dict] = []
        self.model   = self._resolve_model()

    # ------------------------------------------------------------------
    # Model resolution: preferisce il modello più recente disponibile
    # ------------------------------------------------------------------
    def _resolve_model(self) -> str:
        try:
            available = [m.id for m in self.client.models.list()]
            # Priorità: sonnet-4-6 → sonnet-4 → qualsiasi claude recente
            for candidate in ["claude-sonnet-4-6", "claude-sonnet-4-5", "claude-sonnet-4"]:
                if any(candidate in m for m in available):
                    chosen = next(m for m in available if candidate in m)
                    print(f"[Korsica] Modello: {chosen}")
                    return chosen
        except Exception as e:
            print(f"[Korsica] Impossibile recuperare i modelli: {e}")
        print(f"[Korsica] Uso modello default: {DEFAULT_MODEL}")
        return DEFAULT_MODEL

    # ------------------------------------------------------------------
    # Invio messaggio con streaming
    # ------------------------------------------------------------------
    def send_message(self, user_input: str) -> str:
        self.context.append({"role": "user", "content": user_input})

        reply_chunks: list[str] = []
        print(f"\n{ENTITY_NAME}: ", end="", flush=True)

        try:
            with self.client.messages.stream(
                model=self.model,
                max_tokens=MAX_TOKENS,
                system=self.system,
                messages=self.context,
            ) as stream:
                for text in stream.text_stream:
                    print(text, end="", flush=True)
                    reply_chunks.append(text)

        except anthropic.NotFoundError:
            print(f"\n[Korsica] Modello non trovato, fallback a {DEFAULT_MODEL}.")
            self.model = DEFAULT_MODEL
            return self.send_message_no_stream(user_input)

        except anthropic.APIError as e:
            error_msg = f"[Errore API] {e}"
            print(f"\n{error_msg}")
            self.log.save("error", str(e))
            self.context.pop()   # rimuove il messaggio non inviato
            return error_msg

        print()  # newline dopo lo streaming

        reply = "".join(reply_chunks)
        self.context.append({"role": "assistant", "content": reply})

        # Sliding window sul contesto
        if len(self.context) > MAX_CONTEXT:
            self.context = self.context[-MAX_CONTEXT:]

        return reply

    # ------------------------------------------------------------------
    # Fallback senza streaming (usato solo se il modello cambia a runtime)
    # ------------------------------------------------------------------
    def send_message_no_stream(self, user_input: str) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=MAX_TOKENS,
            system=self.system,
            messages=self.context,
        )
        reply = response.content[0].text
        print(f"{ENTITY_NAME}: {reply}")
        self.context.append({"role": "assistant", "content": reply})
        return reply

    def close(self):
        self.log.close()


# ---------------------------------------------------------------------------
# Entry point — loop principale
# ---------------------------------------------------------------------------
def main():
    print(f"\n🧠  {ENTITY_NAME} — Parla con il tuo alter ego.")
    print("     Scrivi 'esci' per terminare. 'log' per vedere gli ultimi scambi.\n")

    chat = WarLog()       # inizializza il DB prima di KorsicaChat
    chat.close()          # solo per assicurare che data/ esista

    session = KorsicaChat()

    welcome = "Korsica è qui. Parla."
    print(f"{ENTITY_NAME}: {welcome}\n")
    session.log.save("assistant", welcome)

    while True:
        try:
            user_input = input("Tu: ").strip()
        except (KeyboardInterrupt, EOFError):
            farewell = "Interrotto. A dopo."
            print(f"\n{ENTITY_NAME}: {farewell}")
            session.log.save("assistant", farewell)
            break

        if not user_input:
            continue

        if user_input.lower() == "esci":
            farewell = "A dopo. Ricorda chi sei."
            print(f"{ENTITY_NAME}: {farewell}")
            session.log.save("user", user_input)
            session.log.save("assistant", farewell)
            break

        if user_input.lower() == "log":
            print("\n── Ultimi scambi ──────────────────────────")
            for entry in session.log.last_n(10):
                print(f"[{entry['ts']}] {entry['role'].upper()}: {entry['content'][:120]}")
            print("────────────────────────────────────────────\n")
            continue

        session.log.save("user", user_input)
        reply = session.send_message(user_input)
        session.log.save("assistant", reply)

    session.close()


if __name__ == "__main__":
    main()
