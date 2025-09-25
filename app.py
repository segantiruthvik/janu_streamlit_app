import os
import streamlit as st
from db import init_db, list_products_instock, get_db
from utils import wa_link, money, show_image, notify

ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "janu")
BUSINESS_PHONE = os.getenv("BUSINESS_PHONE", "+919999999999")

st.set_page_config(page_title="JANU ENTERPRISE – Premium Quality Food Distribution", layout="wide")
init_db()

# state
if "cart" not in st.session_state:
    st.session_state.cart = {}

# header
st.markdown(
    """
    <div style="padding:12px 0;">
      <h2 style="margin:0; color:#8a3b00;">JANU ENTERPRISE – Premium Quality Food Distribution</h2>
      <div style="color:#7a4a16;">Clean, simple ordering. No login. WhatsApp checkout.</div>
    </div>
    """,
    unsafe_allow_html=True
)

# top bar
c1, c2 = st.columns([6,2])
with c1:
    search_text = st.text_input("Search products", "", placeholder="Search by name, brand, or description")
with c2:
    total_items = sum(st.session_state.cart.values())
    st.markdown(f"**🛒 Cart:** {total_items} item(s)")

st.markdown("---")
st.markdown("### Catalog")

# product grid
products = list_products_instock(search_text)
if not products:
    st.info("No matching in-stock products.")
else:
    cols = st.columns(2)
    for i, p in enumerate(products):
        col = cols[i % 2]
        with col:
            with st.container(border=True):
                img = p["image_url"] or "https://via.placeholder.com/300?text=No+Image"
                show_image(img)
                st.markdown(f"**{p['name']}**  \n{p['brand'] or ''}")
                if p["description"]:
                    st.caption(p["description"])
                st.markdown(f"**Price:** {money(p['price'])}")
                st.markdown(f"**In Stock:** {p['quantity']}")
                qty = st.number_input(
                    f"Qty (#{p['id']})", min_value=1, max_value=int(p["quantity"]),
                    value=1, step=1, key=f"qty_{p['id']}"
                )
                if st.button("Add to Cart", key=f"add_{p['id']}"):
                    st.session_state.cart[p["id"]] = st.session_state.cart.get(p["id"], 0) + qty
                    notify(f"Added {qty} × {p['name']}", icon="✅")

# order summary
if st.session_state.cart:
    st.markdown("---")
    st.markdown("### Order Summary")
    conn = get_db()
    ids = list(st.session_state.cart.keys())
    placeholders = ",".join("?" for _ in ids)
    rows = conn.execute(f"SELECT * FROM products WHERE id IN ({placeholders})", ids).fetchall()

    lines = ["*JANU ENTERPRISE Order*"]
    total = 0.0
    for r in rows:
        q = st.session_state.cart.get(r["id"], 0)
        if q <= 0:
            continue
        sub = q * float(r["price"])
        total += sub
        lines.append(f"- {r['name']} x {q} @ {money(r['price'])} = {money(sub)}")
    lines.append(f"**Total: {money(total)}**")

    st.code("\n".join(lines), language="text")
    if st.button("Send on WhatsApp ➜"):
        link = wa_link(BUSINESS_PHONE, lines)
        st.markdown(f"[Open WhatsApp to send your order]({link})")
    if st.button("Clear Cart"):
        st.session_state.cart = {}
        st.rerun()
