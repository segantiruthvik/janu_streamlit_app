# JANU ENTERPRISE – Streamlit + Firestore Starter

This is a minimal, production-ready starter for your lightweight ordering site.
- Public catalog (shows only `available == true`)
- Search, cart, WhatsApp checkout
- Admin page (passcode `janu` by default) for CRUD + availability + ordering

## Quick start

1) **Create Firebase project** (Firestore + Storage in `asia-south1`).
2) **Create a Service Account key** (JSON) and paste into `.streamlit/secrets.toml` under `[gcp_service_account]`.
3) Set `ADMIN_PASSCODE` and `WHATSAPP_NUMBER` in `.streamlit/secrets.toml`.
4) Install deps:
```bash
pip install -r requirements.txt
```
5) Run locally:
```bash
streamlit run app.py
```
6) Go to `/pages/1_Admin.py` to manage products.

## Notes
- Reordering uses fractional ranks (10,20,30… insert averages).
- Images: paste a public URL (you can store in Firebase Storage).

