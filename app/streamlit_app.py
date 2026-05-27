"""
Merchant Copilot — Inventory & Margin Optimization Agent
Interactive Streamlit Dashboard
Stephen Muema | 2026
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import date
import os

# ─── Page config ───────────────────────────────────────────
st.set_page_config(
    page_title="Merchant Copilot",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Paths ──────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED  = os.path.join(BASE_DIR, 'data', 'processed')
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')


# ─── Custom CSS ─────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #2C3E50, #3498DB);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #f8f9fa;
        border-left: 4px solid #3498DB;
        padding: 1rem;
        border-radius: 6px;
        margin: 0.3rem 0;
    }
    .reorder-card {
        background: #fff5f5;
        border-left: 4px solid #E74C3C;
        padding: 0.8rem 1rem;
        border-radius: 6px;
        margin: 0.4rem 0;
    }
    .markdown-card {
        background: #fffbf0;
        border-left: 4px solid #F39C12;
        padding: 0.8rem 1rem;
        border-radius: 6px;
        margin: 0.4rem 0;
    }
    .watch-card {
        background: #f0fff4;
        border-left: 4px solid #27AE60;
        padding: 0.8rem 1rem;
        border-radius: 6px;
        margin: 0.4rem 0;
    }
    .brief-box {
        background: #1a1a2e;
        color: #e0e0e0;
        font-family: 'Courier New', monospace;
        font-size: 0.82rem;
        padding: 1.5rem;
        border-radius: 8px;
        line-height: 1.6;
    }
    div[data-testid="metric-container"] {
        background: #f8f9fa;
        border: 1px solid #e9ecef;
        padding: 0.8rem;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


# ─── Data loading ────────────────────────────────────────────
@st.cache_data(ttl=3600)
def load_data():
    decisions   = pd.read_csv(f'{PROCESSED}/reorder_decisions.csv')
    sku_abc     = pd.read_csv(f'{PROCESSED}/sku_abc.csv')
    rfm         = pd.read_csv(f'{PROCESSED}/rfm_customers.csv')
    trans       = pd.read_csv(f'{PROCESSED}/cleaned_transactions.csv', parse_dates=['InvoiceDate'])
    forecasts   = pd.read_csv(f'{PROCESSED}/sku_forecasts.csv')

    # Load action brief
    brief_path = f'{PROCESSED}/weekly_action_brief.txt'
    brief_text = open(brief_path).read() if os.path.exists(brief_path) else "Brief not available."

    return decisions, sku_abc, rfm, trans, forecasts, brief_text


try:
    decisions, sku_abc, rfm, trans, forecasts, brief_text = load_data()
    DATA_LOADED = True
except Exception as e:
    DATA_LOADED = False
    st.error(f"Could not load data: {e}")
    st.stop()


# ─── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏪 Merchant Copilot")
    st.markdown("*Inventory & Margin Intelligence*")
    st.markdown("---")

    page = st.radio("Navigate", [
        "📊 Overview",
        "🔴 Reorder Alerts",
        "📦 Inventory Risk",
        "💰 Margin & Returns",
        "🔮 SKU Forecasts",
        "👥 Customer Intelligence",
        "📋 Weekly Brief",
    ])

    st.markdown("---")
    st.markdown("**Dataset:**")
    st.markdown("UCI Online Retail (CC BY 4.0)")
    st.markdown("541,909 transactions")
    st.markdown("Dec 2010 – Dec 2011")
    st.markdown("---")
    st.caption("Stephen Muema | 2026")


# ─── Header ──────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1 style="margin:0; font-size:1.8rem;">🏪 Merchant Copilot</h1>
    <p style="margin:0.3rem 0 0; opacity:0.85; font-size:0.95rem;">
        Autonomous Inventory & Margin Optimization Agent — UK Online Retailer Dataset
    </p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
# PAGE: OVERVIEW
# ═══════════════════════════════════════════════════════════
if page == "📊 Overview":
    action_counts = decisions['Action'].value_counts().to_dict()
    total_rev = decisions['GrossRevenue'].sum()
    total_margin = decisions['GrossMargin'].sum()
    return_leakage = decisions['ReturnLeakage'].sum()

    # KPI metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total SKUs", f"{len(decisions):,}", help="A+B class SKUs monitored")
    with col2:
        st.metric("🔴 REORDER", f"{action_counts.get('REORDER', 0):,}", delta="Urgent")
    with col3:
        st.metric("🟡 MARK DOWN", f"{action_counts.get('MARK DOWN', 0):,}")
    with col4:
        st.metric("Gross Revenue", f"£{total_rev:,.0f}")
    with col5:
        st.metric("Return Leakage", f"£{return_leakage:,.0f}",
                  delta=f"-{return_leakage/total_rev*100:.1f}% of rev", delta_color="inverse")

    st.markdown("---")

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("Action Recommendations")
        action_df = decisions['Action'].value_counts().reset_index()
        action_df.columns = ['Action', 'Count']
        color_map = {'REORDER': '#E74C3C', 'MARK DOWN': '#F39C12', 'WATCH': '#3498DB', 'HOLD': '#27AE60'}
        fig = px.bar(action_df, x='Action', y='Count',
                     color='Action', color_discrete_map=color_map,
                     text='Count')
        fig.update_traces(textposition='outside')
        fig.update_layout(showlegend=False, height=350,
                          xaxis_title='', yaxis_title='SKU Count',
                          plot_bgcolor='white', paper_bgcolor='white',
                          margin=dict(t=20, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.subheader("ABC Revenue Split")
        abc_rev = sku_abc.groupby('ABC')['TotalRevenue'].sum().reset_index()
        abc_colors = {'A': '#E74C3C', 'B': '#3498DB', 'C': '#27AE60'}
        fig2 = px.pie(abc_rev, values='TotalRevenue', names='ABC',
                      color='ABC', color_discrete_map=abc_colors,
                      hole=0.55)
        fig2.update_traces(textposition='outside', textinfo='percent+label')
        fig2.update_layout(height=350, margin=dict(t=20, b=20),
                           showlegend=True,
                           annotations=[dict(text='ABC', x=0.5, y=0.5, font_size=18, showarrow=False)])
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # Monthly revenue trend
    st.subheader("Revenue Trend — Dec 2010 to Dec 2011")
    trans['Month'] = trans['InvoiceDate'].dt.to_period('M').astype(str)
    monthly = trans.groupby('Month').agg(Revenue=('Revenue','sum'), Orders=('InvoiceNo','nunique')).reset_index()

    fig3 = make_subplots(specs=[[{'secondary_y': True}]])
    fig3.add_trace(go.Bar(x=monthly['Month'], y=monthly['Revenue'],
                          name='Revenue', marker_color='#3498DB', opacity=0.8), secondary_y=False)
    fig3.add_trace(go.Scatter(x=monthly['Month'], y=monthly['Orders'],
                              name='Orders', mode='lines+markers',
                              line=dict(color='#E74C3C', width=2), marker=dict(size=6)), secondary_y=True)
    fig3.update_layout(height=350, plot_bgcolor='white', paper_bgcolor='white',
                       legend=dict(orientation='h', yanchor='bottom', y=1.02),
                       margin=dict(t=20, b=60))
    fig3.update_yaxes(title_text='Revenue (£)', secondary_y=False)
    fig3.update_yaxes(title_text='Orders', secondary_y=True)
    fig3.update_xaxes(tickangle=45)
    st.plotly_chart(fig3, use_container_width=True)


# ═══════════════════════════════════════════════════════════
# PAGE: REORDER ALERTS
# ═══════════════════════════════════════════════════════════
elif page == "🔴 Reorder Alerts":
    st.subheader("🔴 Reorder Alerts — Priority Action Queue")

    reorder_df = decisions[decisions['Action'] == 'REORDER'].copy()
    reorder_df = reorder_df.sort_values('PriorityScore', ascending=False)

    # Budget simulation
    st.markdown("#### 💰 Procurement Budget Simulator")
    col1, col2 = st.columns([2, 3])
    with col1:
        budget = st.number_input("Available Budget (£)", min_value=100, max_value=500000,
                                  value=5000, step=500)
    with col2:
        abc_filter = st.multiselect("Filter by ABC Class", options=['A', 'B', 'C'],
                                     default=['A', 'B'])

    filtered = reorder_df[reorder_df['ABC'].isin(abc_filter)].copy()
    selected = []
    remaining = budget
    for _, row in filtered.iterrows():
        if row['ReorderValue'] <= remaining:
            selected.append(row)
            remaining -= row['ReorderValue']
    selected_df = pd.DataFrame(selected)

    if len(selected_df) > 0:
        col1, col2, col3 = st.columns(3)
        col1.metric("SKUs within budget", f"{len(selected_df)}")
        col2.metric("Budget used", f"£{selected_df['ReorderValue'].sum():,.0f}")
        col3.metric("Budget remaining", f"£{remaining:,.0f}")

        # Priority table
        st.markdown("#### Priority Reorder Queue")
        display_cols = ['StockCode', 'Description', 'ABC', 'DaysOfStock',
                         'Forecast4W', 'RecommendedOrderQty', 'ReorderValue', 'WeightedRiskScore']
        display_df = selected_df[display_cols].copy()
        display_df.columns = ['SKU', 'Product', 'Class', 'Days Left',
                               'Forecast 4W', 'Order Qty', 'Order Value (£)', 'Risk Score']
        display_df = display_df.round(1)

        def color_risk(val):
            if val >= 80: return 'background-color: #ffe0e0'
            elif val >= 50: return 'background-color: #fff3cd'
            return ''

        styled = display_df.style.applymap(color_risk, subset=['Risk Score'])
        st.dataframe(styled, height=400, use_container_width=True)

        # Risk scatter
        st.markdown("#### Stockout Risk vs Days of Stock")
        fig = px.scatter(reorder_df.head(200), x='DaysOfStock', y='WeightedRiskScore',
                         color='ABC', size='Forecast4W',
                         hover_data=['Description', 'StockCode'],
                         color_discrete_map={'A': '#E74C3C', 'B': '#3498DB', 'C': '#27AE60'},
                         labels={'DaysOfStock': 'Days of Stock',
                                  'WeightedRiskScore': 'Stockout Risk Score',
                                  'Forecast4W': '4W Forecast (bubble size)'})
        fig.add_hline(y=70, line_dash='dash', line_color='red', opacity=0.5,
                       annotation_text='High Risk Threshold')
        fig.update_layout(height=420, plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No reorder SKUs match the current filter and budget. Try increasing budget or adjusting class filter.")


# ═══════════════════════════════════════════════════════════
# PAGE: INVENTORY RISK
# ═══════════════════════════════════════════════════════════
elif page == "📦 Inventory Risk":
    st.subheader("📦 Inventory Position & Risk Overview")

    # Heatmap-style risk by ABC + action
    pivot = decisions.groupby(['ABC', 'Action']).size().unstack(fill_value=0)
    fig = px.imshow(pivot, text_auto=True,
                    color_continuous_scale='RdYlGn_r',
                    labels=dict(x='Action', y='ABC Class', color='SKU Count'))
    fig.update_layout(height=280, title='SKU Count by ABC Class × Decision Action')
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        # Days of stock distribution
        st.markdown("#### Days of Stock Distribution")
        dos_clip = decisions[decisions['DaysOfStock'] < 200].copy()
        fig2 = px.histogram(dos_clip, x='DaysOfStock', color='ABC',
                             nbins=60,
                             color_discrete_map={'A':'#E74C3C','B':'#3498DB','C':'#27AE60'},
                             labels={'DaysOfStock': 'Estimated Days of Stock'})
        fig2.add_vline(x=14, line_dash='dash', line_color='red',
                        annotation_text='14-day threshold', annotation_position='top right')
        fig2.update_layout(height=360, plot_bgcolor='white', paper_bgcolor='white',
                            bargap=0.05)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        # Coverage ratio heatmap
        st.markdown("#### Stock Coverage Ratio")
        coverage = decisions.copy()
        coverage['CoverageCategory'] = pd.cut(
            coverage['WeightedRiskScore'],
            bins=[0, 25, 50, 75, 100],
            labels=['Low (0-25)', 'Medium (25-50)', 'High (50-75)', 'Critical (75-100)']
        )
        cov_counts = coverage.groupby(['ABC', 'CoverageCategory']).size().reset_index(name='Count')
        fig3 = px.bar(cov_counts, x='ABC', y='Count', color='CoverageCategory',
                       color_discrete_sequence=['#27AE60', '#F39C12', '#E67E22', '#E74C3C'],
                       labels={'Count': 'SKU Count', 'ABC': 'ABC Class'},
                       barmode='stack')
        fig3.update_layout(height=360, plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig3, use_container_width=True)

    # Overstocked SKUs table
    st.markdown("#### 🟡 Markdown Candidates — Overstocked A/B SKUs")
    markdown_df = decisions[decisions['Action'] == 'MARK DOWN'].copy()
    if len(markdown_df) > 0:
        show_cols = ['StockCode', 'Description', 'ABC', 'DaysOfStock', 'EstimatedStock',
                     'InventoryTurnover' if 'InventoryTurnover' in markdown_df.columns else 'AvgUnitPrice',
                     'SuggestedMarkdownPct', 'ReorderValue']
        show_cols = [c for c in show_cols if c in markdown_df.columns]
        st.dataframe(markdown_df[show_cols].round(1), use_container_width=True, height=250)
    else:
        st.success("No markdown candidates detected in this dataset run.")


# ═══════════════════════════════════════════════════════════
# PAGE: MARGIN & RETURNS
# ═══════════════════════════════════════════════════════════
elif page == "💰 Margin & Returns":
    st.subheader("💰 Margin Decomposition & Return Leakage")

    total_gross = decisions['GrossRevenue'].sum()
    total_margin = decisions['GrossMargin'].sum()
    total_returns = decisions['ReturnLeakage'].sum()
    net_margin = decisions['MarginAfterReturns'].sum()
    high_return_count = decisions['HighReturnFlag'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Gross Revenue", f"£{total_gross:,.0f}")
    col2.metric("Gross Margin (est.)", f"£{total_margin:,.0f}", delta=f"{total_margin/total_gross*100:.0f}% margin")
    col3.metric("Return Leakage", f"£{total_returns:,.0f}",
                delta=f"-{total_returns/total_gross*100:.1f}%", delta_color="inverse")
    col4.metric("Net Margin (post-returns)", f"£{net_margin:,.0f}")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        # Waterfall chart
        st.markdown("#### Margin Waterfall")
        labels = ['Gross Revenue', 'COGS (est.)', 'Gross Margin', 'Return Leakage', 'Net Margin']
        values = [total_gross, -(total_gross - total_margin), total_margin, -total_returns, net_margin]
        colors = ['#3498DB', '#E74C3C', '#27AE60', '#E74C3C', '#2C3E50']
        fig = go.Figure(go.Bar(x=labels, y=[abs(v) for v in values],
                               marker_color=colors, text=[f'£{v:,.0f}' for v in values],
                               textposition='outside'))
        fig.update_layout(height=380, plot_bgcolor='white', paper_bgcolor='white',
                           yaxis_title='£')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Top 15 by gross margin
        st.markdown("#### Top 15 SKUs — Revenue vs Return Leakage")
        top15 = decisions.nlargest(15, 'GrossRevenue')[['Description', 'GrossRevenue', 'ReturnLeakage', 'ABC']].copy()
        top15['Description'] = top15['Description'].str[:28]
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=top15['Description'], y=top15['GrossRevenue'],
                              name='Gross Revenue', marker_color='#3498DB'))
        fig2.add_trace(go.Bar(x=top15['Description'], y=top15['ReturnLeakage'],
                              name='Return Leakage', marker_color='#E74C3C'))
        fig2.update_layout(barmode='overlay', height=380, plot_bgcolor='white',
                           paper_bgcolor='white', xaxis_tickangle=45,
                           legend=dict(orientation='h'))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.markdown(f"#### ⚠️ High-Return SKUs (return rate > 15%) — {high_return_count} flagged")
    high_return_df = decisions[decisions['HighReturnFlag'] == 1].sort_values('ReturnLeakage', ascending=False)
    if len(high_return_df) > 0:
        hr_cols = ['StockCode', 'Description', 'ABC', 'ReturnRatePct', 'ReturnLeakage', 'GrossRevenue']
        st.dataframe(high_return_df[hr_cols].round(1).head(25), use_container_width=True, height=300)
    else:
        st.success("No SKUs with >15% return rate detected.")


# ═══════════════════════════════════════════════════════════
# PAGE: SKU FORECASTS
# ═══════════════════════════════════════════════════════════
elif page == "🔮 SKU Forecasts":
    st.subheader("🔮 4-Week Demand Forecasts — SKU Level")
    st.caption("Forecasts generated by LightGBM trained on lag + rolling features across A+B class SKUs.")

    # SKU search
    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("Search by product name or SKU code", placeholder="e.g. REGENCY CAKESTAND or 22139")
    with col2:
        abc_sel = st.selectbox("ABC Class", ['All', 'A', 'B', 'C'])

    filt = forecasts.copy()
    if search:
        mask = (filt['StockCode'].astype(str).str.contains(search, case=False) |
                filt['Description'].astype(str).str.contains(search, case=False))
        filt = filt[mask]
    if abc_sel != 'All':
        filt = filt[filt['ABC'] == abc_sel]

    st.markdown(f"**{len(filt):,} SKUs matching filter**")

    # Forecast bar chart — top 30
    top30 = filt.nlargest(30, 'Forecast4W')
    if len(top30) > 0:
        top30['Label'] = top30['Description'].str[:30].fillna(top30['StockCode'])
        fig = px.bar(top30.sort_values('Forecast4W'),
                     x='Forecast4W', y='Label', orientation='h',
                     color='ABC',
                     color_discrete_map={'A':'#E74C3C','B':'#3498DB','C':'#27AE60'},
                     labels={'Forecast4W': '4-Week Forecast (units)', 'Label': ''},
                     title=f'Top {len(top30)} SKUs by 4-Week Forecast')
        fig.update_layout(height=600, plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

    # Weekly breakdown
    st.markdown("#### Week-by-Week Forecast Breakdown")
    wk_cols = ['StockCode', 'Description', 'ABC', 'ForecastWeek1', 'ForecastWeek2',
                'ForecastWeek3', 'ForecastWeek4', 'Forecast4W', 'AvgUnitPrice']
    wk_cols = [c for c in wk_cols if c in filt.columns]
    if len(filt) > 0:
        st.dataframe(filt[wk_cols].sort_values('Forecast4W', ascending=False).head(50).round(1),
                     use_container_width=True, height=350)


# ═══════════════════════════════════════════════════════════
# PAGE: CUSTOMER INTELLIGENCE
# ═══════════════════════════════════════════════════════════
elif page == "👥 Customer Intelligence":
    st.subheader("👥 Customer Intelligence — RFM Analysis")

    total_customers = len(rfm)
    repeat_rate = (rfm['Frequency'] > 1).mean() * 100
    median_clv  = rfm['Monetary'].median()
    high_value  = (rfm['Monetary'] > 1000).sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Identified Customers", f"{total_customers:,}")
    col2.metric("Repeat Rate", f"{repeat_rate:.1f}%")
    col3.metric("Median Spend per Customer", f"£{median_clv:,.0f}")
    col4.metric("High-Value (>£1K)", f"{high_value:,}")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Recency Distribution")
        fig = px.histogram(rfm, x='Recency', nbins=50, color_discrete_sequence=['#2C3E50'],
                           labels={'Recency': 'Days since last purchase'})
        fig.add_vline(x=rfm['Recency'].median(), line_dash='dash', line_color='red',
                       annotation_text=f'Median: {rfm["Recency"].median():.0f} days')
        fig.update_layout(height=320, plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Frequency vs Monetary (Bubble = Recency)")
        sample = rfm[rfm['Frequency'] <= 40].sample(min(500, len(rfm)), random_state=42)
        fig2 = px.scatter(sample, x='Frequency', y='Monetary',
                          size='Recency', color='Monetary',
                          color_continuous_scale='Viridis',
                          labels={'Frequency': 'Order Frequency', 'Monetary': 'Total Spend (£)',
                                   'Recency': 'Recency (days, bubble)'},
                          hover_data=['CustomerID'])
        fig2.update_layout(height=320, plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig2, use_container_width=True)

    # Segmentation
    st.markdown("#### Customer Segmentation")
    rfm_seg = rfm.copy()
    rfm_seg['R_score'] = pd.qcut(rfm_seg['Recency'], 5, labels=[5,4,3,2,1]).astype(int)
    rfm_seg['F_score'] = pd.qcut(rfm_seg['Frequency'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
    rfm_seg['M_score'] = pd.qcut(rfm_seg['Monetary'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
    rfm_seg['RFM_sum'] = rfm_seg['R_score'] + rfm_seg['F_score'] + rfm_seg['M_score']

    def segment(score):
        if score >= 13: return 'Champions'
        elif score >= 10: return 'Loyal'
        elif score >= 7: return 'Potential'
        elif score >= 5: return 'At Risk'
        else: return 'Lost'

    rfm_seg['Segment'] = rfm_seg['RFM_sum'].apply(segment)
    seg_counts = rfm_seg['Segment'].value_counts().reset_index()
    seg_counts.columns = ['Segment', 'Count']
    color_map = {'Champions':'#E74C3C','Loyal':'#F39C12','Potential':'#3498DB',
                  'At Risk':'#9B59B6','Lost':'#95A5A6'}
    fig3 = px.bar(seg_counts.sort_values('Count', ascending=True),
                   x='Count', y='Segment', orientation='h',
                   color='Segment', color_discrete_map=color_map)
    fig3.update_layout(height=300, showlegend=False, plot_bgcolor='white', paper_bgcolor='white')
    st.plotly_chart(fig3, use_container_width=True)


# ═══════════════════════════════════════════════════════════
# PAGE: WEEKLY BRIEF
# ═══════════════════════════════════════════════════════════
elif page == "📋 Weekly Brief":
    st.subheader("📋 Weekly Inventory & Margin Action Brief")
    st.markdown("This is the agent output — a plain-English summary a business owner can act on without opening a chart.")
    st.markdown("---")

    # Stats above brief
    action_counts = decisions['Action'].value_counts().to_dict()
    total_rev = decisions['GrossRevenue'].sum()
    return_leakage = decisions['ReturnLeakage'].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Generated", date.today().strftime('%d %B %Y'))
    col2.metric("SKUs Requiring Action", f"{action_counts.get('REORDER',0) + action_counts.get('MARK DOWN',0) + action_counts.get('WATCH',0):,}")
    col3.metric("Return Leakage Rate", f"{return_leakage/total_rev*100:.1f}%")

    st.markdown("---")

    # Render brief in styled box
    st.markdown(f'<div class="brief-box"><pre>{brief_text}</pre></div>', unsafe_allow_html=True)

    st.markdown("---")

    # Download button
    st.download_button(
        label="📥 Download Action Brief (TXT)",
        data=brief_text,
        file_name=f"merchant_copilot_brief_{date.today().strftime('%Y%m%d')}.txt",
        mime="text/plain"
    )

    # Download decisions table
    decisions_csv = decisions.to_csv(index=False)
    st.download_button(
        label="📥 Download Full Decision Table (CSV)",
        data=decisions_csv,
        file_name=f"reorder_decisions_{date.today().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
