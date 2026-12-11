#!/bin/sh
# Installs Sip Pet on a Mac, for the current user. No admin rights needed.
#
#   ./install-mac.sh               install, or update an existing installation
#   ./install-mac.sh --autostart   ...and start it every time you log in
#   ./install-mac.sh --uninstall   remove it again (your settings are kept)
set -eu

source_dir=$(cd "$(dirname "$0")" && pwd)
app="$HOME/Library/Application Support/SipPet"
bundle="$HOME/Applications/Sip Pet.app"
login_entry="$HOME/Library/LaunchAgents/local.sip-pet.plist"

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

if [ "$(uname)" != Darwin ]; then
    echo "This installer is for macOS. On Linux, run ./install.sh" >&2
    exit 1
fi

if [ $uninstall = yes ]; then
    rm -f "$login_entry"
    # only delete folders that really are our installation
    if [ -f "$bundle/Contents/MacOS/sip-pet" ]; then rm -rf "$bundle"; fi
    if [ -f "$app/main.py" ]; then rm -rf "$app"; fi
    echo "Sip Pet is removed. Your settings stay in $HOME/.sip-pet."
    echo "If it is still running, quit it from the menu bar icon."
    exit 0
fi

if ! python3 -c 'import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
    echo "Sip Pet needs Python 3.9 or newer." >&2
    echo "Get it from https://www.python.org/downloads/ or run: brew install python" >&2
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

# a small app bundle, so that it shows up in Spotlight and Launchpad
mkdir -p "$bundle/Contents/MacOS" "$bundle/Contents/Resources"
cat > "$bundle/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key><string>Sip Pet</string>
    <key>CFBundleIdentifier</key><string>local.sip-pet</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleExecutable</key><string>sip-pet</string>
    <key>CFBundleIconFile</key><string>icon</string>
    <key>LSUIElement</key><true/>
    <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
EOF
cat > "$bundle/Contents/MacOS/sip-pet" <<EOF
#!/bin/sh
exec "$app/.venv/bin/python" "$app/main.py" "\$@"
EOF
chmod +x "$bundle/Contents/MacOS/sip-pet"

"$app/.venv/bin/python" "$app/icon.py" "$app/icon.png"
if ! sips -s format icns "$app/icon.png" --out "$bundle/Contents/Resources/icon.icns" >/dev/null 2>&1
then
    echo "(Could not make the app icon; everything else works without it.)"
fi

if [ $autostart = yes ]; then
    mkdir -p "$(dirname "$login_entry")"
    cat > "$login_entry" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key><string>local.sip-pet</string>
    <key>ProgramArguments</key>
    <array>
        <string>$app/.venv/bin/python</string>
        <string>$app/main.py</string>
    </array>
    <key>RunAtLoad</key><true/>
</dict>
</plist>
EOF
    echo "Sip Pet will start when you log in."
fi

echo
echo "Done! Open 'Sip Pet' with Spotlight, or run: open \"$bundle\""
