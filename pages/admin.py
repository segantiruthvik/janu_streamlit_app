import os
import streamlit as st
from db import (
    init_db, list_products_all, get_product, upsert_product,
    delete_product, reseed_ranks
)
from utils import show_image, money

ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "janu")

st.set_page_config(page_title="Admin – JANU ENTERPRISE", layout="wide")
init_db()

# session for admin auth
if "admin_authed" not in st.session_state:
    st.session_state.admin_authed = False

st.title("Admin – JANU ENTERPRISE")

# --- login gate ---
if not st.session_state.admin_authed:
    st.subheader("Login")
    pw = st.text_input("Enter admin password", type="password")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Login"):
            if pw == ADMIN_PASSWORD:
                st.session_state.admin_authed = True
                st.rerun()
            else:
                st.error("Wrong password")
    with c2:
        if st.button("Clear"):
            st.rerun()
    st.stop()

# --- logged in ui ---
top_c1, top_c2 = st.columns([6,1])
with top_c1:
    st.success("Logged in as admin")
with top_c2:
    if st.button("Logout"):
        st.session_state.admin_authed = False
        st.rerun()

st.markdown("---")
st.header("Products")

# Add / Edit form
with st.expander("➕ Add / Edit Product", expanded=False):
    products_all = list_products_all()
    choices = ["(New)"] + [f"{p['id']} – {p['name']}" for p in products_all]
    pick = st.selectbox("Choose product", choices)
    editing_id = None
    row = None
    if pick != "(New)":
        editing_id = int(pick.split("–")[0].strip())
        row = get_product(editing_id)

    name = st.text_input("Name", value=row["name"] if row else "")
    brand = st.text_input("Brand (optional)", value=row["brand"] if row else "")
    desc = st.text_area("Description (optional)", value=row["description"] if row else "")
    price = st.number_input("Price (₹)", min_value=0.0, value=float(row["price"]) if row else 0.0, step=1.0, format="%.2f")
    qty = st.number_input("Quantity", min_value=0, value=int(row["quantity"]) if row else 0, step=1)
    img = st.text_input("Image URL (optional)", value=row["image_url"] if row else "")
    rank = st.number_input("Display Rank (lower = earlier)", value=int(row["display_rank"]) if row else 1000, step=1)

    cA, cB, cC = st.columns(3)
    with cA:
        if st.button("Save"):
            data = {
                    "id": editing_id,
                    "name": (name or "").strip(),
                    "brand": (brand or "").strip() or None,
                    "description": (desc or "").strip() or None,
                    "price": float(price),
                    "quantity": int(qty),
                    "image_url": (img or "").strip() or None,
                    "display_rank": int(rank),
                }

            if not data["name"]:
                st.error("Name is required.")
            else:
                upsert_product(data)
                st.success("Saved successfully.")
                st.rerun()
    with cB:
        if editing_id and st.button("Delete", type="secondary"):
            delete_product(editing_id)
            st.success("Deleted.")
            st.rerun()
    with cC:
        if st.button("Reseed Ranks (10,20,30,…)"):
            reseed_ranks()
            st.success("Ranks reseeded.")
            st.rerun()

st.markdown("### Current Catalog (quick reorder with Up/Down)")
rows = list_products_all()
for r in rows:
    with st.container(border=True):
        c1, c2, c3, c4, c5, c6 = st.columns([3,2,1,1,1,2])
        with c1:
            st.markdown(f"**{r['name']}**")
            st.caption((r["brand"] or "") + (" — " + r["description"] if r["description"] else ""))
        with c2:
            st.markdown(f"Price: {money(r['price'])}\n\nStock: {int(r['quantity'])}")
        with c3:
            st.markdown(f"Rank: **{r['display_rank']}**")
        with c4:
            if st.button("⬆️", key=f"up_{r['id']}"):
                upsert_product({
                    "id": r["id"], "name": r["name"], "brand": r["brand"],
                    "description": r["description"], "price": r["price"],
                    "quantity": r["quantity"], "image_url": r["image_url"],
                    "display_rank": int(r["display_rank"]) - 1
                })
                st.rerun()
        with c5:
            if st.button("⬇️", key=f"down_{r['id']}"):
                upsert_product({
                    "id": r["id"], "name": r["name"], "brand": r["brand"],
                    "description": r["description"], "price": r["price"],
                    "quantity": r["quantity"], "image_url": r["image_url"],
                    "display_rank": int(r["display_rank"]) + 1
                })
                st.rerun()
        with c6:
            if r["image_url"]:
                show_image(r["image_url"])
