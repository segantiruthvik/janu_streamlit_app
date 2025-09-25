import urllib.parse
import streamlit as st

def wa_link(phone_e164: str, lines: list[str]) -> str:
    text = "\n".join(lines)
    encoded = urllib.parse.quote(text, safe="")
    phone = phone_e164.replace("+", "").replace(" ", "")
    return f"https://wa.me/{phone}?text={encoded}"

def money(v) -> str:
    try:
        return f"₹{float(v):,.2f}"
    except Exception:
        return str(v)

def show_image(src: str):
    """Compatibility: supports older/newer Streamlit image APIs."""
    try:
        st.image(src, use_container_width=True)
    except TypeError:
        st.image(src, use_column_width=True)

def notify(msg: str, icon: str | None = None):
    """Compatibility: toast fallback."""
    try:
        st.toast(msg, icon=icon)
    except Exception:
        st.info(msg)
