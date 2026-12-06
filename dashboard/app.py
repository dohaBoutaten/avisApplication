from pathlib import Path
import html
import random

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Mobile Reviews | IL-12",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATA_DIR = Path(__file__).parent / "data"

C = {
    "wine": "#761D3A",
    "wine2": "#963B5A",
    "rose": "#C66A8A",
    "rose_light": "#F8E8EE",
    "paper": "#FBF8F9",
    "ink": "#38232C",
    "muted": "#82747A",
    "green": "#438B72",
    "orange": "#D58A45",
    "blue": "#6689B8",
    "purple": "#9275B5",
    "white": "#FFFFFF",
    "line": "#EADDE2",
}

SENTIMENT_COLORS = {
    "Positif": C["green"],
    "Négatif": C["wine"],
    "Neutre": C["orange"],
}

# ============================================================
# STYLE
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --wine:#761D3A; --wine2:#963B5A; --rose:#C66A8A;
  --paper:#FBF8F9; --ink:#38232C; --muted:#82747A;
  --line:#EADDE2;
}
.stApp {background:var(--paper); color:var(--ink);}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.block-container {max-width:1550px;padding-top:1.5rem;padding-bottom:3rem;}
header[data-testid="stHeader"] {background:transparent;}
h1,h2,h3 {color:var(--ink)!important;letter-spacing:-.025em;}
h2 {font-size:1.25rem!important;font-weight:800!important;}
h3 {font-size:1.02rem!important;font-weight:700!important;}
p,label,.stCaption {color:var(--muted);}
hr {border-color:var(--line);margin:1.2rem 0;}
.hero {
  background:linear-gradient(115deg,#57142B 0%,#761D3A 48%,#B65D7C 100%);
  color:white;border-radius:22px;padding:27px 31px;margin-bottom:19px;
  box-shadow:0 12px 30px rgba(91,20,45,.16);
}
.hero-title {font-size:1.8rem;font-weight:800;line-height:1.2;color:white;}
.hero-sub {color:rgba(255,255,255,.82);margin-top:7px;font-size:.91rem;}
.hero-icon {
  width:58px;height:58px;border-radius:17px;background:rgba(255,255,255,.15);
  display:flex;align-items:center;justify-content:center;font-size:27px;
}
.eyebrow {text-transform:uppercase;letter-spacing:.13em;font-size:.7rem;
  font-weight:800;color:#F2C9D7;margin-bottom:7px;}
div[data-testid="stMetric"] {
  background:white;border:1px solid var(--line);border-radius:17px;
  padding:17px 19px;box-shadow:0 5px 18px rgba(78,31,49,.045);
}
div[data-testid="stMetric"] label {color:var(--muted)!important;font-size:.8rem;}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  color:var(--wine)!important;font-weight:800;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-color:var(--line)!important;border-radius:16px!important;background:white;
}
.stTabs [data-baseweb="tab-list"] {
  gap:7px;background:#F0E5E9;padding:7px;border-radius:15px;
}
.stTabs [data-baseweb="tab"] {
  border-radius:10px;padding:10px 17px;color:#6D5360;font-weight:700;
}
.stTabs [aria-selected="true"] {background:var(--wine)!important;color:white!important;}
.stButton button,.stDownloadButton button {
  border-radius:10px;border:1px solid #E4CBD4;color:var(--wine);
  background:white;font-weight:700;transition:.2s;
}
.stButton button:hover,.stDownloadButton button:hover {
  border-color:var(--wine);color:var(--wine);background:#FFF8FA;
}
.stCheckbox label {color:#49343D!important;font-weight:500;}
div[data-testid="stDataFrame"] {border:1px solid var(--line);border-radius:12px;}
.section-head {display:flex;align-items:center;gap:10px;margin:.3rem 0 .25rem;}
.section-head span {font-size:1.25rem;}
.section-desc {font-size:.87rem;color:var(--muted);margin:0 0 1rem 0;}
.info-card {
  background:white;border:1px solid var(--line);border-radius:15px;
  padding:15px 17px;height:100%;
}
.info-label {font-size:.75rem;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.06em;}
.info-value {font-size:1.1rem;color:var(--wine);font-weight:800;margin-top:5px;}
.soft-note {background:#F8E8EE;border-left:4px solid #963B5A;padding:12px 15px;
  border-radius:8px;color:#654452;font-size:.88rem;}
.selected-app {
  display:inline-block;background:#F8E8EE;color:#761D3A;border:1px solid #EAD0DA;
  padding:5px 10px;border-radius:999px;margin:3px;font-size:.78rem;font-weight:700;
}
.small-muted {color:var(--muted);font-size:.8rem;}
</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPERS
# ============================================================
@st.cache_data(ttl=60, show_spinner=False)
def load_table(name: str) -> pd.DataFrame:
    folder = DATA_DIR / name
    if not folder.exists():
        return pd.DataFrame()
    files = sorted(folder.glob("part-*.csv"))
    if not files:
        return pd.DataFrame()
    frames = []
    for file in files:
        try:
            frames.append(pd.read_csv(file))
        except Exception:
            try:
                frames.append(pd.read_csv(file, encoding="latin-1"))
            except Exception:
                pass
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def clean_hudi_columns(df):
    return df.loc[:, ~df.columns.astype(str).str.startswith("_hoodie_")].copy()


def number(value, decimals=0):
    try:
        return f"{float(value):,.{decimals}f}".replace(",", " ").replace(".", ",")
    except (TypeError, ValueError):
        return "—"


def normalize_sentiment(value):
    raw = str(value).strip().lower()
    aliases = {
        "positive": "Positif", "positif": "Positif", "pos": "Positif",
        "negative": "Négatif", "negatif": "Négatif", "négatif": "Négatif", "neg": "Négatif",
        "neutral": "Neutre", "neutre": "Neutre", "neu": "Neutre",
    }
    return aliases.get(raw, str(value).capitalize())


def safe_sum(df, col):
    if col not in df.columns:
        return 0
    return pd.to_numeric(df[col], errors="coerce").fillna(0).sum()


def section(title, description=None, icon=""):
    st.markdown(
        f'<div class="section-head"><span>{icon}</span><h2 style="margin:0">{title}</h2></div>',
        unsafe_allow_html=True,
    )
    if description:
        st.markdown(f'<div class="section-desc">{description}</div>', unsafe_allow_html=True)


def style_fig(fig, height=360, show_legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=20, t=28, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color=C["ink"], size=12),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            xanchor="left", x=0, font=dict(size=11)
        ) if show_legend else dict(visible=False),
        hoverlabel=dict(bgcolor="white", bordercolor=C["line"], font_color=C["ink"]),
    )
    fig.update_xaxes(showline=False, zeroline=False, gridcolor="#F0E7EA")
    fig.update_yaxes(showline=False, zeroline=False, gridcolor="#F0E7EA")
    return fig


def sentiment_totals(df):
    result = {"Positif": 0, "Négatif": 0, "Neutre": 0}
    if df.empty or not {"sentiment_label", "review_count"}.issubset(df.columns):
        return result
    grouped = df.groupby("sentiment_label")["review_count"].sum()
    for label in result:
        result[label] = int(grouped.get(label, 0))
    return result


# ============================================================
# LOAD DATA
# ============================================================
summary = clean_hudi_columns(load_table("app_summary"))
by_sentiment = clean_hudi_columns(load_table("sentiment_by_app"))
global_sentiment = clean_hudi_columns(load_table("sentiment_global"))
classification = clean_hudi_columns(load_table("classification"))
topics = clean_hudi_columns(load_table("lda_topics"))

if summary.empty and by_sentiment.empty:
    st.markdown("""
    <div class="hero"><div class="eyebrow">Plateforme Big Data · IL-12</div>
    <div class="hero-title">📱 Analyse des avis sur les applications mobiles</div>
    <div class="hero-sub">Kafka · Spark · Apache Hudi · MLlib</div></div>
    """, unsafe_allow_html=True)
    st.warning("Aucune donnée analytique n'est disponible pour le moment.")
    st.info("Vérifie le DAG Airflow d'export et les fichiers CSV dans dashboard/data/.")
    st.stop()

for frame in (summary, by_sentiment):
    if "app_name" in frame.columns:
        frame["app_name"] = frame["app_name"].astype(str)

if "sentiment" in by_sentiment.columns:
    by_sentiment["sentiment_label"] = by_sentiment["sentiment"].map(normalize_sentiment)
if "sentiment" in global_sentiment.columns:
    global_sentiment["sentiment_label"] = global_sentiment["sentiment"].map(normalize_sentiment)

if "sentiment_label" in by_sentiment.columns:
    by_sentiment["sentiment_label"] = by_sentiment["sentiment_label"].map(normalize_sentiment)

# ============================================================
# HEADER
# ============================================================
st.markdown("""
<div class="hero">
  <div style="display:flex;align-items:center;gap:18px">
    <div class="hero-icon">📱</div>
    <div>
      <div class="eyebrow">Plateforme décisionnelle · Projet IL-12</div>
      <div class="hero-title">Analyse des avis sur les applications mobiles</div>
      <div class="hero-sub">Comprendre les sentiments, comparer les applications et évaluer les modèles IA</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

with st.expander("⚙️ Actualisation et état des données", expanded=False):
    col_refresh, col_info = st.columns([1, 3])
    with col_refresh:
        if st.button("↻ Actualiser les données", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with col_info:
        st.caption("Les exports CSV sont relus depuis dashboard/data/. Cache de lecture : 60 secondes.")

# ============================================================
# APPLICATION FILTER
# ============================================================
all_apps = sorted(
    (set(summary["app_name"].dropna().astype(str)) if "app_name" in summary else set())
    | (set(by_sentiment["app_name"].dropna().astype(str)) if "app_name" in by_sentiment else set())
)

if "selected_apps" not in st.session_state:
    st.session_state.selected_apps = set(random.sample(all_apps, min(20, len(all_apps))))

st.session_state.selected_apps = set(st.session_state.selected_apps) & set(all_apps)

section("Filtrer les applications", "Choisis les applications à inclure dans les indicateurs et les graphiques.", "🎯")
with st.container(border=True):
    head1, head2 = st.columns([3, 1])
    with head1:
        st.markdown(
            f"**{len(st.session_state.selected_apps)} / {len(all_apps)}** applications sélectionnées"
        )
    with head2:
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Tout", use_container_width=True):
                st.session_state.selected_apps = set(all_apps)
                for app in all_apps:
                    st.session_state[f"app_check_{app}"] = True
                st.rerun()
        with b2:
            if st.button("Aucune", use_container_width=True):
                st.session_state.selected_apps = set()
                for app in all_apps:
                    st.session_state[f"app_check_{app}"] = False
                st.rerun()

    search_app = st.text_input(
        "Rechercher", placeholder="🔎 Rechercher une application...",
        label_visibility="collapsed", key="app_search",
    )
    matching_apps = [a for a in all_apps if search_app.casefold() in a.casefold()]
    selected_first = [a for a in matching_apps if a in st.session_state.selected_apps]
    others = [a for a in matching_apps if a not in st.session_state.selected_apps]

    # La liste des applications cochées est repliable et toujours affichée en premier.
    with st.expander(f"⭐ Applications sélectionnées ({len(st.session_state.selected_apps)})", expanded=False):
        if st.session_state.selected_apps:
            st.caption("Décoche une application pour la retirer de l'analyse.")
            selected_cols = st.columns(3)
            for i, app in enumerate(selected_first):
                with selected_cols[i % 3]:
                    key = f"app_check_{app}"
                    checked = st.checkbox(app, value=True, key=key)
                    if checked:
                        st.session_state.selected_apps.add(app)
                    else:
                        st.session_state.selected_apps.discard(app)
                        st.rerun()
        else:
            st.info("Aucune application sélectionnée.")

    with st.expander(f"＋ Autres applications ({len(others)})", expanded=bool(search_app)):
        if others:
            other_cols = st.columns(3)
            for i, app in enumerate(others):
                with other_cols[i % 3]:
                    key = f"app_check_{app}"
                    checked = st.checkbox(app, value=False, key=key)
                    if checked:
                        st.session_state.selected_apps.add(app)
                        st.rerun()
        else:
            st.caption("Aucune autre application ne correspond à la recherche.")

selected_apps = sorted(st.session_state.selected_apps)
if not selected_apps:
    st.warning("Sélectionne au moins une application pour afficher les analyses.")
    st.stop()

# Chips de sélection
chips = "".join(
    f'<span class="selected-app">{html.escape(app)}</span>'
    for app in selected_apps[:12]
)
if len(selected_apps) > 12:
    chips += f'<span class="selected-app">+{len(selected_apps)-12} autres</span>'
st.markdown(chips, unsafe_allow_html=True)

filtered_summary = (
    summary[summary["app_name"].isin(selected_apps)].copy()
    if "app_name" in summary else summary.copy()
)
filtered_sentiment = (
    by_sentiment[by_sentiment["app_name"].isin(selected_apps)].copy()
    if "app_name" in by_sentiment else by_sentiment.copy()
)

# ============================================================
# KPI DATA
# ============================================================
reviews = int(safe_sum(filtered_summary, "total_reviews"))
if reviews == 0:
    reviews = int(safe_sum(filtered_sentiment, "review_count"))

positive = int(safe_sum(filtered_summary, "positive_count"))
negative = int(safe_sum(filtered_summary, "negative_count"))
neutral = int(safe_sum(filtered_summary, "neutral_count"))
if positive + negative + neutral == 0:
    totals = sentiment_totals(filtered_sentiment)
    positive, negative, neutral = totals["Positif"], totals["Négatif"], totals["Neutre"]

sent_total = positive + negative + neutral
positive_pct = positive / sent_total * 100 if sent_total else 0
negative_pct = negative / sent_total * 100 if sent_total else 0
neutral_pct = neutral / sent_total * 100 if sent_total else 0
apps_count = filtered_summary["app_name"].nunique() if "app_name" in filtered_summary else len(selected_apps)

# ============================================================
# TABS - DECISION DASHBOARD
# ============================================================
tab_overview, tab_compare, tab_mllib, tab_lda, tab_data = st.tabs([
    "📊  Vue d'ensemble",
    "📱  Comparaison des applications",
    "🧠  Intelligence artificielle",
    "💡  Thèmes & sujets",
    "🗂️  Explorer les données",
])

# ------------------------------------------------------------
# TAB 1 - OVERVIEW
# ------------------------------------------------------------
with tab_overview:
    section("Indicateurs clés", "Synthèse du corpus pour les applications actuellement sélectionnées.", "📌")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Avis analysés", number(reviews))
    k2.metric("Applications", number(apps_count))
    k3.metric("Avis positifs", f"{number(positive_pct, 1)} %", delta=f"{number(positive)} avis")
    k4.metric("Avis négatifs", f"{number(negative_pct, 1)} %", delta=f"{number(negative)} avis", delta_color="inverse")

    st.divider()
    left, right = st.columns([1, 1.35], gap="large")

    with left:
        section("Répartition des sentiments", "Proportion des avis positifs, négatifs et neutres.", "🍩")
        totals = {"Positif": positive, "Négatif": negative, "Neutre": neutral}
        if sum(totals.values()) > 0:
            pie = go.Figure(go.Pie(
                labels=list(totals.keys()), values=list(totals.values()),
                hole=.68, sort=False, textinfo="percent", textposition="outside",
                marker=dict(
                    colors=[SENTIMENT_COLORS[x] for x in totals],
                    line=dict(color="white", width=4),
                ),
                hovertemplate="%{label}<br>%{value:,.0f} avis<br>%{percent}<extra></extra>",
            ))
            pie.add_annotation(
                text=f"<b>{number(sum(totals.values()))}</b><br><span style='font-size:11px'>avis</span>",
                showarrow=False, font=dict(size=21, color=C["wine"]),
            )
            st.plotly_chart(style_fig(pie, 350, False), use_container_width=True)
        else:
            st.info("Aucune donnée de sentiment disponible.")

    with right:
        section("Applications les plus commentées", "Classement selon le volume d'avis.", "🏆")
        if {"app_name", "total_reviews"}.issubset(filtered_summary.columns):
            top = filtered_summary.copy()
            top["total_reviews"] = pd.to_numeric(top["total_reviews"], errors="coerce").fillna(0)
            top = top.nlargest(12, "total_reviews").sort_values("total_reviews")
            fig = go.Figure(go.Bar(
                x=top["total_reviews"], y=top["app_name"], orientation="h",
                marker=dict(color=top["total_reviews"], colorscale=[[0, "#E7A9BE"], [1, C["wine"]]]),
                text=top["total_reviews"].map(number), textposition="outside",
                hovertemplate="%{y}<br>%{x:,.0f} avis<extra></extra>",
            ))
            fig.update_layout(xaxis_title="Nombre d'avis", yaxis_title="")
            st.plotly_chart(style_fig(fig, max(350, 28 * len(top)), False), use_container_width=True)
        else:
            st.info("Le classement nécessite app_name et total_reviews.")

    st.divider()
    section("Lecture rapide", "Quelques indicateurs pour interpréter les résultats.", "🧭")
    r1, r2, r3 = st.columns(3)
    with r1:
        st.markdown(f'<div class="info-card"><div class="info-label">Sentiment dominant</div><div class="info-value">{"Positif" if positive >= max(negative, neutral) else "Négatif" if negative >= neutral else "Neutre"}</div></div>', unsafe_allow_html=True)
    with r2:
        st.markdown(f'<div class="info-card"><div class="info-label">Taux neutre</div><div class="info-value">{number(neutral_pct,1)} %</div></div>', unsafe_allow_html=True)
    with r3:
        st.markdown(f'<div class="info-card"><div class="info-label">Applications comparées</div><div class="info-value">{number(apps_count)}</div></div>', unsafe_allow_html=True)

# ------------------------------------------------------------
# TAB 2 - APP COMPARISON
# ------------------------------------------------------------
with tab_compare:
    section("Comparaison des sentiments", "Comparer le volume et la proportion des sentiments pour chaque application.", "📱")

    if not filtered_sentiment.empty and {"app_name", "sentiment_label", "review_count"}.issubset(filtered_sentiment.columns):
        pivot = filtered_sentiment.pivot_table(
            index="app_name", columns="sentiment_label", values="review_count",
            aggfunc="sum", fill_value=0,
        ).reset_index()
        sentiment_cols = [x for x in ["Positif", "Neutre", "Négatif"] if x in pivot.columns]

        if sentiment_cols:
            section("Volume des avis par application", "Les barres empilées montrent le nombre d'avis dans chaque catégorie.", "📊")
            fig = px.bar(
                pivot, x="app_name", y=sentiment_cols, barmode="stack",
                color_discrete_map=SENTIMENT_COLORS,
                labels={"app_name": "Application", "value": "Nombre d'avis", "variable": "Sentiment"},
            )
            fig.update_layout(xaxis_tickangle=-35, xaxis_title="", yaxis_title="Nombre d'avis")
            st.plotly_chart(style_fig(fig, 450), use_container_width=True)

            section("Structure des sentiments (%)", "La normalisation facilite la comparaison entre applications de tailles différentes.", "📈")
            rate = pivot.copy()
            denom = rate[sentiment_cols].sum(axis=1).replace(0, pd.NA)
            for col in sentiment_cols:
                rate[col] = rate[col] / denom * 100
            long = rate.melt(
                id_vars="app_name", value_vars=sentiment_cols,
                var_name="Sentiment", value_name="Part (%)",
            )
            fig = px.bar(
                long, x="app_name", y="Part (%)", color="Sentiment", barmode="group",
                color_discrete_map=SENTIMENT_COLORS,
                labels={"app_name": "Application"},
            )
            fig.update_layout(xaxis_tickangle=-35, yaxis_range=[0, 100], yaxis_title="Part des avis (%)")
            st.plotly_chart(style_fig(fig, 430), use_container_width=True)

            section("Meilleures et moins bonnes tendances", "Solde = taux positif − taux négatif. Un solde élevé indique une perception plus favorable.", "⚖️")
            opportunity = pivot.copy()
            for col in ["Positif", "Négatif", "Neutre"]:
                if col not in opportunity:
                    opportunity[col] = 0
            opportunity["total"] = opportunity[["Positif", "Négatif", "Neutre"]].sum(axis=1)
            opportunity = opportunity[opportunity["total"] > 0].copy()
            opportunity["taux_positif"] = opportunity["Positif"] / opportunity["total"] * 100
            opportunity["taux_negatif"] = opportunity["Négatif"] / opportunity["total"] * 100
            opportunity["solde"] = opportunity["taux_positif"] - opportunity["taux_negatif"]
            opportunity = opportunity.sort_values("solde")

            if not opportunity.empty:
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    y=opportunity["app_name"], x=opportunity["taux_positif"],
                    name="Part positive", orientation="h", marker_color=C["green"],
                ))
                fig.add_trace(go.Bar(
                    y=opportunity["app_name"], x=-opportunity["taux_negatif"],
                    name="Part négative", orientation="h", marker_color=C["wine"],
                    customdata=opportunity["taux_negatif"],
                    hovertemplate="%{y}<br>Négatif : %{customdata:.1f}%<extra></extra>",
                ))
                fig.update_layout(
                    barmode="relative", xaxis_title="Part des avis (%)", yaxis_title="",
                    xaxis=dict(
                        tickvals=[-100, -50, 0, 50, 100],
                        ticktext=["100% négatifs", "50%", "0", "50%", "100% positifs"],
                    ),
                )
                st.plotly_chart(style_fig(fig, max(360, 30 * len(opportunity))), use_container_width=True)
                best = opportunity.loc[opportunity["solde"].idxmax()]
                worst = opportunity.loc[opportunity["solde"].idxmin()]
                a, b = st.columns(2)
                a.success(f"Meilleur solde : **{best['app_name']}** ({number(best['solde'],1)} points).")
                b.warning(f"Point de vigilance : **{worst['app_name']}** ({number(worst['solde'],1)} points).")
        else:
            st.info("Les catégories de sentiments ne sont pas reconnues.")
    else:
        st.info("Les données détaillées par application ne sont pas disponibles.")

# ------------------------------------------------------------
# TAB 3 - MLlib
# ------------------------------------------------------------
with tab_mllib:
    section("Évaluation du modèle MLlib", "Comparer les sentiments réels et prédits par le modèle de classification.", "🧠")
    if not classification.empty and {"actual_sentiment", "predicted_sentiment"}.issubset(classification.columns):
        cls = classification[["actual_sentiment", "predicted_sentiment"]].dropna().copy()
        cls["actual_sentiment"] = cls["actual_sentiment"].astype(str)
        cls["predicted_sentiment"] = cls["predicted_sentiment"].astype(str)
        labels = sorted(set(cls["actual_sentiment"]) | set(cls["predicted_sentiment"]))
        matrix = pd.crosstab(
            pd.Categorical(cls["actual_sentiment"], categories=labels),
            pd.Categorical(cls["predicted_sentiment"], categories=labels),
            dropna=False,
        )
        matrix.index.name = "Sentiment réel"
        matrix.columns.name = "Sentiment prédit"

        total = len(cls)
        accuracy = (cls["actual_sentiment"] == cls["predicted_sentiment"]).mean() if total else 0
        weighted_precision = weighted_recall = weighted_f1 = 0.0
        for label in labels:
            tp = ((cls["actual_sentiment"] == label) & (cls["predicted_sentiment"] == label)).sum()
            fp = ((cls["actual_sentiment"] != label) & (cls["predicted_sentiment"] == label)).sum()
            fn = ((cls["actual_sentiment"] == label) & (cls["predicted_sentiment"] != label)).sum()
            support = (cls["actual_sentiment"] == label).sum()
            precision_label = tp / (tp + fp) if tp + fp else 0
            recall_label = tp / (tp + fn) if tp + fn else 0
            f1_label = 2 * precision_label * recall_label / (precision_label + recall_label) if precision_label + recall_label else 0
            weighted_precision += precision_label * support
            weighted_recall += recall_label * support
            weighted_f1 += f1_label * support

        precision = weighted_precision / total if total else 0
        recall = weighted_recall / total if total else 0
        f1 = weighted_f1 / total if total else 0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Accuracy", f"{accuracy*100:.2f} %")
        m2.metric("Précision pondérée", f"{precision*100:.2f} %")
        m3.metric("Rappel pondéré", f"{recall*100:.2f} %")
        m4.metric("F1-score pondéré", f"{f1*100:.2f} %")

        left, right = st.columns([1.35, 1])
        with left:
            section("Matrice de confusion", "La diagonale correspond aux prédictions correctes.", "▦")
            fig = px.imshow(
                matrix, text_auto=True, aspect="auto",
                color_continuous_scale=[[0, "#F8E8EE"], [.55, "#C66A8A"], [1, "#761D3A"]],
                labels=dict(x="Prédit", y="Réel", color="Nombre"),
            )
            fig.update_layout(xaxis_title="Sentiment prédit", yaxis_title="Sentiment réel")
            st.plotly_chart(style_fig(fig, 390, False), use_container_width=True)
        with right:
            section("Interprétation", "Résumé de la performance.", "📝")
            st.markdown(f"""
            <div class="info-card">
              <div class="info-label">Prédictions évaluées</div>
              <div class="info-value">{number(total)}</div>
              <hr>
              <div class="info-label">Taux de bonnes prédictions</div>
              <div class="info-value">{number(accuracy*100,2)} %</div>
              <p style="margin-top:12px">Le F1-score pondéré combine précision et rappel en tenant compte du nombre d'exemples de chaque classe.</p>
            </div>
            """, unsafe_allow_html=True)
        st.caption("Les métriques sont recalculées à partir des colonnes actual_sentiment et predicted_sentiment exportées.")
    else:
        st.info("Résultats de classification non disponibles. Vérifie le fichier dashboard/data/classification/.")

# ------------------------------------------------------------
# TAB 4 - LDA TOPICS
# ------------------------------------------------------------
with tab_lda:
    section("Découverte des thèmes avec LDA", "Les thèmes regroupent statistiquement les mots qui apparaissent fréquemment ensemble dans les avis.", "💡")
    if not topics.empty and {"topic_id", "term", "weight"}.issubset(topics.columns):
        lda = topics.copy()
        lda["weight"] = pd.to_numeric(lda["weight"], errors="coerce")
        lda["term"] = lda["term"].astype(str)
        lda = lda.dropna(subset=["topic_id", "term", "weight"])
        topic_ids = sorted(lda["topic_id"].unique(), key=lambda x: str(x))
        cols = st.columns(3)

        for idx, topic_id in enumerate(topic_ids):
            group = lda[lda["topic_id"] == topic_id].sort_values("weight", ascending=False).head(10)
            with cols[idx % 3]:
                words = group["term"].tolist()
                weights = group["weight"].tolist()
                st.markdown(f"""
                <div class="info-card">
                  <div class="info-label">Thème {html.escape(str(topic_id))}</div>
                  <div class="info-value" style="font-size:.95rem;line-height:1.7">
                    {html.escape(" · ".join(words[:5]))}
                  </div>
                  <p style="margin-top:8px">Principaux termes identifiés par le modèle.</p>
                </div>
                """, unsafe_allow_html=True)
                fig = go.Figure(go.Bar(
                    x=weights[::-1], y=words[::-1], orientation="h",
                    marker=dict(color=weights[::-1], colorscale=[[0, "#E7A9BE"], [1, "#761D3A"]]),
                    hovertemplate="%{y}<br>Poids : %{x:.5f}<extra></extra>",
                ))
                fig.update_layout(xaxis_title="Poids du terme", yaxis_title="")
                st.plotly_chart(style_fig(fig, 330, False), use_container_width=True)

        with st.expander("Comparer les mots dominants de tous les thèmes"):
            overview = (
                lda.sort_values(["topic_id", "weight"], ascending=[True, False])
                .groupby("topic_id").head(10).copy()
            )
            overview["weight"] = overview["weight"].round(5)
            st.dataframe(overview, use_container_width=True, hide_index=True)
    else:
        st.info("Résultats LDA non disponibles. Vérifie le fichier dashboard/data/lda_topics/.")

# ------------------------------------------------------------
# TAB 5 - DATA EXPLORER
# ------------------------------------------------------------
with tab_data:
    section("Explorer les données analytiques", "Consulter les tables exportées et télécharger les résultats au format CSV.", "🗂️")
    tables = {
        "Synthèse par application": filtered_summary,
        "Sentiment par application": filtered_sentiment,
        "Sentiment global": global_sentiment,
        "Classification MLlib": classification,
        "Thèmes LDA": topics,
    }
    table_choice = st.selectbox("Table à consulter", list(tables.keys()))
    table_df = tables[table_choice]
    if table_df.empty:
        st.info("Cette table ne contient pas de données.")
    else:
        st.caption(f"{number(len(table_df))} lignes · {number(len(table_df.columns))} colonnes")
        st.dataframe(table_df, use_container_width=True, hide_index=True)
        file_names = {
            "Synthèse par application": "app_summary",
            "Sentiment par application": "sentiment_by_app",
            "Sentiment global": "sentiment_global",
            "Classification MLlib": "classification",
            "Thèmes LDA": "lda_topics",
        }
        st.download_button(
            "⬇️ Télécharger cette table en CSV",
            data=table_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{file_names[table_choice]}.csv",
            mime="text/csv",
        )

# ============================================================
# FOOTER
# ============================================================
st.markdown("""
<hr>
<p class="small-muted" style="text-align:center;margin-top:18px">
Source analytique : tables Gold Hudi dans MinIO · Exports CSV alimentés par Airflow
<br>Projet Big Data IL-12 · Kafka · Spark · Apache Hudi · MLlib
</p>
""", unsafe_allow_html=True)
