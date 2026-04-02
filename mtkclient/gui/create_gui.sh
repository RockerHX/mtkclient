#!/bin/sh

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
UIC_BIN="$SCRIPT_DIR/../../.venv/bin/pyside6-uic"

if [ ! -x "$UIC_BIN" ]; then
    UIC_BIN="pyside6-uic"
fi

"$UIC_BIN" "$SCRIPT_DIR/main_gui.ui" -o "$SCRIPT_DIR/main_gui.py"
"$UIC_BIN" "$SCRIPT_DIR/connect_info.ui" -o "$SCRIPT_DIR/connect_info_ui.py"
