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
    initial_sidebar_state='collapsed'
)

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
BG = '#F4F6FA'
CARD = '#FFFFFF'
BORDER = '#E6E9F0'
TEXT = '#1F2937'
MUTED = '#6B7280'
PRIMARY = '#509EE3'   # Metabase-style blue
PALETTE = ['#509EE3', '#88BF4D', '#F9CF48', '#EF8C8C', '#A989C5', '#F2A86F', '#98D9D9', '#7172AD']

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

    /* Hide default chrome */
    #MainMenu, footer, header {{ visibility: hidden; }}
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {{ display: none; }}

    .block-container {{
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }}

    /* Any bordered container becomes a white rounded card */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: {CARD};
        border: 1px solid {BORDER} !important;
        border-radius: 14px !important;
        box-shadow: 0 1px 3px rgba(16, 24, 40, 0.06);
        padding: 0.4rem 0.6rem;
    }}

    /* Header */
    .dash-title {{
        font-size: 1.75rem; font-weight: 700; letter-spacing: -0.02em;
        margin: 0 0 0.25rem 0; color: {TEXT};
    }}
    .dash-subtitle {{
        font-size: 0.95rem; color: {MUTED}; margin-bottom: 1.25rem; max-width: 820px;
        line-height: 1.5;
    }}

    /* Card headings */
    .card-title {{ font-size: 1rem; font-weight: 600; color: {TEXT}; margin: 0.2rem 0 0 0; }}
    .card-sub {{ font-size: 0.8rem; color: {MUTED}; margin: 0 0 0.25rem 0; }}

    /* KPI cards */
    .kpi {{
        background: {CARD};
        border: 1px solid {BORDER};
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 1px 3px rgba(16, 24, 40, 0.06);
        height: 100%;
    }}
    .kpi-top {{ display: flex; align-items: center; justify-content: space-between; }}
    .kpi-label {{ font-size: 0.85rem; font-weight: 500; color: {MUTED}; }}
    .kpi-icon {{
        width: 34px; height: 34px; border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.05rem; background: #EDF5FC;
    }}
    .kpi-value {{
        font-size: 1.85rem; font-weight: 700; letter-spacing: -0.02em;
        margin-top: 0.55rem; color: {TEXT}; line-height: 1.15;
    }}
    .kpi-unit {{ font-size: 0.9rem; font-weight: 500; color: {MUTED}; margin-left: 4px; }}

    /* Filter labels */
    [data-testid="stWidgetLabel"] p {{ font-size: 0.8rem; font-weight: 600; color: {MUTED}; }}
    div[data-baseweb="select"] > div {{
        background: #FAFBFD; border-radius: 8px; border-color: {BORDER};
    }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv('cleaned_student_survey.csv')
    return df


df = load_data()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def style_fig(fig, height=380):
    """Apply a consistent, clean light style to every Plotly figure."""
    fig.update_layout(
        height=height,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, sans-serif', color=TEXT, size=12),
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation='h', yanchor='bottom', y=-0.3, xanchor='center', x=0.5,
                    title=None, font=dict(size=11, color=MUTED)),
        hoverlabel=dict(bgcolor='white', font_size=12, bordercolor=BORDER),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    fig.update_yaxes(gridcolor='#EEF1F6', zeroline=False, tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    return fig


def kpi_card(icon, label, value, unit=''):
    unit_html = f'<span class="kpi-unit">{unit}</span>' if unit else ''
    return f"""
    <div class="kpi">
        <div class="kpi-top">
            <span class="kpi-label">{label}</span>
            <span class="kpi-icon">{icon}</span>
        </div>
        <div class="kpi-value">{value}{unit_html}</div>
    </div>
    """


def chart_header(title, subtitle):
    st.markdown(f'<p class="card-title">{title}</p><p class="card-sub">{subtitle}</p>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown('<div class="dash-title">📊 Bangladesh University Student Spending Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="dash-subtitle">This interactive dashboard analyzes the spending behavior, monthly income, '
    'and living arrangements of university students in Bangladesh. Use the filters below to dynamically '
    'explore the metrics and visualizations.</div>',
    unsafe_allow_html=True
)

# ---------------------------------------------------------------------------
# Top horizontal filters
# ---------------------------------------------------------------------------
all_univ_types = ['All'] + list(df['university_type'].dropna().unique())
all_years = ['All'] + list(df['year_of_study'].dropna().unique())
all_genders = ['All'] + list(df['gender'].dropna().unique())

with st.container(border=True):
    f1, f2, f3 = st.columns(3)
    with f1:
        selected_univ_type = st.selectbox('University Type', all_univ_types)
    with f2:
        selected_year = st.selectbox('Year of Study', all_years)
    with f3:
        selected_gender = st.selectbox('Gender', all_genders)

filtered_df = df.copy()
if selected_univ_type != 'All':
    filtered_df = filtered_df[filtered_df['university_type'] == selected_univ_type]
if selected_year != 'All':
    filtered_df = filtered_df[filtered_df['year_of_study'] == selected_year]
if selected_gender != 'All':
    filtered_df = filtered_df[filtered_df['gender'] == selected_gender]

st.write('')

# ---------------------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------------------
avg_income = filtered_df['monthly_income'].mean()
avg_spending = filtered_df['monthly_spending'].mean()
has_both = not pd.isna(avg_income) and not pd.isna(avg_spending)
ratio = (avg_spending / avg_income * 100) if (has_both and avg_income and avg_spending) else 0

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(kpi_card('👥', 'Sample Size (Filtered)', f'{len(filtered_df):,}', 'respondents'),
                unsafe_allow_html=True)
with k2:
    st.markdown(kpi_card('💰', 'Avg Monthly Income',
                         f'{avg_income:,.2f}' if not pd.isna(avg_income) else 'N/A',
                         'BDT' if not pd.isna(avg_income) else ''),
                unsafe_allow_html=True)
with k3:
    st.markdown(kpi_card('🛒', 'Avg Monthly Spending',
                         f'{avg_spending:,.2f}' if not pd.isna(avg_spending) else 'N/A',
                         'BDT' if not pd.isna(avg_spending) else ''),
                unsafe_allow_html=True)
with k4:
    st.markdown(kpi_card('📉', 'Spending/Income Ratio',
                         f'{ratio:.1f}%' if ratio else 'N/A'),
                unsafe_allow_html=True)

st.write('')

# ---------------------------------------------------------------------------
# Row 1: Donut + Grouped bar
# ---------------------------------------------------------------------------
c1, c2 = st.columns(2)

with c1:
    with st.container(border=True):
        chart_header('Living Arrangement Breakdown', 'Where do students live?')
        if not filtered_df.empty and filtered_df['living_arrangement'].dropna().nunique() > 0:
            fig_donut = px.pie(
                filtered_df,
                names='living_arrangement',
                hole=0.58,
                color_discrete_sequence=PALETTE
            )
            fig_donut.update_traces(
                textposition='outside',
                textinfo='percent',
                marker=dict(line=dict(color='white', width=2)),
                hovertemplate='%{label}<br>%{value} students (%{percent})<extra></extra>'
            )
            fig_donut.add_annotation(
                text=f'<b>{len(filtered_df):,}</b><br><span style="font-size:11px;color:{MUTED}">students</span>',
                x=0.5, y=0.5, showarrow=False, font=dict(size=20, color=TEXT)
            )
            st.plotly_chart(style_fig(fig_donut), use_container_width=True)
        else:
            st.info('No data available for the selected filters.')

with c2:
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
                color_discrete_map={'Monthly Income': PRIMARY, 'Monthly Spending': '#F9CF48'},
                labels={'year_of_study': 'Year of Study'}
            )
            fig_group.update_traces(marker_line_width=0, textfont_size=10, textposition='outside', cliponaxis=False)
            fig_group.update_layout(bargap=0.3, bargroupgap=0.08)
            st.plotly_chart(style_fig(fig_group), use_container_width=True)
        else:
            st.info('No data available for the selected filters.')

st.write('')

# ---------------------------------------------------------------------------
# Row 2: Stacked bar (category-wise expense analysis)
# ---------------------------------------------------------------------------
spend_cols = ['spend_housing', 'spend_meals_groceries', 'spend_eating_out', 'spend_transportation',
              'spend_data_subscriptions', 'spend_academic', 'spend_personal_care', 'spend_entertainment']
spend_labels = ['Housing/Rent', 'Meals & Groceries', 'Eating Out/Cafes', 'Transportation',
                'Data/Wi-Fi Subscriptions', 'Academic Expenses', 'Personal Care', 'Entertainment/Gaming']
label_map = dict(zip(spend_cols, spend_labels))

with st.container(border=True):
    chart_header('Category-Wise Expense Analysis',
                 'Average spending across key categories (BDT), stacked by university type')
    if not filtered_df.empty:
        stacked = (
            filtered_df.groupby('university_type')[spend_cols]
            .mean()
            .reset_index()
            .melt(id_vars='university_type', var_name='Expense Category', value_name='Average Spend (BDT)')
        )
        stacked['Expense Category'] = stacked['Expense Category'].map(label_map)

        # Order categories from highest to lowest overall average spend
        order = (
            filtered_df[spend_cols].mean().sort_values(ascending=False).index.map(label_map).tolist()
        )
        stacked['Expense Category'] = pd.Categorical(stacked['Expense Category'], categories=order, ordered=True)
        stacked = stacked.sort_values('Expense Category')

        fig_stacked = px.bar(
            stacked,
            x='Expense Category',
            y='Average Spend (BDT)',
            color='university_type',
            barmode='stack',
            color_discrete_sequence=PALETTE,
            labels={'university_type': 'University Type'}
        )
        fig_stacked.update_traces(marker_line_width=0)
        fig_stacked.update_layout(bargap=0.35, legend_title_text='University Type')
        st.plotly_chart(style_fig(fig_stacked, height=420), use_container_width=True)
    else:
        st.info('No data available to compute category-wise metrics.')
