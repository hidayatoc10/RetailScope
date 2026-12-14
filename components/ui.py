"""Komponen presentasi Streamlit."""
from html import escape

import streamlit as st


def inject_style():
    st.markdown("""
    <style>
    .block-container {max-width: 1440px; padding-top: 3.5rem; padding-bottom: 3rem;}
    [data-testid="stSidebar"] {background: #17233C;}
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] .stRadio span {color: #E8EEF8;}
    [data-testid="stSidebar"] .stButton button {background:#2B3D59; border:1px solid #465A78; color:white;}
    [data-testid="stSidebar"] .stRadio label {font-weight: 600;}
    h1,h2,h3 {color:#17233C; letter-spacing:-.03em;}
    h1 {font-size:2.25rem !important; font-weight:750 !important;}
    h2 {font-size:1.42rem !important; margin-top:.6rem !important;}
    div[data-testid="stVerticalBlockBorderWrapper"] {background: #fff; border-color:#E5EBF3; border-radius:16px;}
    div[data-testid="stMetric"] {background:#fff; border:1px solid #E5EBF3; border-radius:14px; padding:17px 20px;}
    div[data-testid="stMetricLabel"] {color:#5F7088;}
    div[data-testid="stMetricValue"] {color:#17233C; font-size:1.75rem;}
    .rs-eyebrow {color:#2563EB; text-transform:uppercase; font-weight:750; letter-spacing:.12em; font-size:.72rem; margin-bottom:.25rem;}
    .rs-subtitle {color:#66768D; font-size:1.02rem; margin-top:-.55rem; margin-bottom:1.4rem;}
    .rs-card {background:white; border:1px solid #E5EBF3; border-radius:16px; padding:20px 22px; margin-bottom:14px;}
    .rs-card h3 {font-size:1rem; margin:0 0 .5rem 0;}
    .rs-card p {color:#5F7088; margin:0; line-height:1.5;}
    .rs-insight {border-left:4px solid #2563EB; background:#F0F5FF; border-radius:0 12px 12px 0; padding:14px 18px; color:#243A5E; margin:8px 0 20px;}
    .rs-brand {font-size:1.45rem; font-weight:800; letter-spacing:-.045em; color:white; padding:5px 0 0;}
    .rs-brand span {color:#6AA3FF;}
    .rs-sidecopy {color:#AFC0D8; font-size:.78rem; margin:0 0 20px;}
    .rs-footer {font-size:.78rem; color:#8190A6; margin-top:1.5rem;}
    @media(max-width: 700px) {.block-container {padding:3rem .8rem 2rem;} h1 {font-size:1.75rem !important;}}
    </style>
    """, unsafe_allow_html=True)


def header(eyebrow: str, title: str, subtitle: str):
    st.markdown(f'<div class="rs-eyebrow">{escape(eyebrow)}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="rs-subtitle">{escape(subtitle)}</div>', unsafe_allow_html=True)


def card(title: str, description: str):
    st.markdown(f'<div class="rs-card"><h3>{escape(title)}</h3><p>{escape(description)}</p></div>', unsafe_allow_html=True)


def insight(message: str):
    st.markdown(f'<div class="rs-insight">{escape(message)}</div>', unsafe_allow_html=True)


def section(title: str, caption: str = ""):
    st.subheader(title)
    if caption:
        st.caption(caption)


def empty_state():
    st.info("Tidak ada penjualan untuk kombinasi filter ini. Ubah periode, negara, atau produk.")
