# -*- coding: utf-8 -*-
"""
Energy Dashboard – OWID
@author: Sami
"""

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import plotly.express as px

# ======================
# CONFIG STREAMLIT
# ======================
st.set_page_config(page_title="Energy Dashboard", layout="wide")
st.title("🌍 Energy Dashboard")
st.caption("Source : Our World in Data (OWID)")

# ======================
# LOAD DATA
# ======================
@st.cache_data
def load_data():
    df = pd.read_csv("owid-energy-data.csv")
    df = df.dropna(subset=["country", "year"])
    return df

df = load_data()

# ======================
# SIDEBAR – FILTRES
# ======================
st.sidebar.header("🔎 Filtres")

# Pays
pays = st.sidebar.selectbox("Pays", sorted(df["country"].unique()))

# Année
annee = st.sidebar.slider(
    "Année", int(df["year"].min()), int(df["year"].max()), int(df["year"].max())
)

# Énergie pour la carte
energy_col = st.sidebar.selectbox(
    "Énergie pour la carte", 
    [
        "biofuel_share_energy",
        "hydro_share_energy",
        "solar_share_energy",
        "wind_share_energy"
    ]
)

# Filtrer DataFrame
df_country = df[(df["country"] == pays) & (df["year"] == annee)]

# ======================
# MIX ÉNERGÉTIQUE (PIE)
# ======================
st.subheader(f"⚡ Mix énergétique – {pays} ({annee})")

colonnes_mix = {
    "Biofuel": "biofuel_share_energy",
    "Hydro": "hydro_share_energy",
    "Solar": "solar_share_energy",
    "Wind": "wind_share_energy",
    "Other renewables": "other_renewables_share_energy",
    "Coal": "coal_share_energy",
    "Oil": "oil_share_energy",
    "Gas": "gas_share_energy",
}
df_country_mix = df_country[list(colonnes_mix.values())]

if not df_country_mix.empty:
    # Drop NaN et ne garder que les colonnes avec valeur
    mix = df_country_mix.iloc[0].dropna()
    
    # Adapter les labels uniquement aux colonnes non-NaN
    labels = [k for k, v in colonnes_mix.items() if pd.notna(df_country[v].values[0])]
    mix.index = labels
    
    # Graphique
    fig, ax = plt.subplots()
    ax.pie(
        mix.values,
        labels=mix.index,
        autopct="%1.1f%%",
        startangle=90
    )
    ax.set_title("Répartition (%)")
    ax.axis("equal")
    
    st.pyplot(fig)
else:
    st.warning("Aucune donnée de mix énergétique disponible pour ce pays / cette année.")

# ======================
# KPI PRINCIPAUX
# ======================
st.subheader("📊 Indicateurs clés")
col1, col2, col3 = st.columns(3)

if not df_country.empty:
    with col1:
        st.metric(
            "Électricité produite",
            f"{df_country['electricity_generation'].values[0]:,.0f} TWh"
        )
    with col2:
        st.metric(
            "Demande d'électricité",
            f"{df_country['electricity_demand'].values[0]:,.0f} TWh"
        )
    with col3:
        st.metric(
            "Électricité / habitant",
            f"{df_country['per_capita_electricity'].values[0]:,.0f} kWh"
        )
else:
    for col in [col1, col2, col3]:
        col.write("N/A")

# ======================
# ÉVOLUTION TEMPORELLE
# ======================
st.subheader(f"📈 Évolution de la production électrique – {pays}")
df_country_all = df[df["country"] == pays].set_index("year")

if not df_country_all.empty:
    st.line_chart(df_country_all["electricity_generation"], height=300)
    st.caption("Unité : TWh")
else:
    st.warning("Pas de données temporelles disponibles.")

# ======================
# PART FOSSILE DANS LE TEMPS
# ======================
st.subheader("🔥 Part des énergies fossiles")
cols_fossil = ["coal_share_energy", "oil_share_energy", "gas_share_energy"]

if not df_country_all.empty:
    st.area_chart(df_country_all[cols_fossil], height=300)
    st.caption("Unité : % de l'énergie totale")
else:
    st.warning("Pas de données fossiles disponibles.")

# ======================
# SOLAIRE – ÉVOLUTION
# ======================
st.subheader("☀️ Production solaire")
df_solar = df[df["country"] == pays].groupby("year", as_index=False)["solar_electricity"].sum().set_index("year")

if not df_solar.empty:
    st.bar_chart(df_solar, height=300)
    st.caption("Unité : TWh")
else:
    st.warning("Pas de données solaires disponibles.")

# ======================
# CARTE – PART DES ÉNERGIES
# ======================
st.subheader("🌐 Part des énergies par pays")

df_year = df[df["year"] == annee]

if not df_year.empty:
    fig_map = px.choropleth(
        df_year,
        locations="iso_code",      # OWID utilise iso_code
        color=energy_col,
        hover_name="country",
        color_continuous_scale="YlGn",
        labels={energy_col: "Part (%)"}
    )
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.warning("Pas de données pour la carte cette année.")

# ======================
# FOOTER
# ======================
st.markdown("---")
st.caption("Dashboard réalisé avec Streamlit • Données OWID")
