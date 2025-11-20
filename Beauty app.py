import hashlib
import requests
import streamlit as st
from datetime import datetime, timezone

# ----------------------------
# CONFIG (API fournie par NEOMA)
# ----------------------------
API_URL = "https://script.google.com/macros/s/AKfycbyNZNOE1DYNbd4GbGTISJsGrnJ4PYCuip0yjSw3Lr8KkD6-kadKI9mfpKNfiAHEWb0Osw/exec"

# Deadlines en UTC (comme dans commit_client.py)
COMMIT_DEADLINE_UTC = datetime(2025, 11, 30, 22, 59, 59, tzinfo=timezone.utc)
REVEAL_OPEN_UTC = datetime(2025, 10, 21, 22, 0, 0, tzinfo=timezone.utc)


# ----------------------------
# FONCTIONS UTILES
# ----------------------------
def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def now_utc():
    return datetime.now(timezone.utc)


# ----------------------------
# INTERFACE STREAMLIT
# ----------------------------
st.set_page_config(page_title="Beauty Contest - Commit & Reveal")

st.title("🎯 NEOMA Beauty Contest – Commit & Reveal App")

phase = st.radio("Choisis une action :", ["Commit", "Reveal"], horizontal=True)
st.write("---")

# ---------------------------------------
# COMMIT
# ---------------------------------------
if phase == "Commit":

    st.header("🔐 Phase Commit")

    if now_utc() > COMMIT_DEADLINE_UTC:
        st.error("⛔ La période de commit est FERMÉE.")
    else:
        st.success("✅ La période de commit est OUVERTE.")

        uni_id = st.text_input("Ton NEOMA ID")
        number = st.number_input("Ton nombre (0-100)", min_value=0, max_value=100, step=1)
        nonce = st.text_input("Ton nonce secret", type="password")

        if st.button("Envoyer Commit"):

            if not uni_id or not nonce:
                st.error("❗ ID et nonce obligatoires.")
            else:
                preimage = f"{uni_id}|{int(number)}|{nonce}"
                commit_hash = sha256(preimage)

                st.write("### Voici ton commit :")
                st.code(f"Preimage : {preimage}")
                st.code(f"Hash : {commit_hash}")

                payload = {
                    "kind": "commit",
                    "uni_id": uni_id,
                    "commit": commit_hash
                }

                try:
                    resp = requests.post(API_URL, json=payload, timeout=10)
                    st.write("### Réponse du serveur :")
                    st.code(resp.text)
                except Exception as e:
                    st.error(f"Erreur réseau : {e}")


# ---------------------------------------
# REVEAL
# ---------------------------------------
if phase == "Reveal":

    st.header("📤 Phase Reveal")

    if now_utc() < REVEAL_OPEN_UTC:
        st.error("⛔ La période de reveal n'est pas encore ouverte.")
    else:
        st.success("✅ La période de reveal est OUVERTE.")

        uni_id = st.text_input("Ton NEOMA ID")
        number = st.number_input("Ton nombre (0-100)", min_value=0, max_value=100, step=1)
        nonce = st.text_input("Ton nonce secret", type="password")

        if st.button("Envoyer Reveal"):

            payload = {
                "kind": "reveal",
                "uni_id": uni_id,
                "number": int(number),
                "nonce": nonce
            }

            try:
                resp = requests.post(API_URL, json=payload, timeout=10)
                st.write("### Réponse du serveur :")
                st.code(resp.text)
            except Exception as e:
                st.error(f"Erreur réseau : {e}")

