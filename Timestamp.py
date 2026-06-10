#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Timestamp - Esporta i marcatori della timeline di DaVinci Resolve in un file .txt

Per ogni marcatore scrive una riga:  HH:MM:SS <testo del marcatore>
Il <testo> e' il campo "Note" (visibile nell'Indice degli Edit); se vuoto
viene usato il "Nome" del marcatore.

Avvio: Workspace > Scripts > Utility > Timestamp  (con una timeline aperta).

Include un sistema di auto-aggiornamento: all'avvio controlla se su GitHub
e' presente una versione piu' recente e propone un popup "Aggiornamento
Disponibile" con i pulsanti "Aggiorna ora" / "Piu' Tardi".
"""

import os
import sys

# ---------------------------------------------------------------------------
# Versione e auto-aggiornamento
# ---------------------------------------------------------------------------
VERSION = "1.0.0"
UPDATE_REPO = "WaxStefanoMusic/Plugin-Timestamp-DaVinci-Releases"
UPDATE_CHECK_TIMEOUT = 4   # secondi per la chiamata API
UPDATE_DOWNLOAD_TIMEOUT = 20
CHECK_FOR_UPDATES = True   # impostare a False per disattivare il controllo

# ---------------------------------------------------------------------------
# Configurazione export
# ---------------------------------------------------------------------------
# Cartella in cui salvare il .txt. Lasciare None per usare il Desktop
# (o la home se il Desktop non esiste).
OUTPUT_DIR = None

# Apri automaticamente il .txt al termine.
OPEN_FILE_WHEN_DONE = True


# ---------------------------------------------------------------------------
# Connessione a Resolve
# ---------------------------------------------------------------------------
def get_resolve():
    # Quando lo script parte dal menu di Resolve, "resolve" e' gia' nello scope globale.
    try:
        return resolve  # type: ignore  # noqa: F821
    except NameError:
        pass
    try:
        # Modulo fornito da DaVinci Resolve a runtime; il linter non lo trova
        # nel Python di sistema, da qui il type: ignore.
        import DaVinciResolveScript as dvr  # type: ignore[import-not-found]
        return dvr.scriptapp("Resolve")
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Conversione frame -> timecode HH:MM:SS (senza frame finali)
# ---------------------------------------------------------------------------
def frames_to_timecode(frame_number, fps):
    total_seconds = int(frame_number // fps)
    hrs = total_seconds // 3600
    mins = (total_seconds // 60) % 60
    sec = total_seconds % 60
    return "%02d:%02d:%02d" % (hrs, mins, sec)


# ---------------------------------------------------------------------------
# Utility varie
# ---------------------------------------------------------------------------
def notify(message):
    """Mostra un messaggio (best-effort con tkinter) e stampa sempre in console."""
    print(message)
    try:
        import tkinter
        from tkinter import messagebox
        root = tkinter.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        messagebox.showinfo("Timestamp", message)
        root.destroy()
    except Exception:
        pass


def default_output_dir():
    home = os.path.expanduser("~")
    desktop = os.path.join(home, "Desktop")
    return desktop if os.path.isdir(desktop) else home


def safe_filename(name):
    invalid = '<>:"/\\|?*'
    for ch in invalid:
        name = name.replace(ch, "_")
    return name.strip() or "Timeline"


def get_fps(timeline, project):
    for getter in (timeline.GetSetting, project.GetSetting):
        try:
            val = getter("timelineFrameRate")
            if val:
                return float(val)
        except Exception:
            pass
    return 25.0  # fallback ragionevole


# ---------------------------------------------------------------------------
# Auto-aggiornamento
# ---------------------------------------------------------------------------
def _parse_version(v):
    parts = []
    for chunk in str(v).strip().lstrip("vV").split("."):
        digits = "".join(c for c in chunk if c.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


def _is_newer(remote, local):
    try:
        return _parse_version(remote) > _parse_version(local)
    except Exception:
        return False


def check_for_update():
    """Ritorna (tag, asset_url) se esiste una release piu' nuova, altrimenti (None, None)."""
    import json
    import urllib.request

    url = "https://api.github.com/repos/%s/releases/latest" % UPDATE_REPO
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Timestamp-Plugin/%s" % VERSION,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=UPDATE_CHECK_TIMEOUT) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as exc:
        print("[Timestamp] update check skipped: %s" % exc)
        return None, None

    tag = (data.get("tag_name") or "").strip()
    if not tag or not _is_newer(tag, VERSION):
        return None, None

    asset_url = None
    for asset in data.get("assets") or []:
        if (asset.get("name") or "").lower() == "timestamp.py":
            asset_url = asset.get("browser_download_url")
            break

    if not asset_url:
        # fallback: file raw sul branch main del repo pubblico
        asset_url = "https://raw.githubusercontent.com/%s/main/Timestamp.py" % UPDATE_REPO

    return tag, asset_url


def update_dialog(new_version):
    """Popup 'Aggiornamento Disponibile' con due pulsanti. True = aggiorna ora."""
    try:
        import tkinter as tk
    except Exception:
        return False

    choice = {"go": False}
    root = tk.Tk()
    root.title("Timestamp")
    root.attributes("-topmost", True)
    root.resizable(False, False)

    tk.Label(
        root,
        text="Aggiornamento Disponibile",
        font=("Segoe UI", 12, "bold"),
        padx=24,
        pady=(18, 4),
    ).pack()
    tk.Label(
        root,
        text="E' disponibile una nuova versione del plugin Timestamp.\n"
             "Versione installata: %s     Nuova versione: %s" % (VERSION, new_version),
        padx=24,
        pady=(0, 14),
        justify="center",
    ).pack()

    btns = tk.Frame(root)
    btns.pack(padx=24, pady=(0, 18))

    def on_update():
        choice["go"] = True
        root.destroy()

    def on_later():
        choice["go"] = False
        root.destroy()

    tk.Button(btns, text="Aggiorna ora", width=14, command=on_update, default="active").pack(side="left", padx=6)
    tk.Button(btns, text="Piu' Tardi", width=14, command=on_later).pack(side="left", padx=6)

    root.protocol("WM_DELETE_WINDOW", on_later)
    root.update_idletasks()
    w, h = root.winfo_width(), root.winfo_height()
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry("+%d+%d" % ((sw - w) // 2, (sh - h) // 2))
    root.mainloop()
    return choice["go"]


def perform_update(asset_url):
    """Scarica la nuova versione e sovrascrive lo script. Ritorna True se ok."""
    import urllib.request

    try:
        target = os.path.realpath(__file__)
    except NameError:
        return False

    tmp = target + ".new"
    req = urllib.request.Request(
        asset_url,
        headers={"User-Agent": "Timestamp-Plugin/%s" % VERSION},
    )
    try:
        with urllib.request.urlopen(req, timeout=UPDATE_DOWNLOAD_TIMEOUT) as r:
            data = r.read()
        # sanity check minimo: deve essere uno script Python valido di Timestamp
        if len(data) < 200 or b"VERSION" not in data or b"GetMarkers" not in data:
            return False
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, target)
        return True
    except Exception as exc:
        print("[Timestamp] update failed: %s" % exc)
        try:
            os.remove(tmp)
        except Exception:
            pass
        return False


def run_update_check():
    """Esegue il flusso completo di check + popup + update. Ritorna True se
    e' stato installato un aggiornamento (caller dovrebbe terminare lo script)."""
    if not CHECK_FOR_UPDATES:
        return False
    latest, asset_url = check_for_update()
    if not latest or not asset_url:
        return False
    if not update_dialog(latest):
        return False
    if perform_update(asset_url):
        notify(
            "Aggiornamento installato (versione %s).\n"
            "Chiudi e riavvia DaVinci Resolve (oppure rilancia lo script) "
            "per usare la nuova versione." % latest
        )
        return True
    notify("Aggiornamento non riuscito.\nRiprova piu' tardi.")
    return False


# ---------------------------------------------------------------------------
# Export marcatori
# ---------------------------------------------------------------------------
def export_markers():
    resolve_app = get_resolve()
    if resolve_app is None:
        notify("Impossibile connettersi a DaVinci Resolve.\n"
               "Avvia lo script dal menu Workspace > Scripts con Resolve aperto.")
        return

    project = resolve_app.GetProjectManager().GetCurrentProject()
    if project is None:
        notify("Nessun progetto aperto.")
        return

    timeline = project.GetCurrentTimeline()
    if timeline is None:
        notify("Nessuna timeline aperta. Apri una timeline e riprova.")
        return

    markers = timeline.GetMarkers()  # { frameId: {color, duration, note, name, customData} }
    if not markers:
        notify("La timeline non contiene marcatori.")
        return

    fps = get_fps(timeline, project)
    start_frame = timeline.GetStartFrame()

    lines = []
    for frame_id in sorted(markers.keys()):
        m = markers[frame_id]
        note = (m.get("note") or "").strip()
        name = (m.get("name") or "").strip()
        text = note if note else name
        tc = frames_to_timecode(int(start_frame + frame_id), fps)
        lines.append("%s %s" % (tc, text) if text else tc)

    out_dir = OUTPUT_DIR or default_output_dir()
    try:
        if not os.path.isdir(out_dir):
            os.makedirs(out_dir)
    except Exception:
        out_dir = default_output_dir()

    timeline_name = safe_filename(timeline.GetName())
    out_path = os.path.join(out_dir, "Timestamp_%s.txt" % timeline_name)

    header = "Timestamp - %s\n%s\n\n" % (timeline.GetName(), "=" * 40)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(header)
        f.write("\n".join(lines))
        f.write("\n")

    msg = "Esportati %d marcatori in:\n%s" % (len(lines), out_path)
    print(msg)

    if OPEN_FILE_WHEN_DONE:
        try:
            if sys.platform.startswith("win"):
                os.startfile(out_path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.system('open "%s"' % out_path)
            else:
                os.system('xdg-open "%s"' % out_path)
        except Exception:
            notify(msg)
    else:
        notify(msg)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    if run_update_check():
        return
    export_markers()


if __name__ == "__main__":
    main()
