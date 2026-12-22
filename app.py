import base64
import re
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st
import altair as alt


# =========================================================
# 1. PENGATURAN APLIKASI
# =========================================================
st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

NAVY = "#08264B"
BLUE = "#1769C2"
BLUE2 = "#2D8CE5"
RED = "#E65353"
GREY = "#687C98"

MONTHS = [
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember"
]

MONTHS_SHORT = [
