#!/usr/bin/env bash
# Installs Sip Pet for the current user. No root needed.
#
#   ./install.sh               install, or update an existing installation
#   ./install.sh --autostart   ...and start it every time you log in
#   ./install.sh --uninstall   remove it again (your settings are kept)
set -euo pipefail

source_dir=$(cd "$(dirname "$0")" && pwd)
if [ "$(uname)" = Darwin ]; then exec "$source_dir/install-mac.sh" "$@"; fi
data=${XDG_DATA_HOME:-$HOME/.local/share}
app=$data/sip-pet
launcher=$HOME/.local/bin/sip-pet
menu_entry=$data/applications/sip-pet.desktop
login_entry=${XDG_CONFIG_HOME:-$HOME/.config}/autostart/sip-pet.desktop

autostart=no
uninstall=no
for option in "$@"; do
    case $option in
        --autostart) autostart=yes ;;
        --uninstall) uninstall=yes ;;
        -h|--help) sed -n '2,6s/^# \{0,1\}//p' "$0"; exit 0 ;;
        *) echo "Unknown option: $option (try --help)" >&2; exit 2 ;;
    esac
done

if [ $uninstall = yes ]; then
    rm -f "$launcher" "$menu_entry" "$login_entry"
    # only delete the folder if it really is our installation
    if [ -f "$app/main.py" ]; then rm -rf "$app"; fi
    echo "Sip Pet is removed. Your settings stay in $HOME/.sip-pet."
    echo "If it is still running, quit it from the tray icon."
    exit 0
fi

if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
    echo "Sip Pet needs Python 3.9 or newer." >&2
    exit 1
fi
if ! python3 -c 'import venv, ensurepip' 2>/dev/null; then
    echo "Python's venv module is missing. On Ubuntu or Debian run:" >&2
    echo "    sudo apt install python3-venv" >&2
    exit 1
fi

echo "Installing Sip Pet into $app"
mkdir -p "$app/fonts"
rm -f "$app"/*.py                       # no leftovers from older versions
for file in "$source_dir"/*.py; do
    case $(basename "$file") in
        test_*) ;;
        *) cp "$file" "$app/" ;;
    esac
done
cp "$source_dir"/fonts/* "$app/fonts/"
cp "$source_dir/requirements.txt" "$app/"

[ -x "$app/.venv/bin/python" ] || python3 -m venv "$app/.venv"
echo "Fetching PySide6 (about 100 MB the first time)..."
"$app/.venv/bin/python" -m pip install --quiet --upgrade -r "$app/requirements.txt"
"$app/.venv/bin/python" "$app/icon.py" "$app/icon.png"

mkdir -p "$(dirname "$launcher")" "$(dirname "$menu_entry")"
cat > "$launcher" <<EOF
#!/bin/sh
exec "$app/.venv/bin/python" "$app/main.py" "\$@"
EOF
chmod +x "$launcher"

cat > "$menu_entry" <<EOF
[Desktop Entry]
Type=Application
Name=Sip Pet
Comment=A pixel pet that reminds you to drink
Exec="$launcher"
Icon=$app/icon.png
Terminal=false
Categories=Utility;
EOF

if [ $autostart = yes ]; then
    mkdir -p "$(dirname "$login_entry")"
    cp "$menu_entry" "$login_entry"
    echo "Sip Pet will start when you log in."
fi

echo
echo "Done! Start 'Sip Pet' from your app menu, or run: $launcher"
case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;
    *) echo "(Log out and in again to be able to type just 'sip-pet'.)" ;;
esac

# Qt needs this system library to open windows on X11, and Ubuntu doesn't ship it
ldconfig=$(command -v ldconfig || echo /sbin/ldconfig)
if [ "$(uname)" = Linux ] && [ -x "$ldconfig" ]; then
    # (no "| grep -q": with pipefail, grep leaving early would look like a failure)
    libraries=$("$ldconfig" -p)
    if [[ $libraries != *libxcb-cursor.so.0* ]]; then
        echo
        echo "One more thing: a system library is missing. Please run:"
        echo "    sudo apt install libxcb-cursor0"
    fi
fi
