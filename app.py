import streamlit as st
import pandas as pd
import plotly.express as px
st.set_page_config(page_title="Nassau Candy Analytics", layout="wide")

st.title("🍬 Nassau Candy Distributor - Profitability & Margin Performance")
st.markdown("---")
st.sidebar.header("📂 Upload Data")
uploaded_file = st.sidebar.file_uploader("Upload your Nassau Candy file", type=["csv", "xlsx", "xlse"])

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith('.csv') or uploaded_file.name.endswith('.xlse'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
            
        df['Margin_Pct'] = (df['Gross Profit'] / df['Sales']) * 100
        st.sidebar.header("🎯 Filters")
        
        all_divisions = df['Division'].unique()
        selected_division = st.sidebar.multiselect("Select Division", all_divisions, default=all_divisions)
        df_filtered = df[df['Division'].isin(selected_division)]
        
        all_states = df_filtered['State/Province'].unique()
        selected_states = st.sidebar.multiselect("Select State", all_states, default=all_states[:5])
        filtered_df = df_filtered[df_filtered['State/Province'].isin(selected_states)]
        st.subheader("📊 Key Performance Indicators")
        col1, col2, col3, col4 = st.columns(4)

        total_sales = filtered_df['Sales'].sum()
        total_profit = filtered_df['Gross Profit'].sum()
        total_units = filtered_df['Units'].sum()
        avg_margin = (total_profit / total_sales) * 100 if total_sales > 0 else 0

        col1.metric("Total Sales", f"${total_sales:,.2f}")
        col2.metric("Gross Profit", f"${total_profit:,.2f}")
        col3.metric("Total Units Sold", f"{total_units:,}")
        col4.metric("Avg Margin %", f"{avg_margin:.2f}%")
        st.markdown("---")
        col5, col6 = st.columns(2)

        with col5:
            st.subheader("🍬 Division Wise Performance")
            fig_div = px.bar(filtered_df, x='Division', y='Sales', color='Division',
                             title="Sales by Division", text_auto='.2s')
            st.plotly_chart(fig_div, use_container_width=True)

        with col6:
            st.subheader("📈 Top 10 Profitable Products")
            top_products = filtered_df.groupby('Product Name')['Gross Profit'].sum().reset_index().sort_values(by='Gross Profit', ascending=False).head(10)
            fig_prod = px.bar(top_products, x='Gross Profit', y='Product Name', orientation='h',
                              title="Top 10 Products by Gross Profit", color='Gross Profit',
                              color_continuous_scale='Viridis')
            fig_prod.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_prod, use_container_width=True)

        st.markdown("---")
        st.subheader("🎯 Product Positioning (Margin % vs Sales)")
        prod_matrix = filtered_df.groupby(['Product Name', 'Division']).agg({'Sales':'sum', 'Gross Profit':'sum'}).reset_index()
        prod_matrix['Margin_Pct'] = (prod_matrix['Gross Profit'] / prod_matrix['Sales']) * 100

        fig_scatter = px.scatter(prod_matrix, x='Sales', y='Margin_Pct', text='Product Name', size='Gross Profit',
                                 color='Division', title="Stars vs Laggards Matrix",
                                 labels={'Margin_Pct': 'Margin (%)', 'Sales': 'Total Sales ($)'})
        fig_scatter.update_traces(textposition='top center')
        st.plotly_chart(fig_scatter, use_container_width=True)

    except Exception as e:
        st.error(f"Error processing file: {e}")
else:
    st.info("👋 Upload file from the sidebar to view the dashboard.")