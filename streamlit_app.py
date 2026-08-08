import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Stock Analyzer",
    page_icon="📈",
    layout="wide"
)

# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

    .main {
        background-color: #0e1117;
    }

    .app-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .app-subtitle {
        color: #9ca3af;
        font-size: 17px;
        margin-bottom: 25px;
    }

    .stock-card {
        background: #161b22;
        padding: 25px;
        border-radius: 15px;
        margin: 15px 0;
    }

    .price {
        font-size: 35px;
        font-weight: bold;
    }

</style>
""", unsafe_allow_html=True)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="app-title">📈 AI Stock Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="app-subtitle">'
    'AI-powered stock market analysis platform'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("⚙️ Settings")

    market = st.selectbox(
        "Select Market",
        [
            "India - NSE",
            "India - BSE",
            "USA"
        ]
    )

    st.divider()

    st.markdown("### Features")

    st.write("📊 Stock Analysis")
    st.write("📈 Interactive Charts")
    st.write("📘 Fundamentals")
    st.write("🤖 AI Analysis")
    st.write("💬 AI Chat")

    st.divider()

    st.caption(
        "For educational purposes only. "
        "This application is not financial advice."
    )


# ============================================================
# STOCK SEARCH
# ============================================================

st.subheader("🔎 Search Stock")

col1, col2 = st.columns([4, 1])

with col1:

    stock_input = st.text_input(
        "Enter stock symbol",
        placeholder="Example: RELIANCE, TCS, INFY",
        label_visibility="collapsed"
    )

with col2:

    analyze_button = st.button(
        "🚀 Analyze",
        use_container_width=True,
        type="primary"
    )


# ============================================================
# FUNCTION: GET SYMBOL
# ============================================================

def get_symbol(symbol, market):

    symbol = symbol.upper().strip()

    if market == "India - NSE":

        if not symbol.endswith(".NS"):
            symbol += ".NS"

    elif market == "India - BSE":

        if not symbol.endswith(".BO"):
            symbol += ".BO"

    return symbol


# ============================================================
# FUNCTION: GET STOCK DATA
# ============================================================

@st.cache_data(ttl=60)
def get_stock_data(symbol):

    ticker = yf.Ticker(symbol)

    info = ticker.info

    history = ticker.history(
        period="1y",
        interval="1d"
    )

    return info, history


# ============================================================
# FUNCTION: CREATE CHART
# ============================================================

def create_chart(history, symbol):

    fig = go.Figure()

    fig.add_trace(
        go.Candlestick(
            x=history.index,
            open=history["Open"],
            high=history["High"],
            low=history["Low"],
            close=history["Close"],
            name=symbol
        )
    )

    fig.update_layout(
        title=f"{symbol} - 1 Year Price Chart",
        template="plotly_dark",
        height=550,
        xaxis_rangeslider_visible=False,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    return fig


# ============================================================
# ANALYZE STOCK
# ============================================================

if analyze_button:

    if not stock_input:

        st.warning(
            "Please enter a stock symbol first."
        )

        st.stop()

    symbol = get_symbol(
        stock_input,
        market
    )

    # --------------------------------------------------------
    # GET DATA
    # --------------------------------------------------------

    with st.spinner(
        f"Loading {symbol} data..."
    ):

        try:

            info, history = get_stock_data(
                symbol
            )

        except Exception as e:

            st.error(
                f"Error loading stock data: {e}"
            )

            st.stop()


    # --------------------------------------------------------
    # CHECK DATA
    # --------------------------------------------------------

    if history.empty:

        st.error(
            f"No data found for {symbol}. "
            "Please check the stock symbol."
        )

        st.stop()


    # --------------------------------------------------------
    # PRICE
    # --------------------------------------------------------

    latest_price = history["Close"].iloc[-1]

    previous_price = history["Close"].iloc[-2]

    price_change = (
        latest_price - previous_price
    )

    percentage_change = (
        price_change / previous_price
    ) * 100


    # --------------------------------------------------------
    # STOCK HEADER
    # --------------------------------------------------------

    st.markdown(
        f"""
        <div class="stock-card">

        <h1>{symbol}</h1>

        <div class="price">
        ₹{latest_price:,.2f}
        </div>

        <p>
        Daily Change:
        <b>
        {price_change:+.2f}
        ({percentage_change:+.2f}%)
        </b>
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # METRICS
    # --------------------------------------------------------

    st.subheader("📊 Key Metrics")

    c1, c2, c3, c4 = st.columns(4)


    with c1:

        market_cap = info.get(
            "marketCap",
            "N/A"
        )

        if isinstance(market_cap, (int, float)):

            market_cap = (
                f"₹{market_cap / 1e7:,.0f} Cr"
            )

        st.metric(
            "Market Cap",
            market_cap
        )


    with c2:

        st.metric(
            "P/E Ratio",
            info.get(
                "trailingPE",
                "N/A"
            )
        )


    with c3:

        st.metric(
            "EPS",
            info.get(
                "trailingEps",
                "N/A"
            )
        )


    with c4:

        st.metric(
            "52W High",
            info.get(
                "fiftyTwoWeekHigh",
                "N/A"
            )
        )


    # --------------------------------------------------------
    # CHART
    # --------------------------------------------------------

    st.subheader("📈 Price Chart")

    chart = create_chart(
        history,
        symbol
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )


    # --------------------------------------------------------
    # FUNDAMENTALS
    # --------------------------------------------------------

    st.subheader("📘 Fundamentals")

    f1, f2, f3, f4 = st.columns(4)


    with f1:

        st.write("**52 Week Low**")

        st.write(
            info.get(
                "fiftyTwoWeekLow",
                "N/A"
            )
        )


    with f2:

        st.write("**Dividend Yield**")

        dividend = info.get(
            "dividendYield",
            "N/A"
        )

        st.write(dividend)


    with f3:

        st.write("**Volume**")

        st.write(
            info.get(
                "volume",
                "N/A"
            )
        )


    with f4:

        st.write("**Sector**")

        st.write(
            info.get(
                "sector",
                "N/A"
            )
        )


    # --------------------------------------------------------
    # BASIC AI PLACEHOLDER
    # --------------------------------------------------------

    st.subheader("🤖 AI Stock Analysis")

    st.info(
        """
        AI analysis will be connected in the next step.

        We will use your Gemini/OpenAI integration to analyze:

        • Market trend
        • Fundamentals
        • Technical indicators
        • Support and resistance
        • Bullish factors
        • Bearish factors
        • Risk
        • Educational conclusion
        """
    )


    # --------------------------------------------------------
    # AI CHAT PLACEHOLDER
    # --------------------------------------------------------

    st.subheader("💬 Ask AI")

    question = st.text_input(
        "Ask something about this stock",
        placeholder="Example: What are the risks of this stock?"
    )

    if question:

        st.info(
            "AI Chat will be connected in the next step."
        )


# ============================================================
# DEFAULT SCREEN
# ============================================================

else:

    st.markdown(
        """
        ## 👋 Welcome!

        Enter a stock symbol above to start.

        ### Try:

        `RELIANCE`

        `TCS`

        `INFY`

        `TATAMOTORS`

        `HDFCBANK`

        `SBIN`

        ---

        ### Coming Soon

        🤖 AI Analysis  
        💬 AI Chat  
        📰 News + AI Summary  
        ⭐ Watchlist  
        💼 Portfolio  
        🔔 Price Alerts  
        📊 Technical Indicators  
        """
    )