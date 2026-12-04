import os
import datetime as dt

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title='University Student Spending Dashboard',
    page_icon='📊',
    layout='wide',
    initial_sidebar_state='expanded'
)

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
HEADER = '#0F172A'     # dark navy header
NAVY = '#1E3A8A'       # primary navy
SKY = '#0284C7'        # sky blue secondary
TEAL = '#14B8A6'
BG = '#F1F5F9'         # light slate background
CARD = '#FFFFFF'
BORDER = '#E2E8F0'
TEXT = '#0F172A'
MUTED = '#64748B'
TRACK = '#E2E8F0'
PALETTE = ['#1E3A8A', '#0284C7', '#14B8A6', '#3B82F6', '#64748B', '#38BDF8', '#312E81', '#5EEAD4']

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"], .stApp {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        color: {TEXT};
    }}
    .stApp {{ background-color: {BG}; }}

    /* Hide default chrome (keep header transparent so sidebar toggle still works) */
    #MainMenu, footer {{ visibility: hidden; }}
    header[data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stToolbar"], [data-testid="stDecoration"] {{ display: none; }}

    .block-container {{
        padding: 0 2rem 3rem 2rem !important;
        max-width: 100% !important;
    }}

    /* ---------- Top navy banner ---------- */
    .top-banner {{
        background: {HEADER};
        margin: 0 -2rem 1.5rem -2rem;
        padding: 1.6rem 2rem 1.4rem 2rem;
        display: flex; align-items: center; justify-content: space-between;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.25);
    }}
    .banner-title {{
        font-size: 1.6rem; font-weight: 700; letter-spacing: -0.02em; color: #FFFFFF;
        margin: 0;
    }}
    .banner-sub {{ font-size: 0.85rem; color: #94A3B8; margin-top: 0.2rem; }}
    .update-badge {{
        background: rgba(2, 132, 199, 0.18);
        border: 1px solid {SKY};
        color: #E0F2FE;
        padding: 0.45rem 0.9rem; border-radius: 999px;
        font-size: 0.8rem; font-weight: 500; white-space: nowrap;
    }}
    .update-badge b {{ color: #FFFFFF; font-weight: 600; }}

    /* ---------- Sidebar ---------- */
    [data-testid="stSidebar"] {{
        background: {CARD};
        border-right: 1px solid {BORDER};
    }}
    .side-title {{
        font-size: 0.75rem; font-weight: 700; letter-spacing: 0.08em;
        text-transform: uppercase; color: {NAVY}; margin: 0.25rem 0 0.75rem 0;
    }}
    [data-testid="stWidgetLabel"] p {{ font-size: 0.8rem; font-weight: 600; color: {MUTED}; }}

    /* Pills */
    button[data-testid="stBaseButton-pills"] {{
        background: #F8FAFC; color: {NAVY};
        border: 1px solid {BORDER}; border-radius: 999px;
    }}
    button[data-testid="stBaseButton-pills"]:hover {{
        border-color: {SKY}; color: {SKY};
    }}
    button[data-testid="stBaseButton-pillsActive"] {{
        background: {NAVY}; color: #FFFFFF;
        border: 1px solid {NAVY}; border-radius: 999px;
    }}
    button[data-testid="stBaseButton-pillsActive"] p {{ color: #FFFFFF; }}

    /* ---------- Cards ---------- */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: {CARD};
        border: 1px solid {BORDER} !important;
        border-radius: 12px !important;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
        padding: 0.4rem 0.6rem;
    }}
    .card-title {{ font-size: 0.95rem; font-weight: 600; color: {NAVY}; margin: 0.2rem 0 0 0; }}
    .card-sub {{ font-size: 0.75rem; color: {MUTED}; margin: 0 0 0.25rem 0; }}

    /* ---------- KPI cards ---------- */
    .kpi {{
        background: {CARD};
        border: 1px solid {BORDER};
        border-left: 4px solid {NAVY};
        border-radius: 12px;
        padding: 0.8rem 0.95rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
        height: 100%;
    }}
    .kpi.alt {{ border-left-color: {SKY}; }}
    .kpi-top {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
    .kpi-label {{ font-size: 0.72rem; font-weight: 600; color: {MUTED}; text-transform: uppercase; letter-spacing: 0.03em; }}
    .kpi-icon {{
        width: 28px; height: 28px; border-radius: 8px; flex-shrink: 0;
        display: flex; align-items: center; justify-content: center;
        font-size: 0.9rem; background: #E0F2FE;
    }}
    .kpi-value {{
        font-size: 1.45rem; font-weight: 700; letter-spacing: -0.02em;
        margin-top: 0.4rem; color: {TEXT}; line-height: 1.15; white-space: nowrap;
    }}
    .kpi-unit {{ font-size: 0.75rem; font-weight: 500; color: {MUTED}; margin-left: 4px; }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
CSV_PATH = 'cleaned_student_survey.csv'


@st.cache_data
def load_data():
    df = pd.read_csv(CSV_PATH)
    return df


df = load_data()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def show(obj, kind='chart'):
    """Render full-width, compatible with old and new Streamlit versions."""
    fn = st.plotly_chart if kind == 'chart' else st.dataframe
    kwargs = {'hide_index': True} if kind == 'table' else {}
    try:
        fn(obj, width='stretch', **kwargs)
    except TypeError:
        fn(obj, use_container_width=True, **kwargs)


def style_fig(fig, height=380):
    """Apply a consistent, clean navy-corporate style to every Plotly figure."""
    fig.update_layout(
        height=height,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, sans-serif', color=TEXT, size=12),
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation='h', yanchor='bottom', y=-0.3, xanchor='center', x=0.5,
                    title=None, font=dict(size=11, color=MUTED)),
        hoverlabel=dict(bgcolor='white', font_size=12, bordercolor=TRACK),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    fig.update_yaxes(gridcolor='#EDF1F7', zeroline=False, tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    return fig


def compact(x):
    """Abbreviate large numbers so KPI cards stay compact."""
    if abs(x) >= 1e9:
        return f'{x / 1e9:,.2f}B'
    if abs(x) >= 1e6:
        return f'{x / 1e6:,.2f}M'
    if abs(x) >= 1e4:
        return f'{x / 1e3:,.1f}K'
    return f'{x:,.0f}'


def kpi_card(icon, label, value, unit='', alt=False):
    unit_html = f'<span class="kpi-unit">{unit}</span>' if unit else ''
    cls = 'kpi alt' if alt else 'kpi'
    return f"""
    <div class="{cls}">
        <div class="kpi-top">
            <span class="kpi-label">{label}</span>
            <span class="kpi-icon">{icon}</span>
        </div>
        <div class="kpi-value">{value}{unit_html}</div>
    </div>
    """


def chart_header(title, subtitle):
    st.markdown(f'<p class="card-title">{title}</p><p class="card-sub">{subtitle}</p>', unsafe_allow_html=True)


def last_update_text():
    try:
        ts = dt.datetime.fromtimestamp(os.path.getmtime(CSV_PATH))
    except Exception:
        ts = dt.datetime.now()
    return ts.strftime('%d %b %Y, %H:%M')


# ---------------------------------------------------------------------------
# Top navy header
# ---------------------------------------------------------------------------
st.markdown(f"""
<div class="top-banner">
    <div>
        <div class="banner-title">📊 Bangladesh University Student Spending Dashboard</div>
        <div class="banner-sub">Spending behavior, monthly income and living arrangements of university students</div>
    </div>
    <div class="update-badge">🕒 Last Update: <b>{last_update_text()}</b></div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar slicers (pills)
# ---------------------------------------------------------------------------
all_univ_types = ['All'] + list(df['university_type'].dropna().unique())
all_years = ['All'] + list(df['year_of_study'].dropna().unique())
all_genders = ['All'] + list(df['gender'].dropna().unique())

with st.sidebar:
    st.markdown('<div class="side-title">Slicers</div>', unsafe_allow_html=True)
    selected_univ_type = st.pills('University Type', all_univ_types, selection_mode='single',
                                  default='All', key='pill_univ') or 'All'
    st.write('')
    selected_year = st.pills('Year of Study', all_years, selection_mode='single',
                             default='All', key='pill_year') or 'All'
    st.write('')
    selected_gender = st.pills('Gender', all_genders, selection_mode='single',
                               default='All', key='pill_gender') or 'All'

filtered_df = df.copy()
if selected_univ_type != 'All':
    filtered_df = filtered_df[filtered_df['university_type'] == selected_univ_type]
if selected_year != 'All':
    filtered_df = filtered_df[filtered_df['year_of_study'] == selected_year]
if selected_gender != 'All':
    filtered_df = filtered_df[filtered_df['gender'] == selected_gender]

# Derived (does not modify the source dataset columns)
filtered_df = filtered_df.assign(monthly_savings=filtered_df['monthly_income'] - filtered_df['monthly_spending'])

# ---------------------------------------------------------------------------
# KPI cards (6 in one row)
# ---------------------------------------------------------------------------
avg_income = filtered_df['monthly_income'].mean()
avg_spending = filtered_df['monthly_spending'].mean()
has_both = not pd.isna(avg_income) and not pd.isna(avg_spending)
ratio = (avg_spending / avg_income * 100) if (has_both and avg_income and avg_spending) else 0
total_income = filtered_df['monthly_income'].sum()
avg_savings = filtered_df['monthly_savings'].mean()

k1, k2, k3, k4, k5, k6 = st.columns(6)
with k1:
    st.markdown(kpi_card('👥', 'Sample Size', f'{len(filtered_df):,}', 'resp.'),
                unsafe_allow_html=True)
with k2:
    st.markdown(kpi_card('🏦', 'Total Income',
                         compact(total_income) if not filtered_df.empty else 'N/A',
                         'BDT' if not filtered_df.empty else '', alt=True),
                unsafe_allow_html=True)
with k3:
    st.markdown(kpi_card('💰', 'Avg Monthly Income',
                         f'{avg_income:,.0f}' if not pd.isna(avg_income) else 'N/A',
                         'BDT' if not pd.isna(avg_income) else ''),
                unsafe_allow_html=True)
with k4:
    st.markdown(kpi_card('🛒', 'Avg Monthly Spending',
                         f'{avg_spending:,.0f}' if not pd.isna(avg_spending) else 'N/A',
                         'BDT' if not pd.isna(avg_spending) else '', alt=True),
                unsafe_allow_html=True)
with k5:
    st.markdown(kpi_card('🐖', 'Avg Monthly Savings',
                         f'{avg_savings:,.0f}' if not pd.isna(avg_savings) else 'N/A',
                         'BDT' if not pd.isna(avg_savings) else ''),
                unsafe_allow_html=True)
with k6:
    st.markdown(kpi_card('📉', 'Spending/Income',
                         f'{ratio:.1f}%' if ratio else 'N/A', alt=True),
                unsafe_allow_html=True)

st.write('')

# ---------------------------------------------------------------------------
# Middle row: Sunburst | Grouped bar | Progress rings
# ---------------------------------------------------------------------------
m1, m2, m3 = st.columns([1, 1.2, 1])

# ---- Left: Sunburst (University Type -> Living Arrangement)
with m1:
    with st.container(border=True):
        chart_header('Student Distribution', 'University type → living arrangement')
        sun_df = filtered_df.dropna(subset=['university_type', 'living_arrangement'])
        if not sun_df.empty:
            fig_sun = px.sunburst(
                sun_df,
                path=['university_type', 'living_arrangement'],
                color_discrete_sequence=PALETTE
            )
            fig_sun.update_traces(
                insidetextorientation='radial',
                marker=dict(line=dict(color='white', width=2)),
                hovertemplate='%{label}<br>%{value} students<extra></extra>'
            )
            show(style_fig(fig_sun, height=380))
        else:
            st.info('No data available for the selected filters.')

# ---- Center: Grouped bar (Income vs Spending) with data labels
with m2:
    with st.container(border=True):
        chart_header('Monthly Income vs. Spending', 'Average amount in BDT by year of study')
        if not filtered_df.empty:
            grouped = (
                filtered_df.groupby('year_of_study')[['monthly_income', 'monthly_spending']]
                .mean()
                .reset_index()
                .melt(id_vars='year_of_study', var_name='Category', value_name='Amount (BDT)')
            )
            grouped['Category'] = grouped['Category'].map({
                'monthly_income': 'Monthly Income',
                'monthly_spending': 'Monthly Spending'
            })
            fig_group = px.bar(
                grouped,
                x='year_of_study',
                y='Amount (BDT)',
                color='Category',
                barmode='group',
                text_auto=',.0f',
                color_discrete_map={'Monthly Income': NAVY, 'Monthly Spending': TEAL},
                labels={'year_of_study': 'Year of Study'}
            )
            fig_group.update_traces(marker_line_width=0, textfont_size=10, textposition='outside', cliponaxis=False)
            fig_group.update_layout(bargap=0.3, bargroupgap=0.08)
            show(style_fig(fig_group, height=380))
        else:
            st.info('No data available for the selected filters.')

# ---- Right: 2x2 circular progress rings (living arrangement %)
with m3:
    with st.container(border=True):
        chart_header('Living Arrangement Share', 'Top 4 arrangements, % of students')
        la = filtered_df['living_arrangement'].dropna()
        if len(la) > 0:
            shares = (la.value_counts(normalize=True) * 100).head(4)
            xs = [(0.04, 0.46), (0.54, 0.96)]
            ys = [(0.62, 1.0), (0.14, 0.52)]
            ring_colors = [NAVY, SKY, TEAL, '#3B82F6']

            fig_rings = go.Figure()
            for i, (name, pct) in enumerate(shares.items()):
                r, c = divmod(i, 2)
                fig_rings.add_trace(go.Pie(
                    values=[pct, 100 - pct],
                    labels=[name, 'Other'],
                    hole=0.75,
                    sort=False,
                    direction='clockwise',
                    rotation=0,
                    marker=dict(colors=[ring_colors[i], TRACK], line=dict(color='white', width=1)),
                    textinfo='none',
                    showlegend=False,
                    hovertemplate='%{label}: %{value:.1f}%<extra></extra>',
                    domain=dict(x=list(xs[c]), y=list(ys[r]))
                ))
                cx = (xs[c][0] + xs[c][1]) / 2
                cy = (ys[r][0] + ys[r][1]) / 2
                fig_rings.add_annotation(
                    x=cx, y=cy, text=f'<b>{pct:.0f}%</b>', showarrow=False,
                    xref='paper', yref='paper', font=dict(size=20, color=TEXT)
                )
                fig_rings.add_annotation(
                    x=cx, y=ys[r][0] - 0.02, text=str(name), showarrow=False,
                    xref='paper', yref='paper', yanchor='top', font=dict(size=11, color=MUTED)
                )
            show(style_fig(fig_rings, height=380))
        else:
            st.info('No data available for the selected filters.')

st.write('')

# ---------------------------------------------------------------------------
# Bottom row: Savings trend line | Summary table
# ---------------------------------------------------------------------------
b1, b2 = st.columns([1.3, 1])

with b1:
    with st.container(border=True):
        chart_header('Average Monthly Savings Trend', 'Income minus spending (BDT) by year of study')
        trend_df = filtered_df.dropna(subset=['year_of_study', 'monthly_savings'])
        if not trend_df.empty:
            trend = trend_df.groupby('year_of_study')['monthly_savings'].mean().reset_index()
            fig_trend = px.line(
                trend,
                x='year_of_study',
                y='monthly_savings',
                markers=True,
                line_shape='spline',
                labels={'year_of_study': 'Year of Study', 'monthly_savings': 'Avg Savings (BDT)'}
            )
            fig_trend.update_traces(
                line=dict(color=SKY, width=3),
                marker=dict(size=9, color=NAVY, line=dict(color='white', width=2)),
                fill='tozeroy', fillcolor='rgba(2, 132, 199, 0.12)',
                hovertemplate='%{x}<br>%{y:,.0f} BDT<extra></extra>'
            )
            show(style_fig(fig_trend, height=360))
        else:
            st.info('No data available for the selected filters.')

with b2:
    with st.container(border=True):
        chart_header('Summary by University Type', 'Key averages for the current selection')
        if not filtered_df.empty:
            summary = (
                filtered_df.groupby('university_type')
                .agg(Respondents=('monthly_income', 'size'),
                     **{'Avg Income': ('monthly_income', 'mean'),
                        'Avg Spending': ('monthly_spending', 'mean'),
                        'Avg Savings': ('monthly_savings', 'mean')})
                .reset_index()
                .rename(columns={'university_type': 'University Type'})
            )
            summary['Spend / Income %'] = (summary['Avg Spending'] / summary['Avg Income'] * 100)
            summary = summary.round(1)
            show(summary, kind='table')
        else:
            st.info('No data available to compute the summary.')
