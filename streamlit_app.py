import streamlit as st
st.sidebar.title("CITTAM AI ANALYSIS")
st.sidebar.caption("AI Stock Market Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📊 Market Overview",
        "🔍 Stock Analysis",
        "🤖 AI Analyst",
        "⚖️ Compare Stocks",
        "📰 News",
        "⭐ Watchlist",
        "💼 Portfolio",
        "🔔 Alerts",
    ]
)
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="CITTAM AI Stock Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# APPLICATION SETTINGS
# ============================================================

APP_NAME = "CITTAM AI"
APP_VERSION = "2.0"

GEMINI_MODEL = "gemini-3.6-flash"

NIFTY = "^NSEI"
BANK_NIFTY = "^NSEBANK"
SENSEX = "^BSESN"
INDIA_VIX = "^INDIAVIX"


# ============================================================
# INDIAN STOCKS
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
    "ETERNAL",
    "DLF",
    "PIDILITIND",
    "SIEMENS",
    "ABB",
    "AMBUJACEM",
    "ACC",
    "DABUR",
    "GODREJCP",
    "HAVELLS",
    "INDUSINDBK",
    "JINDALSTEL",
    "LICI",
    "PNB",
    "RECLTD",
    "SHRIRAMFIN",
    "TVSMOTOR",
    "VEDL",
    "VOLTAS",
    "ZYDUSLIFE",
    "BANKBARODA",
    "CANBK",
    "IDFCFIRSTB",
    "BHEL",
    "INDIGO",
    "IRFC",
    "JIOFIN",
    "NHPC",
    "PERSISTENT",
    "POLYCAB",
    "TORNTPHARM",
    "DMART",
    "ICICIPRULI",
    "MOTHERSON",
    "CHOLAFIN",
    "INDUSTOWER",
    "MARICO",
    "PIDILITIND",
    "SRF",
    "TATACONSUM",
    "TATAPOWER",
    "TATAELXSI",
    "CANBK",
    "COLPAL",
    "HDFCLIFE",
    "SBILIFE",
    "HDFCAMC",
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
# TIMEFRAME OPTIONS
# ============================================================

TIMEFRAMES = {
    "1 Day": ("1d", "5m"),
    "5 Days": ("5d", "15m"),
    "1 Month": ("1mo", "1d"),
    "3 Months": ("3mo", "1d"),
    "6 Months": ("6mo", "1d"),
    "1 Year": ("1y", "1d"),
    "5 Years": ("5y", "1wk"),
    "10 Years": ("10y", "1mo"),
}


# ============================================================
# CSS
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background: #0b1424;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background: #08111f;
        border-right: 1px solid #20324a;
    }

    .hero-title {
        font-size: 42px;
        font-weight: 750;
        color: #f4f7fb;
        margin-bottom: 3px;
    }

    .hero-subtitle {
        color: #8fa2b8;
        font-size: 16px;
        margin-bottom: 28px;
    }

    .section-title {
        color: #f4f7fb;
        font-size: 27px;
        font-weight: 650;
        margin-top: 22px;
        margin-bottom: 6px;
    }

    .section-subtitle {
        color: #91a2b6;
        font-size: 14px;
        margin-bottom: 18px;
    }

    .ai-card {
        background: linear-gradient(
            135deg,
            #11223a,
            #162c49
        );
        border: 1px solid #31577e;
        border-radius: 16px;
        padding: 24px;
    }

    .ai-title {
        color: #ffffff;
        font-size: 24px;
        font-weight: 700;
    }

    .info-card {
        background: #121f32;
        border: 1px solid #223650;
        border-radius: 14px;
        padding: 18px;
    }

    .positive {
        color: #35d391;
    }

    .negative {
        color: #ff6b78;
    }

    .small-text {
        color: #91a2b6;
        font-size: 13px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

if "portfolio" not in st.session_state:
    st.session_state.portfolio = []

if "alerts" not in st.session_state:
    st.session_state.alerts = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def nse_symbol(symbol):
    """
    Convert an Indian ticker into Yahoo Finance NSE format.
    """

    symbol = str(symbol).strip().upper()

    if symbol.endswith(".NS"):
        return symbol

    return f"{symbol}.NS"


def clean_symbol(symbol):
    return str(symbol).replace(".NS", "").upper()


def safe_float(value):
    try:
        if value is None:
            return None

        if pd.isna(value):
            return None

        return float(value)

    except Exception:
        return None


def format_price(value):
    value = safe_float(value)

    if value is None:
        return "N/A"

    return f"₹{value:,.2f}"


def format_number(value):
    value = safe_float(value)

    if value is None:
        return "N/A"

    return f"{value:,.2f}"


def format_market_cap(value):
    value = safe_float(value)

    if value is None:
        return "N/A"

    if value >= 1_000_000_000_000:
        return f"₹{value / 1_000_000_000_000:.2f}T"

    if value >= 1_000_000_000:
        return f"₹{value / 1_000_000_000:.2f}B"

    if value >= 10_000_000:
        return f"₹{value / 10_000_000:.0f} Cr"

    return f"₹{value:,.0f}"


# ============================================================
# MARKET DATA
# ============================================================

@st.cache_data(
    ttl=120,
    show_spinner=False,
)
def get_history(
    symbol,
    period="1y",
    interval="1d",
):

    try:

        ticker = yf.Ticker(symbol)

        data = ticker.history(
            period=period,
            interval=interval,
            auto_adjust=True,
            prepost=False,
        )

        if data is None:
            return pd.DataFrame()

        if data.empty:
            return pd.DataFrame()

        data = data.dropna(
            subset=[
                "Open",
                "High",
                "Low",
                "Close",
            ],
            how="all",
        )

        return data

    except Exception:
        return pd.DataFrame()


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def get_info(symbol):

    try:
        return yf.Ticker(symbol).info

    except Exception:
        return {}


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def get_news(symbol):

    try:

        ticker = yf.Ticker(symbol)

        news = ticker.news

        if not news:
            return []

        return news[:15]

    except Exception:
        return []


# ============================================================
# TECHNICAL INDICATORS
# ============================================================

def add_indicators(data):

    df = data.copy()

    if df.empty:
        return df

    close = df["Close"]

    # --------------------------------------------------------
    # SIMPLE MOVING AVERAGES
    # --------------------------------------------------------

    df["SMA20"] = close.rolling(
        20
    ).mean()

    df["SMA50"] = close.rolling(
        50
    ).mean()

    df["SMA200"] = close.rolling(
        200
    ).mean()

    # --------------------------------------------------------
    # EXPONENTIAL MOVING AVERAGES
    # --------------------------------------------------------

    df["EMA20"] = close.ewm(
        span=20,
        adjust=False,
    ).mean()

    df["EMA50"] = close.ewm(
        span=50,
        adjust=False,
    ).mean()

    # --------------------------------------------------------
    # RSI
    # --------------------------------------------------------

    delta = close.diff()

    gain = delta.clip(
        lower=0
    )

    loss = -delta.clip(
        upper=0
    )

    avg_gain = gain.rolling(
        14
    ).mean()

    avg_loss = loss.rolling(
        14
    ).mean()

    rs = avg_gain / avg_loss.replace(
        0,
        np.nan,
    )

    df["RSI"] = 100 - (
        100 / (1 + rs)
    )

    # --------------------------------------------------------
    # MACD
    # --------------------------------------------------------

    ema12 = close.ewm(
        span=12,
        adjust=False,
    ).mean()

    ema26 = close.ewm(
        span=26,
        adjust=False,
    ).mean()

    df["MACD"] = ema12 - ema26

    df["MACD_Signal"] = df[
        "MACD"
    ].ewm(
        span=9,
        adjust=False,
    ).mean()

    df["MACD_Histogram"] = (
        df["MACD"]
        - df["MACD_Signal"]
    )

    # --------------------------------------------------------
    # BOLLINGER BANDS
    # --------------------------------------------------------

    bb_middle = close.rolling(
        20
    ).mean()

    bb_std = close.rolling(
        20
    ).std()

    df["BB_Middle"] = bb_middle

    df["BB_Upper"] = (
        bb_middle + 2 * bb_std
    )

    df["BB_Lower"] = (
        bb_middle - 2 * bb_std
    )

    # --------------------------------------------------------
    # RETURNS
    # --------------------------------------------------------

    df["Daily_Return"] = (
        close.pct_change() * 100
    )

    df["Weekly_Return"] = (
        close.pct_change(5) * 100
    )

    df["Monthly_Return"] = (
        close.pct_change(21) * 100
    )

    # --------------------------------------------------------
    # VOLUME
    # --------------------------------------------------------

    if "Volume" in df.columns:

        df["Volume_SMA20"] = (
            df["Volume"]
            .rolling(20)
            .mean()
        )

    return df


# ============================================================
# TECHNICAL SIGNAL
# ============================================================

def get_signal(df):

    if df.empty:
        return "No Data"

    latest = df.iloc[-1]

    score = 0

    price = safe_float(
        latest.get("Close")
    )

    sma20 = safe_float(
        latest.get("SMA20")
    )

    sma50 = safe_float(
        latest.get("SMA50")
    )

    rsi = safe_float(
        latest.get("RSI")
    )

    macd = safe_float(
        latest.get("MACD")
    )

    macd_signal = safe_float(
        latest.get("MACD_Signal")
    )

    if price and sma20:

        if price > sma20:
            score += 1
        else:
            score -= 1

    if price and sma50:

        if price > sma50:
            score += 1
        else:
            score -= 1

    if rsi:

        if 50 <= rsi <= 70:
            score += 1

        elif rsi < 30:
            score += 1

        elif rsi > 75:
            score -= 1

    if macd and macd_signal:

        if macd > macd_signal:
            score += 1
        else:
            score -= 1

    if score >= 3:
        return "Bullish"

    if score <= -2:
        return "Bearish"

    return "Neutral"


# ============================================================
# SUPPORT / RESISTANCE
# ============================================================

def get_support_resistance(df):

    if df.empty:
        return None, None

    recent = df.tail(60)

    support = safe_float(
        recent["Low"].min()
    )

    resistance = safe_float(
        recent["High"].max()
    )

    return support, resistance


# ============================================================
# CHART
# ============================================================

def create_stock_chart(
    df,
    symbol,
    show_sma=True,
    show_ema=False,
    show_bollinger=True,
    show_volume=True,
):

    if df.empty:
        return None

    rows = 2 if show_volume else 1

    row_heights = (
        [0.78, 0.22]
        if show_volume
        else [1]
    )

    fig = make_subplots(
        rows=rows,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=row_heights,
    )

    # --------------------------------------------------------
    # CANDLESTICK
    # --------------------------------------------------------

    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name=symbol,
        ),
        row=1,
        col=1,
    )

    # --------------------------------------------------------
    # SMA
    # --------------------------------------------------------

    if show_sma:

        for column, name in [
            ("SMA20", "SMA 20"),
            ("SMA50", "SMA 50"),
            ("SMA200", "SMA 200"),
        ]:

            if column in df.columns:

                fig.add_trace(
                    go.Scatter(
                        x=df.index,
                        y=df[column],
                        mode="lines",
                        name=name,
                    ),
                    row=1,
                    col=1,
                )

    # --------------------------------------------------------
    # EMA
    # --------------------------------------------------------

    if show_ema:

        for column, name in [
            ("EMA20", "EMA 20"),
            ("EMA50", "EMA 50"),
        ]:

            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[column],
                    mode="lines",
                    name=name,
                ),
                row=1,
                col=1,
            )

    # --------------------------------------------------------
    # BOLLINGER
    # --------------------------------------------------------

    if show_bollinger:

        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["BB_Upper"],
                mode="lines",
                name="BB Upper",
                line=dict(
                    dash="dot"
                ),
            ),
            row=1,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["BB_Lower"],
                mode="lines",
                name="BB Lower",
                line=dict(
                    dash="dot"
                ),
            ),
            row=1,
            col=1,
        )

    # --------------------------------------------------------
    # VOLUME
    # --------------------------------------------------------

    if show_volume and "Volume" in df.columns:

        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df["Volume"],
                name="Volume",
            ),
            row=2,
            col=1,
        )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#121f32",
        plot_bgcolor="#121f32",
        height=650,
        margin=dict(
            l=10,
            r=10,
            t=40,
            b=10,
        ),
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
        ),
    )

    return fig


# ============================================================
# GEMINI
# ============================================================

def get_gemini_client():

    try:

        from google import genai

        api_key = st.secrets.get(
            "GEMINI_API_KEY",
            "",
        )

        if not api_key:
            return None

        return genai.Client(
            api_key=api_key
        )

    except Exception:
        return None


def ask_gemini(prompt):

    client = get_gemini_client()

    if client is None:

        return (
            "⚠️ Gemini is not configured.\n\n"
            "Create `.streamlit/secrets.toml` "
            "and add your GEMINI_API_KEY."
        )

    try:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )

        if response.text:
            return response.text

        return "Gemini returned an empty response."

    except Exception as error:

        return (
            "❌ Gemini API error:\n\n"
            f"{error}"
        )


# ============================================================
# AI STOCK CONTEXT
# ============================================================

def build_stock_context(
    stock,
    df,
    info,
    news=None,
):

    if df.empty:
        return ""

    latest = df.iloc[-1]

    price = safe_float(
        latest.get("Close")
    )

    rsi = safe_float(
        latest.get("RSI")
    )

    macd = safe_float(
        latest.get("MACD")
    )

    macd_signal = safe_float(
        latest.get("MACD_Signal")
    )

    sma20 = safe_float(
        latest.get("SMA20")
    )

    sma50 = safe_float(
        latest.get("SMA50")
    )

    sma200 = safe_float(
        latest.get("SMA200")
    )

    support, resistance = (
        get_support_resistance(df)
    )

    daily_return = safe_float(
        latest.get("Daily_Return")
    )

    weekly_return = safe_float(
        latest.get("Weekly_Return")
    )

    monthly_return = safe_float(
        latest.get("Monthly_Return")
    )

    news_text = ""

    if news:

        headlines = []

        for item in news[:8]:

            content = item.get(
                "content",
                {},
            )

            if isinstance(
                content,
                dict,
            ):

                title = content.get(
                    "title"
                )

            else:

                title = item.get(
                    "title"
                )

            if title:
                headlines.append(
                    str(title)
                )

        if headlines:

            news_text = "\n".join(
                f"- {x}"
                for x in headlines
            )

    context = f"""
CITTAM AI STOCK CONTEXT

Company:
{stock}

Exchange:
NSE India

Current price:
{price}

Daily return:
{daily_return}%

Weekly return:
{weekly_return}%

Monthly return:
{monthly_return}%

RSI:
{rsi}

MACD:
{macd}

MACD Signal:
{macd_signal}

SMA 20:
{sma20}

SMA 50:
{sma50}

SMA 200:
{sma200}

Estimated support:
{support}

Estimated resistance:
{resistance}

P/E:
{info.get("trailingPE", "N/A")}

Forward P/E:
{info.get("forwardPE", "N/A")}

EPS:
{info.get("trailingEps", "N/A")}

Dividend Yield:
{info.get("dividendYield", "N/A")}

Return on Equity:
{info.get("returnOnEquity", "N/A")}

Return on Assets:
{info.get("returnOnAssets", "N/A")}

Market Cap:
{info.get("marketCap", "N/A")}

52 Week High:
{info.get("fiftyTwoWeekHigh", "N/A")}

52 Week Low:
{info.get("fiftyTwoWeekLow", "N/A")}

Sector:
{info.get("sector", "N/A")}

Industry:
{info.get("industry", "N/A")}

Recent news headlines:
{news_text}
"""

    return context


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "## 📈 CITTAM AI"
    )

    st.caption(
        "Indian Stock Market Intelligence"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "📊 Market Overview",
            "🔎 Stock Analysis",
            "⚖️ Compare Stocks",
            "🤖 AI Analyst",
            "📰 News",
            "⭐ Watchlist",
            "💼 Portfolio",
            "🔔 Alerts",
        ],
    )

    st.divider()

    st.markdown(
        "### 🇮🇳 Market"
    )

    st.info(
        "NSE / BSE"
    )

    st.divider()

    st.caption(
        f"CITTAM AI v{APP_VERSION}"
    )

    st.caption(
        "Market data may be delayed."
    )

    st.caption(
        "For educational purposes only."
    )


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="hero-title">🇮🇳 CITTAM AI Stock Analyzer</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-subtitle">
    AI-powered Indian market analysis • Technicals • Fundamentals • News
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DASHBOARD
# ============================================================

if page == "🏠 Dashboard":

    st.markdown(
        '<div class="section-title">Market Snapshot</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Indian market indices and quick stock intelligence'
        '</div>',
        unsafe_allow_html=True,
    )

    index_data = [
        ("NIFTY 50", NIFTY),
        ("BANK NIFTY", BANK_NIFTY),
        ("SENSEX", SENSEX),
        ("INDIA VIX", INDIA_VIX),
    ]

    cols = st.columns(4)

    for i, (name, symbol) in enumerate(
        index_data
    ):

        data = get_history(
            symbol,
            "5d",
            "1d",
        )

        with cols[i]:

            if data.empty:

                st.metric(
                    name,
                    "N/A",
                )

                continue

            current = safe_float(
                data["Close"].iloc[-1]
            )

            if len(data) >= 2:

                previous = safe_float(
                    data["Close"].iloc[-2]
                )

                change = (
                    (current - previous)
                    / previous
                ) * 100

            else:

                change = 0

            st.metric(
                name,
                format_number(current),
                f"{change:+.2f}%",
            )


    st.markdown(
        '<div class="section-title">Quick Stock</div>',
        unsafe_allow_html=True,
    )

    quick_stock = st.selectbox(
        "Select an Indian stock",
        INDIAN_STOCKS,
        index=0,
    )

    quick_data = get_history(
        nse_symbol(quick_stock),
        "1y",
        "1d",
    )

    quick_info = get_info(
        nse_symbol(quick_stock)
    )

    if not quick_data.empty:

        quick_df = add_indicators(
            quick_data
        )

        latest = quick_df.iloc[-1]

        price = safe_float(
            latest["Close"]
        )

        rsi = safe_float(
            latest.get("RSI")
        )

        signal = get_signal(
            quick_df
        )

        c1, c2, c3, c4 = st.columns(4)

        with c1:

            st.metric(
                "Price",
                format_price(price),
            )

        with c2:

            st.metric(
                "Technical Signal",
                signal,
            )

        with c3:

            st.metric(
                "RSI",
                format_number(rsi),
            )

        with c4:

            st.metric(
                "P/E",
                format_number(
                    quick_info.get(
                        "trailingPE"
                    )
                ),
            )

        st.plotly_chart(
            create_stock_chart(
                quick_df.tail(180),
                quick_stock,
            ),
            width="stretch",
        )


# ============================================================
# MARKET OVERVIEW
# ============================================================

elif page == "📊 Market Overview":

    st.markdown(
        '<div class="section-title">'
        '📊 Indian Market Overview'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Track the major Indian market indices'
        '</div>',
        unsafe_allow_html=True,
    )

    index_data = [
        ("NIFTY 50", NIFTY),
        ("BANK NIFTY", BANK_NIFTY),
        ("SENSEX", SENSEX),
        ("INDIA VIX", INDIA_VIX),
    ]

    cols = st.columns(4)

    for i, (name, symbol) in enumerate(
        index_data
    ):

        data = get_history(
            symbol,
            "1mo",
            "1d",
        )

        with cols[i]:

            if data.empty:

                st.metric(
                    name,
                    "N/A",
                )

            else:

                current = safe_float(
                    data["Close"].iloc[-1]
                )

                previous = safe_float(
                    data["Close"].iloc[-2]
                )

                change = (
                    (
                        current
                        - previous
                    )
                    / previous
                ) * 100

                st.metric(
                    name,
                    format_number(current),
                    f"{change:+.2f}%",
                )


    st.markdown(
        "### 📈 NIFTY 50"
    )

    nifty = get_history(
        NIFTY,
        "1y",
        "1d",
    )

    if not nifty.empty:

        nifty_df = add_indicators(
            nifty
        )

        st.plotly_chart(
            create_stock_chart(
                nifty_df.tail(250),
                "NIFTY 50",
            ),
            width="stretch",
        )


# ============================================================
# STOCK ANALYSIS
# ============================================================

elif page == "🔎 Stock Analysis":

    st.markdown(
        '<div class="section-title">'
        '🔎 Stock Analysis'
        '</div>',
        unsafe_allow_html=True,
    )

    search = st.text_input(
        "Search NSE ticker",
        value="RELIANCE",
        placeholder="Example: RELIANCE",
    )

    stock = search.strip().upper()

    if not stock:

        st.warning(
            "Enter a stock symbol."
        )

        st.stop()

    symbol = nse_symbol(
        stock
    )

    period_name = st.selectbox(
        "Chart period",
        list(TIMEFRAMES.keys()),
        index=5,
    )

    period, interval = TIMEFRAMES[
        period_name
    ]

    control1, control2, control3 = (
        st.columns(3)
    )

    with control1:

        show_sma = st.checkbox(
            "Show SMA",
            True,
        )

    with control2:

        show_ema = st.checkbox(
            "Show EMA",
            False,
        )

    with control3:

        show_bb = st.checkbox(
            "Show Bollinger Bands",
            True,
        )

    with st.spinner(
        "Loading market data..."
    ):

        data = get_history(
            symbol,
            period,
            interval,
        )

        info = get_info(
            symbol
        )

    if data.empty:

        st.error(
            f"No Yahoo Finance data was found for {stock}. "
            "Check that the NSE ticker is correct."
        )

        st.stop()

    df = add_indicators(
        data
    )

    latest = df.iloc[-1]

    current_price = safe_float(
        latest["Close"]
    )

    if len(df) >= 2:

        previous_price = safe_float(
            df["Close"].iloc[-2]
        )

        change = (
            (
                current_price
                - previous_price
            )
            / previous_price
        ) * 100

    else:

        change = 0

    signal = get_signal(
        df
    )

    rsi = safe_float(
        latest.get("RSI")
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:

        st.metric(
            "Current Price",
            format_price(
                current_price
            ),
            f"{change:+.2f}%",
        )

    with c2:

        st.metric(
            "Technical Signal",
            signal,
        )

    with c3:

        st.metric(
            "RSI",
            format_number(rsi),
        )

    with c4:

        st.metric(
            "P/E",
            format_number(
                info.get(
                    "trailingPE"
                )
            ),
        )

    with c5:

        st.metric(
            "Market Cap",
            format_market_cap(
                info.get(
                    "marketCap"
                )
            ),
        )


    # --------------------------------------------------------
    # CHART
    # --------------------------------------------------------

    st.markdown(
        "### 📈 Price Chart"
    )

    chart = create_stock_chart(
        df,
        stock,
        show_sma=show_sma,
        show_ema=show_ema,
        show_bollinger=show_bb,
        show_volume=True,
    )

    st.plotly_chart(
        chart,
        width="stretch",
    )


    # --------------------------------------------------------
    # TECHNICAL INDICATORS
    # --------------------------------------------------------

    st.markdown(
        "### 📊 Technical Indicators"
    )

    indicator_cols = st.columns(6)

    indicators = [
        (
            "SMA 20",
            latest.get("SMA20"),
        ),
        (
            "SMA 50",
            latest.get("SMA50"),
        ),
        (
            "SMA 200",
            latest.get("SMA200"),
        ),
        (
            "EMA 20",
            latest.get("EMA20"),
        ),
        (
            "MACD",
            latest.get("MACD"),
        ),
        (
            "MACD Signal",
            latest.get("MACD_Signal"),
        ),
    ]

    for col, (name, value) in zip(
        indicator_cols,
        indicators,
    ):

        with col:

            st.metric(
                name,
                format_number(value),
            )


    # --------------------------------------------------------
    # SUPPORT / RESISTANCE
    # --------------------------------------------------------

    support, resistance = (
        get_support_resistance(df)
    )

    st.markdown(
        "### 🎯 Support & Resistance"
    )

    s1, s2 = st.columns(2)

    with s1:

        st.metric(
            "Estimated Support",
            format_price(
                support
            ),
        )

    with s2:

        st.metric(
            "Estimated Resistance",
            format_price(
                resistance
            ),
        )


    # --------------------------------------------------------
    # FUNDAMENTALS
    # --------------------------------------------------------

    st.markdown(
        "### 📘 Fundamentals"
    )

    fundamental_data = {
        "Company": info.get(
            "longName",
            stock,
        ),
        "Sector": info.get(
            "sector",
            "N/A",
        ),
        "Industry": info.get(
            "industry",
            "N/A",
        ),
        "Market Cap": format_market_cap(
            info.get(
                "marketCap"
            )
        ),
        "P/E Ratio": info.get(
            "trailingPE",
            "N/A",
        ),
        "Forward P/E": info.get(
            "forwardPE",
            "N/A",
        ),
        "EPS": info.get(
            "trailingEps",
            "N/A",
        ),
        "Dividend Yield": info.get(
            "dividendYield",
            "N/A",
        ),
        "ROE": info.get(
            "returnOnEquity",
            "N/A",
        ),
        "ROA": info.get(
            "returnOnAssets",
            "N/A",
        ),
        "52 Week High": info.get(
            "fiftyTwoWeekHigh",
            "N/A",
        ),
        "52 Week Low": info.get(
            "fiftyTwoWeekLow",
            "N/A",
        ),
    }

    fundamental_df = pd.DataFrame(
        fundamental_data.items(),
        columns=[
            "Metric",
            "Value",
        ],
    )

    st.dataframe(
        fundamental_df,
        width="stretch",
        hide_index=True,
    )


    # --------------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------------

    csv_data = df.to_csv().encode(
        "utf-8"
    )

    st.download_button(
        "📥 Download Stock Data",
        data=csv_data,
        file_name=f"{stock}_data.csv",
        mime="text/csv",
    )


# ============================================================
# COMPARE STOCKS
# ============================================================

elif page == "⚖️ Compare Stocks":

    st.markdown(
        '<div class="section-title">'
        '⚖️ Compare Indian Stocks'
        '</div>',
        unsafe_allow_html=True,
    )

    stocks = st.multiselect(
        "Select stocks",
        INDIAN_STOCKS,
        default=DEFAULT_STOCKS,
    )

    horizon = st.selectbox(
        "Comparison period",
        list(TIMEFRAMES.keys()),
        index=4,
    )

    period, interval = TIMEFRAMES[
        horizon
    ]

    if len(stocks) < 2:

        st.info(
            "Select at least two stocks."
        )

        st.stop()

    normalized = pd.DataFrame()

    returns = {}

    with st.spinner(
        "Comparing stocks..."
    ):

        for stock in stocks:

            data = get_history(
                nse_symbol(stock),
                period,
                interval,
            )

            if data.empty:
                continue

            close = data[
                "Close"
            ].dropna()

            if close.empty:
                continue

            normalized[
                stock
            ] = (
                close
                / close.iloc[0]
            ) * 100

            returns[
                stock
            ] = (
                (
                    close.iloc[-1]
                    / close.iloc[0]
                )
                - 1
            ) * 100

    if normalized.empty:

        st.error(
            "Unable to load comparison data."
        )

        st.stop()

    normalized = normalized.dropna(
        how="all"
    )

    fig = go.Figure()

    for stock in normalized.columns:

        fig.add_trace(
            go.Scatter(
                x=normalized.index,
                y=normalized[
                    stock
                ],
                mode="lines",
                name=stock,
            )
        )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#121f32",
        plot_bgcolor="#121f32",
        height=520,
        hovermode="x unified",
        yaxis_title="Normalized Performance",
    )

    st.plotly_chart(
        fig,
        width="stretch",
    )


    # --------------------------------------------------------
    # RANKING
    # --------------------------------------------------------

    ranking = pd.DataFrame(
        {
            "Stock": list(
                returns.keys()
            ),
            "Return %": list(
                returns.values()
            ),
        }
    ).sort_values(
        "Return %",
        ascending=False,
    )

    st.markdown(
        "### 🏆 Performance Ranking"
    )

    st.dataframe(
        ranking,
        width="stretch",
        hide_index=True,
    )


    if not ranking.empty:

        best = ranking.iloc[0]

        worst = ranking.iloc[-1]

        a, b = st.columns(2)

        with a:

            st.metric(
                "🏆 Best",
                best["Stock"],
                f"{best['Return %']:+.2f}%",
            )

        with b:

            st.metric(
                "📉 Worst",
                worst["Stock"],
                f"{worst['Return %']:+.2f}%",
            )


# ============================================================
# AI ANALYST
# ============================================================

elif page == "🤖 AI Analyst":

    st.markdown(
        '<div class="section-title">'
        '🤖 CITTAM AI Analyst'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        'AI analysis using price, technical indicators, fundamentals and recent news'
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

    data = get_history(
        symbol,
        "1y",
        "1d",
    )

    info = get_info(
        symbol
    )

    news = get_news(
        symbol
    )

    if data.empty:

        st.error(
            "Unable to load stock data."
        )

        st.stop()

    df = add_indicators(
        data
    )

    context = build_stock_context(
        stock,
        df,
        info,
        news,
    )

    # --------------------------------------------------------
    # AI REPORT
    # --------------------------------------------------------

    if st.button(
        "🤖 Generate Complete AI Analysis",
        type="primary",
    ):

        prompt = f"""
You are CITTAM AI, an Indian stock market analysis assistant.

Analyze the following NSE stock data.

{context}

Provide a professional but easy-to-understand report.

Use these sections:

# Executive Summary

# Current Trend

# Technical Analysis

Explain:
- RSI
- MACD
- Moving averages
- Momentum
- Bollinger Bands

# Fundamental Analysis

Explain:
- Valuation
- Earnings
- Market capitalization
- Dividend information
- ROE/ROA where available

# Support and Resistance

# Bullish Factors

# Bearish Factors

# Risks

# News Context

# What Investors Should Monitor

# Educational Conclusion

Important:
- Do not guarantee future returns.
- Do not claim certainty about future prices.
- Do not present this as personalized financial advice.
- Clearly distinguish data from interpretation.
- If information is missing, say so.
"""

        with st.spinner(
            "CITTAM AI is analyzing..."
        ):

            answer = ask_gemini(
                prompt
            )

        st.markdown(
            f"""
            <div class="ai-card">
            <div class="ai-title">
            🤖 {stock} AI Analysis
            </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            answer
        )


    # --------------------------------------------------------
    # CHAT
    # --------------------------------------------------------

    st.divider()

    st.markdown(
        "### 💬 Ask CITTAM AI"
    )

    st.caption(
        f"Ask questions about {stock}."
    )

    question = st.chat_input(
        f"Ask anything about {stock}..."
    )

    if question:

        st.chat_message(
            "user"
        ).write(
            question
        )

        chat_prompt = f"""
You are CITTAM AI.

The user is asking about Indian stock:
{stock}

Here is the latest available stock context:

{context}

User question:
{question}

Answer clearly.

If the question asks whether the stock will definitely rise
or fall, explain that future prices cannot be guaranteed.

Use the available data and explain your reasoning.
Do not present personalized financial advice.
"""

        with st.spinner(
            "CITTAM AI is thinking..."
        ):

            response = ask_gemini(
                chat_prompt
            )

        st.chat_message(
            "assistant"
        ).write(
            response
        )


# ============================================================
# NEWS
# ============================================================

elif page == "📰 News":

    st.markdown(
        '<div class="section-title">'
        '📰 Stock News'
        '</div>',
        unsafe_allow_html=True,
    )

    stock = st.selectbox(
        "Select stock",
        INDIAN_STOCKS,
    )

    news = get_news(
        nse_symbol(stock)
    )

    if not news:

        st.info(
            "No news was returned by Yahoo Finance."
        )

    for item in news:

        content = item.get(
            "content",
            {},
        )

        title = None

        if isinstance(
            content,
            dict,
        ):

            title = content.get(
                "title"
            )

        if not title:

            title = item.get(
                "title",
                "News",
            )

        publisher = ""

        if isinstance(
            content,
            dict,
        ):

            provider = content.get(
                "provider",
                {},
            )

            if isinstance(
                provider,
                dict,
            ):

                publisher = provider.get(
                    "displayName",
                    "",
                )

        st.markdown(
            f"### 📰 {title}"
        )

        if publisher:

            st.caption(
                publisher
            )

        st.divider()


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

    selected = st.multiselect(
        "Choose stocks",
        INDIAN_STOCKS,
        default=st.session_state.watchlist,
    )

    st.session_state.watchlist = selected

    if not selected:

        st.info(
            "Add stocks to your watchlist."
        )

    else:

        columns = st.columns(
            min(
                4,
                len(selected),
            )
        )

        for i, stock in enumerate(
            selected
        ):

            data = get_history(
                nse_symbol(stock),
                "5d",
                "1d",
            )

            with columns[
                i % len(columns)
            ]:

                if data.empty:

                    st.metric(
                        stock,
                        "N/A",
                    )

                else:

                    current = safe_float(
                        data[
                            "Close"
                        ].iloc[-1]
                    )

                    previous = safe_float(
                        data[
                            "Close"
                        ].iloc[-2]
                    )

                    change = (
                        (
                            current
                            - previous
                        )
                        / previous
                    ) * 100

                    st.metric(
                        stock,
                        format_price(
                            current
                        ),
                        f"{change:+.2f}%",
                    )


# ============================================================
# PORTFOLIO
# ============================================================

elif page == "💼 Portfolio":

    st.markdown(
        '<div class="section-title">'
        '💼 Portfolio Tracker'
        '</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Prototype portfolio storage is session-based."
    )

    with st.form(
        "portfolio_form"
    ):

        stock = st.selectbox(
            "Stock",
            INDIAN_STOCKS,
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1.0,
            value=1.0,
            step=1.0,
        )

        buy_price = st.number_input(
            "Average Buy Price",
            min_value=0.0,
            value=100.0,
        )

        submitted = st.form_submit_button(
            "➕ Add Holding"
        )

    if submitted:

        st.session_state.portfolio.append(
            {
                "Stock": stock,
                "Quantity": quantity,
                "Buy Price": buy_price,
            }
        )

        st.success(
            f"{stock} added."
        )


    if st.session_state.portfolio:

        rows = []

        for holding in (
            st.session_state.portfolio
        ):

            stock = holding[
                "Stock"
            ]

            quantity = holding[
                "Quantity"
            ]

            buy_price = holding[
                "Buy Price"
            ]

            data = get_history(
                nse_symbol(stock),
                "5d",
                "1d",
            )

            if data.empty:
                continue

            current_price = safe_float(
                data[
                    "Close"
                ].iloc[-1]
            )

            invested = (
                quantity
                * buy_price
            )

            current_value = (
                quantity
                * current_price
            )

            pnl = (
                current_value
                - invested
            )

            pnl_percent = (
                pnl / invested
            ) * 100

            rows.append(
                {
                    "Stock": stock,
                    "Quantity": quantity,
                    "Buy Price": buy_price,
                    "Current Price": current_price,
                    "Invested": invested,
                    "Current Value": current_value,
                    "P/L": pnl,
                    "P/L %": pnl_percent,
                }
            )

        if rows:

            portfolio_df = pd.DataFrame(
                rows
            )

            total_invested = (
                portfolio_df[
                    "Invested"
                ].sum()
            )

            total_value = (
                portfolio_df[
                    "Current Value"
                ].sum()
            )

            total_pnl = (
                total_value
                - total_invested
            )

            total_return = (
                total_pnl
                / total_invested
            ) * 100

            p1, p2, p3 = st.columns(3)

            with p1:

                st.metric(
                    "Invested",
                    format_price(
                        total_invested
                    ),
                )

            with p2:

                st.metric(
                    "Current Value",
                    format_price(
                        total_value
                    ),
                )

            with p3:

                st.metric(
                    "Total P/L",
                    format_price(
                        total_pnl
                    ),
                    f"{total_return:+.2f}%",
                )

            st.dataframe(
                portfolio_df,
                width="stretch",
                hide_index=True,
            )


# ============================================================
# ALERTS
# ============================================================

elif page == "🔔 Alerts":

    st.markdown(
        '<div class="section-title">'
        '🔔 Price Alerts'
        '</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Prototype alerts are checked when the page is loaded."
    )

    with st.form(
        "alert_form"
    ):

        stock = st.selectbox(
            "Stock",
            INDIAN_STOCKS,
        )

        target = st.number_input(
            "Target Price",
            min_value=0.0,
            value=100.0,
        )

        condition = st.selectbox(
            "Condition",
            [
                "Price above target",
                "Price below target",
            ],
        )

        submitted = st.form_submit_button(
            "🔔 Create Alert"
        )

    if submitted:

        st.session_state.alerts.append(
            {
                "Stock": stock,
                "Target": target,
                "Condition": condition,
            }
        )

        st.success(
            f"Alert created for {stock}."
        )


    if st.session_state.alerts:

        st.markdown(
            "### Your Alerts"
        )

        for alert in (
            st.session_state.alerts
        ):

            stock = alert[
                "Stock"
            ]

            target = alert[
                "Target"
            ]

            condition = alert[
                "Condition"
            ]

            data = get_history(
                nse_symbol(stock),
                "5d",
                "1d",
            )

            current = None

            if not data.empty:

                current = safe_float(
                    data[
                        "Close"
                    ].iloc[-1]
                )

            triggered = False

            if current is not None:

                if (
                    condition
                    == "Price above target"
                    and current >= target
                ):

                    triggered = True

                elif (
                    condition
                    == "Price below target"
                    and current <= target
                ):

                    triggered = True

            status = (
                "🔔 TRIGGERED"
                if triggered
                else "⏳ Waiting"
            )

            st.write(
                f"**{stock}** | "
                f"Current: {format_price(current)} | "
                f"Target: {format_price(target)} | "
                f"{condition} | {status}"
            )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "CITTAM AI Stock Analyzer | "
    "NSE / BSE | "
    "Market data may be delayed | "
    "Educational purposes only — not financial advice."
)
st.sidebar.title("🇮🇳 CITTAM AI")
st.sidebar.caption("AI Stock Market Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📊 Market Overview",
        "🔍 Stock Analysis",
        "🤖 AI Analyst",
        "⚖️ Compare Stocks",
        "📰 News",
        "⭐ Watchlist",
        "💼 Portfolio",
        "🔔 Alerts",
    ]
)