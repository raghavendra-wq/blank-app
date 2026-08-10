import streamlit as st
import yfinance as yf
import pandas as pd
import altair as alt


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Indian Stock Peer Analysis",
    page_icon="📈",
    layout="wide",
)


# ============================================================
# CSS
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #111c2e;
    }

    .block-container {
        max-width: 1450px;
        padding-top: 35px;
        padding-bottom: 50px;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    header {
        visibility: hidden;
    }

    .main-title {
        color: #f1f5f9;
        font-size: 42px;
        font-weight: 600;
    }

    .main-subtitle {
        color: #9eacbd;
        font-size: 17px;
        margin-bottom: 30px;
    }

    .section-title {
        color: #f1f5f9;
        font-size: 26px;
        font-weight: 500;
        margin-top: 25px;
        margin-bottom: 5px;
    }

    .section-subtitle {
        color: #9aa9bb;
        font-size: 15px;
        margin-bottom: 18px;
    }

    section[data-testid="stSidebar"] {
        background-color: #0c1626;
        border-right: 1px solid #263650;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# INDIAN NSE STOCK LIST
# ============================================================

INDIAN_STOCKS = [
    "RELIANCE",
    "TCS",
    "INFY",
    "HDFCBANK",
    "ICICIBANK",
    "SBIN",
    "BHARTIARTL",
    "ITC",
    "LT",
    "HINDUNILVR",
    "AXISBANK",
    "KOTAKBANK",
    "BAJFINANCE",
    "MARUTI",
    "M&M",
    "TATAMOTORS",
    "SUNPHARMA",
    "NTPC",
    "POWERGRID",
    "ADANIENT",
    "ADANIPORTS",
    "TITAN",
    "ASIANPAINT",
    "ULTRACEMCO",
    "WIPRO",
    "HCLTECH",
    "TECHM",
    "TATASTEEL",
    "JSWSTEEL",
    "COALINDIA",
    "ONGC",
    "IOC",
    "BPCL",
    "GRASIM",
    "NESTLEIND",
    "HINDALCO",
    "CIPLA",
    "DRREDDY",
    "DIVISLAB",
    "EICHERMOT",
    "HEROMOTOCO",
    "BAJAJ-AUTO",
    "APOLLOHOSP",
    "TRENT",
    "BEL",
    "HAL",
    "IRCTC",
    "ZOMATO",
    "DLF",
    "PIDILITIND",
]


DEFAULT_STOCKS = [
    "RELIANCE",
    "TCS",
    "INFY",
    "HDFCBANK",
    "ICICIBANK",
    "SBIN",
]


# ============================================================
# NSE SYMBOL
# ============================================================

def nse_symbol(symbol):

    symbol = symbol.upper().strip()

    if symbol.endswith(".NS"):
        return symbol

    return symbol + ".NS"


# ============================================================
# DOWNLOAD DATA
# ============================================================

@st.cache_data(
    show_spinner=False,
    ttl=300,
)
def load_data(tickers, period):

    yahoo_tickers = [
        nse_symbol(ticker)
        for ticker in tickers
    ]

    try:

        data = yf.download(
            yahoo_tickers,
            period=period,
            interval="1d",
            auto_adjust=True,
            progress=False,
        )

    except Exception as error:

        raise RuntimeError(
            f"Yahoo Finance error: {error}"
        )


    if data is None or data.empty:

        raise RuntimeError(
            "Yahoo Finance returned no data."
        )


    # Multiple stocks
    if isinstance(data.columns, pd.MultiIndex):

        if "Close" not in data.columns.levels[0]:

            raise RuntimeError(
                "Close price data unavailable."
            )

        close_data = data["Close"]

        # Convert .NS back to normal symbols
        rename_map = {}

        for column in close_data.columns:

            clean_name = column.replace(
                ".NS",
                "",
            )

            rename_map[column] = clean_name

        close_data = close_data.rename(
            columns=rename_map
        )

    else:

        if "Close" not in data.columns:

            raise RuntimeError(
                "Close price data unavailable."
            )

        close_data = data[["Close"]]

        close_data.columns = [
            tickers[0]
        ]


    return close_data


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "## 🇮🇳 AI Stock Analyzer"
    )

    st.caption(
        "Indian Market Intelligence"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "📊 Peer Analysis",
            "🔎 Stock Analysis",
            "🤖 AI Analyst",
            "⭐ Watchlist",
            "💼 Portfolio",
        ],
    )

    st.divider()

    st.markdown(
        "### Market"
    )

    st.info(
        "🇮🇳 NSE — National Stock Exchange"
    )

    st.divider()

    st.caption(
        "Data may be delayed. "
        "For educational purposes only."
    )


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">🇮🇳 AI Stock Analyzer</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="main-subtitle">
    Indian stock market peer analysis and AI-powered insights.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# PEER ANALYSIS
# ============================================================

if page == "📊 Peer Analysis":

    st.markdown(
        '<div class="section-title">Stock Peer Analysis</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-subtitle">
        Compare Indian stocks against their selected peer group.
        </div>
        """,
        unsafe_allow_html=True,
    )


    # --------------------------------------------------------
    # STOCK SELECTOR
    # --------------------------------------------------------

    selected_stocks = st.multiselect(
        "Stock tickers",
        options=INDIAN_STOCKS,
        default=DEFAULT_STOCKS,
        placeholder="Choose Indian stocks",
    )


    # --------------------------------------------------------
    # TIME HORIZON
    # --------------------------------------------------------

    horizon_map = {
        "1 Month": "1mo",
        "3 Months": "3mo",
        "6 Months": "6mo",
        "1 Year": "1y",
        "5 Years": "5y",
        "10 Years": "10y",
    }

    horizon = st.pills(
        "Time horizon",
        options=list(horizon_map.keys()),
        default="6 Months",
    )

    if horizon is None:

        horizon = "6 Months"

    period = horizon_map[horizon]


    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    if not selected_stocks:

        st.info(
            "Select at least one stock."
        )

        st.stop()


    # --------------------------------------------------------
    # LOAD
    # --------------------------------------------------------

    with st.spinner(
        "Loading Indian market data..."
    ):

        try:

            data = load_data(
                tuple(selected_stocks),
                period,
            )

        except Exception as error:

            st.error(
                str(error)
            )

            st.stop()


    # --------------------------------------------------------
    # CLEAN DATA
    # --------------------------------------------------------

    data = data.dropna(
        how="all"
    )

    data = data.ffill()

    data = data.dropna(
        how="all"
    )


    available = [
        stock
        for stock in selected_stocks
        if stock in data.columns
    ]


    if not available:

        st.error(
            "No selected stocks could be loaded."
        )

        st.stop()


    data = data[available]


    # --------------------------------------------------------
    # NORMALIZE
    # --------------------------------------------------------

    normalized = pd.DataFrame(
        index=data.index
    )


    for stock in data.columns:

        series = data[stock].dropna()

        if not series.empty:

            first_price = series.iloc[0]

            normalized[stock] = (
                data[stock] /
                first_price
            )


    # --------------------------------------------------------
    # RETURNS
    # --------------------------------------------------------

    returns = {}

    for stock in normalized.columns:

        series = normalized[stock].dropna()

        if not series.empty:

            returns[stock] = (
                series.iloc[-1] - 1
            ) * 100


    # --------------------------------------------------------
    # BEST / WORST
    # --------------------------------------------------------

    if returns:

        best_stock = max(
            returns,
            key=returns.get,
        )

        worst_stock = min(
            returns,
            key=returns.get,
        )

        best_return = returns[best_stock]

        worst_return = returns[worst_stock]

    else:

        best_stock = "N/A"
        worst_stock = "N/A"

        best_return = 0
        worst_return = 0


    # --------------------------------------------------------
    # BEST / WORST CARDS
    # --------------------------------------------------------

    best_col, worst_col = st.columns(2)


    with best_col:

        st.metric(
            "🏆 Best Stock",
            best_stock,
            delta=f"{best_return:+.2f}%",
        )


    with worst_col:

        st.metric(
            "📉 Worst Stock",
            worst_stock,
            delta=f"{worst_return:+.2f}%",
        )


    # --------------------------------------------------------
    # PERFORMANCE CHART
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">'
        'Performance Comparison'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-subtitle">
        Normalized performance starting from 100.
        </div>
        """,
        unsafe_allow_html=True,
    )


    chart_data = (
        normalized
        .reset_index()
        .melt(
            id_vars=["Date"],
            var_name="Stock",
            value_name="Normalized Price",
        )
    )


    chart = (
        alt.Chart(
            chart_data
        )
        .mark_line(
            strokeWidth=2,
        )
        .encode(
            x=alt.X(
                "Date:T",
                title="Date",
            ),
            y=alt.Y(
                "Normalized Price:Q",
                title="Normalized Price",
                scale=alt.Scale(
                    zero=False
                ),
            ),
            color=alt.Color(
                "Stock:N",
                title="Stock",
            ),
            tooltip=[
                "Date:T",
                "Stock:N",
                "Normalized Price:Q",
            ],
        )
        .properties(
            height=450
        )
        .interactive()
    )


    st.altair_chart(
        chart,
        use_container_width=True,
    )


    # ========================================================
    # PEER AVERAGE
    # ========================================================

    if len(normalized.columns) >= 2:

        st.markdown(
            """
            ## Individual stocks vs peer average

            The peer average excludes the stock being analyzed.
            """
        )


        NUM_COLUMNS = 4

        columns = st.columns(
            NUM_COLUMNS
        )


        for index, stock in enumerate(
            normalized.columns
        ):

            peers = normalized.drop(
                columns=[stock]
            )

            peer_average = peers.mean(
                axis=1
            )


            # ------------------------------------------------
            # STOCK VS PEER
            # ------------------------------------------------

            comparison = pd.DataFrame(
                {
                    "Date": normalized.index,
                    stock: normalized[stock],
                    "Peer Average": peer_average,
                }
            )


            comparison = (
                comparison
                .melt(
                    id_vars=["Date"],
                    var_name="Series",
                    value_name="Price",
                )
            )


            peer_chart = (
                alt.Chart(
                    comparison
                )
                .mark_line(
                    strokeWidth=2
                )
                .encode(
                    x="Date:T",
                    y=alt.Y(
                        "Price:Q",
                        scale=alt.Scale(
                            zero=False
                        ),
                    ),
                    color="Series:N",
                    tooltip=[
                        "Date:T",
                        "Series:N",
                        "Price:Q",
                    ],
                )
                .properties(
                    title=f"{stock} vs peer average",
                    height=280,
                )
            )


            # ------------------------------------------------
            # DELTA
            # ------------------------------------------------

            delta = pd.DataFrame(
                {
                    "Date": normalized.index,
                    "Difference": (
                        normalized[stock]
                        - peer_average
                    ),
                }
            )


            delta_chart = (
                alt.Chart(
                    delta
                )
                .mark_area(
                    opacity=0.7
                )
                .encode(
                    x="Date:T",
                    y=alt.Y(
                        "Difference:Q",
                        scale=alt.Scale(
                            zero=False
                        ),
                    ),
                    tooltip=[
                        "Date:T",
                        "Difference:Q",
                    ],
                )
                .properties(
                    title=f"{stock} vs peer difference",
                    height=280,
                )
            )


            with columns[
                index % NUM_COLUMNS
            ]:

                st.altair_chart(
                    peer_chart,
                    use_container_width=True,
                )

                st.altair_chart(
                    delta_chart,
                    use_container_width=True,
                )


# ============================================================
# STOCK ANALYSIS
# ============================================================

elif page == "🔎 Stock Analysis":

    st.markdown(
        '<div class="section-title">'
        '🔎 Indian Stock Analysis'
        '</div>',
        unsafe_allow_html=True,
    )


    stock = st.selectbox(
        "Select stock",
        INDIAN_STOCKS,
    )


    symbol = nse_symbol(
        stock
    )


    with st.spinner(
        "Loading stock..."
    ):

        data = load_data(
            (stock,),
            "1y",
        )


    if data.empty:

        st.error(
            "Stock data unavailable."
        )

        st.stop()


    data = data.dropna()


    current_price = float(
        data[stock].iloc[-1]
    )


    previous_price = float(
        data[stock].iloc[-2]
    )


    change = (
        current_price -
        previous_price
    )


    change_percent = (
        change /
        previous_price
    ) * 100


    st.metric(
        f"{stock} — NSE",
        f"₹{current_price:,.2f}",
        delta=f"{change_percent:+.2f}%",
    )


    # --------------------------------------------------------
    # CANDLESTICK
    # --------------------------------------------------------

    ticker = yf.Ticker(
        symbol
    )


    candle_data = ticker.history(
        period="1y",
        interval="1d",
        auto_adjust=True,
    )


    if not candle_data.empty:

        st.markdown(
            "### 📊 Candlestick Chart"
        )


        import plotly.graph_objects as go


        figure = go.Figure()


        figure.add_trace(
            go.Candlestick(
                x=candle_data.index,
                open=candle_data["Open"],
                high=candle_data["High"],
                low=candle_data["Low"],
                close=candle_data["Close"],
                name=stock,
            )
        )


        figure.update_layout(
            template="plotly_dark",
            height=600,
            xaxis_rangeslider_visible=False,
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# ============================================================
# AI ANALYST
# ============================================================

elif page == "🤖 AI Analyst":

    st.markdown(
        '<div class="section-title">'
        '🤖 AI Market Analyst'
        '</div>',
        unsafe_allow_html=True,
    )


    st.markdown(
        """
        ### Coming next

        Your AI engine will analyze:

        - 📊 Technical indicators
        - 📘 Fundamentals
        - 📈 Price trends
        - 📰 Market news
        - 🟢 Bullish factors
        - 🔴 Bearish factors
        - ⚠️ Risk
        - 🤖 AI explanation
        """
    )


    st.info(
        "Next we will connect your existing Gemini AI stock-analysis engine here."
    )


# ============================================================
# WATCHLIST
# ============================================================

elif page == "⭐ Watchlist":

    st.markdown(
        '<div class="section-title">'
        '⭐ My Watchlist'
        '</div>',
        unsafe_allow_html=True,
    )


    watchlist = st.multiselect(
        "Add stocks",
        INDIAN_STOCKS,
    )


    for stock in watchlist:

        try:

            data = load_data(
                (stock,),
                "5d",
            )

            if not data.empty:

                price = float(
                    data[stock].dropna().iloc[-1]
                )

                st.metric(
                    stock,
                    f"₹{price:,.2f}",
                )

        except Exception:

            st.warning(
                f"Unable to load {stock}"
            )


# ============================================================
# PORTFOLIO
# ============================================================

elif page == "💼 Portfolio":

    st.markdown(
        '<div class="section-title">'
        '💼 Portfolio'
        '</div>',
        unsafe_allow_html=True,
    )


    st.info(
        """
        Portfolio tracking will be added next.

        Planned features:

        • Holdings
        • Buy price
        • Current price
        • Quantity
        • Profit/Loss
        • Portfolio return
        • AI portfolio analysis
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "🇮🇳 AI Stock Analyzer | NSE Market | "
    "Data may be delayed | Educational purposes only | "
    "Not financial advice"
)