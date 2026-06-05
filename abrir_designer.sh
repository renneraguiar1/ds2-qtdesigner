#!/bin/bash
# Abre o Qt Designer com o arquivo pedidos.ui
DYLD_INSERT_LIBRARIES="" /Users/rener/Library/Python/3.9/lib/python/site-packages/PySide6/Designer.app/Contents/MacOS/Designer "$(dirname "$0")/pedidos.ui"
