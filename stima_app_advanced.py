import streamlit as st
import pandas as pd

st.set_page_config(page_title="Stima Avanzata PFD & P&ID", layout="wide")

# === Caricamento dati da Excel ===
@st.cache_data
def load_data():
    return pd.read_excel("dati_stima.xlsx")

df_dati = load_data()

# === Tariffe €/h per sede ===
tariffe = {
    "TPIL": 22.1,
    "SoGePro": 28.5,
    "PPC": 27,
    "TPBaku": 25.7,
    "PES": 28,
    "Energeco": 31,
    "Sengim": 36,
}

# === Titolo e configurazione iniziale ===
st.title("📊 Stima Avanzata Ore per Documentazione Tecnica (PFD / P&ID)")

st.markdown("""
Questa app consente di calcolare le **ore totali** e i **costi stimati** per la preparazione di documentazione tecnica
(PFD, P&ID), includendo stime veloci e dettagliate, supporto e tariffe per centro operativo.
""")

# === Parametri globali del progetto ===
with st.sidebar:
    st.header("🔧 Parametri Progetto")
    durata_progetto = st.number_input("Durata progetto (mesi)", min_value=1, value=6)
    centro_operativo = st.selectbox("Centro operativo", tariffe.keys())
    valuta = st.radio("Valuta", ["EUR"], horizontal=True)

tariffa = tariffe[centro_operativo]

# === Inserimento dati documenti con dropdown ===
st.subheader("📝 Documenti da stimare")

documenti_input = st.data_editor(
    pd.DataFrame(columns=["STIMA", "DOCUMENTO", "TOOL", "EMISSIONI", "COMPLESSITA'", "QTA"]),
    num_rows="dynamic",
    column_config={
        "STIMA": st.column_config.SelectboxColumn(
            "Tipo di Stima", options=["QUICK", "DETAILED"]
        ),
        "DOCUMENTO": st.column_config.SelectboxColumn(
            "Tipo Documento", options=["PFD", "P&ID"]
        ),
        "TOOL": st.column_config.SelectboxColumn(
            "Tool", options=["Autocad", "Microstation", "SmartPlant P&ID"]
        ),
        "EMISSIONI": st.column_config.SelectboxColumn(
            "Emissioni", options=["1", "2", "3", "4", "5", "AS BUILT"]
        ),
        "COMPLESSITA'": st.column_config.SelectboxColumn(
            "Complessità", options=["NUOVO", "ESISTENTE", "DRAFTING STANDARD", "DRAFTING COMPLESSO"]
        ),
        "QTA": st.column_config.NumberColumn(
            "Quantità", min_value=1, step=1
        )
    },
    key="tabella_input"
)

# === Calcolo ===
if st.button("🧮 Calcola Stime") and not documenti_input.empty:

    # Totali
    totale_quick = 0
    totale_detailed = 0
    ore_supporto = 0
    documenti_detailed = 0

    st.markdown("---")
    st.subheader("📈 Risultati per riga")

    for idx, riga in documenti_input.iterrows():
        stima_tipo = riga["STIMA"]
        documento = riga["DOCUMENTO"]
        tool = riga["TOOL"]
        emissione = str(riga["EMISSIONI"])
        complessita = riga["COMPLESSITA'"]
        qta = int(riga["QTA"])

        filtro = df_dati[
            (df_dati["STIMA"] == stima_tipo)
            & (df_dati["DOCUMENTO"] == documento)
            & (df_dati["TOOL"] == tool)
            & (df_dati["EMISSIONI"].astype(str) == emissione)
            & (df_dati["COMPLESSITA'"] == complessita)
        ]

        if filtro.empty:
            st.error(f"❌ Riga {idx+1}: combinazione non trovata nei dati.")
            continue

        ore_per_doc = filtro["ORE"].values[0]
        ore_totali_riga = ore_per_doc * qta

        if stima_tipo == "QUICK":
            totale_quick += ore_totali_riga
        elif stima_tipo == "DETAILED":
            totale_detailed += ore_totali_riga
            documenti_detailed += qta

        st.write(f"✅ Riga {idx+1}: {qta} x {ore_per_doc} h = **{ore_totali_riga} h**")

    # === Supporto (solo se ci sono documenti DETAILED) ===
    if documenti_detailed > 0:
        persone = (documenti_detailed // 150) + 1
        ore_supporto = persone * 160 * durata_progetto
        totale_detailed += ore_supporto

    # === Output finale ===
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⚡ Stima Veloce")
        st.write(f"Totale ore: **{totale_quick} h**")
        st.write(f"Totale costo: **€ {totale_quick * tariffa:,.2f}**")

    with col2:
        st.subheader("🔍 Stima Dettagliata")
        st.write(f"Totale ore (incluso supporto): **{totale_detailed} h**")
        st.write(f"Totale costo: **€ {totale_detailed * tariffa:,.2f}**")
        if ore_supporto > 0:
            st.caption(f"Incluse **{ore_supporto} h** di supporto ({persone} persone x {durata_progetto} mesi)")

    # === Confronto ===
    diff_ore = totale_detailed - totale_quick
    diff_costo = diff_ore * tariffa

    st.markdown("---")
    st.subheader("🔁 Confronto Stime")
    st.write(f"📌 Differenza ore: **{diff_ore:+} h**")
    st.write(f"📌 Differenza costo: **€ {diff_costo:+,.2f}**")

else:
    st.info("Inserisci almeno una riga per iniziare il calcolo.")

