#!/bin/bash
cd /mnt/c/Users/moust/Documents/skin/platform
source .venv/bin/activate
streamlit run frontend/dashboard.py --server.port 8501 --server.address localhost
