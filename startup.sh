#!/bin/sh
# Startup command Azure App Service (Linux). Port 8000 = default Azure; ganti jika perlu.
python -m streamlit run app.py --server.port "${PORT:-8000}" --server.address 0.0.0.0
