#!/usr/bin/env bash
# Essai du client en conditions réelles, piloté depuis WSL (repris d'Attack of the Saiyans).
#   live_test.sh server <fichier .archipelago>  serveur Archipelago (WSL), à lancer en arrière-plan
#   live_test.sh client                         BizHawk Client de la copie Windows de Claude, en mode texte, en arrière-plan
#   live_test.sh to-server "/send Mark Milk" commande tapée dans la console du serveur
#   live_test.sh to-client "Mark"               texte tapé dans le client (ex. nom du joueur demandé)
#   live_test.sh logs                           dernières lignes des deux journaux
# Prérequis : le BizHawk de recherche ouvert avec la session ie2_research\test_session.luases (télécommande +
# connecteur), et l'apworld dans C:\Users\<moi>\archipelago\Archipelago-research\custom_worlds. Le client tourne sous
# Windows : en réseau NAT, WSL ne voit pas le connecteur de BizHawk (127.0.0.1 côté Windows).
set -euo pipefail

ARCHIPELAGO="${ARCHIPELAGO:-$HOME/Coding/ArchipelagoRom/Archipelago}"
WINDOWS_ARCHIPELAGO="${WINDOWS_ARCHIPELAGO:-/mnt/c/Users/aurej/archipelago/Archipelago-research}"
LIVE="${LIVE:-$HOME/.cache/ie2_live}"
PORT=38281
mkdir -p "$LIVE"

open_pipe() {  # crée un tube nommé et le garde ouvert en écriture, pour que le lecteur ne voie jamais sa fin
    rm -f "$1"
    mkfifo "$1"
    (sleep infinity > "$1" &)
}

case "${1:-}" in
    server)
        open_pipe "$LIVE/server_in"
        cd "$ARCHIPELAGO"
        exec .venv/bin/python MultiServer.py "$2" --port "$PORT" < "$LIVE/server_in" > "$LIVE/server.log" 2>&1
        ;;
    client)
        open_pipe "$LIVE/client_in"
        cd "$WINDOWS_ARCHIPELAGO"
        exec ./ArchipelagoLauncherDebug.exe "BizHawk Client" -- --nogui --connect "localhost:$PORT" \
            < "$LIVE/client_in" > "$LIVE/client.log" 2>&1
        ;;
    to-server) echo "$2" > "$LIVE/server_in" ;;
    to-client) echo "$2" > "$LIVE/client_in" ;;
    logs)
        tail -n 15 "$LIVE/server.log" 2>/dev/null || true
        echo "---"
        tail -n 15 "$(ls -t "$WINDOWS_ARCHIPELAGO"/logs/BizHawkClient_* | head -1)"
        ;;
    *)
        sed -n '2,10p' "$0"
        exit 1
        ;;
esac
