import streamlit as st
import pandas as pd

# Page config MUST be the first Streamlit command
st.set_page_config(page_title="Customer Loyalty Evaluator", layout="wide")

# Test page (optional - can be removed later)
st.title("TEST PAGE – Streamlit is working")
st.write("If you see this message → great! The basic setup is correct.")
st.balloons()  # just for fun, shows balloons when it loads

# Main app
st.title("🛍️ Customer Loyalty Evaluator Agent")
st.markdown("Upload customer data or use example → get ranked loyalty scores & recommendations")

# ── Sidebar ────────────────────────────────────────────────
st.sidebar.header("Settings")

threshold = st.sidebar.slider(
    "Prioritize customers with loyalty score ≥",
    min_value=0, max_value=100, value=65, step=5
)

use_example = st.sidebar.checkbox("Use built-in example data", value=True)

# ── Example data ───────────────────────────────────────────
example_data = {
    'customer_id': ['C001', 'C002', 'C003', 'C004', 'C005', 'C006', 'C007'],
    'purchase_count': [5, 1, 12, 3, 8, 15, 2],
    'avg_order_value': [50.0, 100.0, 30.0, 80.0, 45.0, 120.0, 65.0],
    'motivation_text': [
        "I love the quality and buy regularly for my family",
        "Bought once on a big sale, probably one-time",
        "Repeat customer due to excellent service and strong brand loyalty",
        "One-time purchase for a gift, no plans to return",
        "I come back often because the products are reliable and I feel valued",
        "VIP-level loyalty – best brand ever, tell all my friends",
        "Impulse buy, nice product but not sure I'll return"
    ]
}

# ── Load data ──────────────────────────────────────────────
if use_example:
    df_raw = pd.DataFrame(example_data)
    st.info(f"Using example dataset ({len(df_raw)} customers)")
else:
    uploaded_file = st.file_uploader("Upload your customer CSV", type=["csv"])
    if uploaded_file is not None:
        try:
            df_raw = pd.read_csv(uploaded_file)
            st.success(f"Loaded {len(df_raw)} customers from your CSV")
        except Exception as e:
            st.error(f"Could not read the file: {e}")
            st.stop()
    else:
        st.warning("Please upload a CSV file or enable the example data checkbox.")
        st.stop()

# ── Column validation ──────────────────────────────────────
required = ['customer_id', 'purchase_count', 'avg_order_value', 'motivation_text']
missing = [col for col in required if col not in df_raw.columns]

if missing:
    st.error(f"Missing required columns: {', '.join(missing)}\nPlease include them in your file.")
    st.stop()

# ── Processing ─────────────────────────────────────────────
with st.spinner("Scoring loyalty potential..."):

    df = df_raw.copy()

    # 1. Preprocess
    df['purchase_count'] = pd.to_numeric(df['purchase_count'], errors='coerce').fillna(0).astype(int)
    df['avg_order_value'] = pd.to_numeric(df['avg_order_value'], errors='coerce').fillna(0.0)

    # 2. Frequency score
    max_count = df['purchase_count'].max() or 1
    df['frequency_score'] = (df['purchase_count'] / max_count) * 100

    # 3. Motivation score (keyword-based – can be replaced with real ML later)
    positive_keywords = [
        'love', 'regularly', 'repeat', 'loyalty', 'quality', 'service',
        'reliable', 'valued', 'come back', 'excellent', 'best', 'vip', 'friends'
    ]

    def motivation_score(text):
        if not isinstance(text, str):
            return 0
        score = sum(25 for word in positive_keywords if word in text.lower())
        return min(100, score)

    df['motivation_score'] = df['motivation_text'].apply(motivation_score)

    # 4. Value score
    max_value = df['avg_order_value'].max() or 1
    df['value_score'] = (df['avg_order_value'] / max_value) * 100

    # 5. Total score & ranking
    df['total_loyalty_score'] = (
        df['frequency_score'] + df['motivation_score'] + df['value_score']
    ) / 3

    df = df.sort_values('total_loyalty_score', ascending=False).reset_index(drop=True)

    # Recommendation
    df['recommendation'] = df['total_loyalty_score'].apply(
        lambda x: "**Prioritize** – VIP rewards & loyalty initiatives"
        if x >= threshold else "Deprioritize or basic nurture campaign"
    )

# ── Display results ────────────────────────────────────────
st.subheader("Ranked Customers – Loyalty Potential")

# Highlight high-potential rows
def highlight_high(row):
    color = '#e6ffe6' if row['total_loyalty_score'] >= threshold else '#fff5f5'
    return [f'background-color: {color}'] * len(row)

styled = df.style.apply(highlight_high, axis=1).format(precision=1)

st.dataframe(
    styled,
    column_config={
        "customer_id": "ID",
        "purchase_count": "# Purchases",
        "avg_order_value": st.column_config.NumberColumn("Avg Order $", format="%.2f"),
        "motivation_text": st.column_config.TextColumn("Motivation", width="medium"),
        "total_loyalty_score": st.column_config.ProgressColumn(
            "Loyalty Score", format="%.1f", min_value=0, max_value=100
        ),
        "recommendation": "Recommendation"
    },
    use_container_width=True,
    hide_index=False,
)

# Summary metrics
col1, col2, col3 = st.columns(3)
col1.metric("High-Priority Customers", len(df[df['total_loyalty_score'] >= threshold]))
col2.metric("Average Loyalty Score", f"{df['total_loyalty_score'].mean():.1f}")
col3.metric("Top Score", f"{df['total_loyalty_score'].max():.1f}")

st.caption("Green rows = customers worth prioritizing right now")

# Download
csv_data = df.to_csv(index=False).encode('utf-8')
st.download_button(
    "↓ Download ranked list (CSV)",
    csv_data,
    file_name="loyalty_ranked_customers.csv",
    mime="text/csv"
)

st.markdown("---")
st.caption("Prototype matching your in-class worksheet logic • Keyword-based motivation scoring • Easy to upgrade to real ML classification")