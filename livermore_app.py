"""
利弗莫爾量價背離分析系統
Livermore Volume-Price Divergence Trading System
Streamlit Cloud Compatible - No C-extension dependencies
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="利弗莫爾量價系統",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS — Dark Gold Trading Terminal
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Share+Tech+Mono&family=Noto+Sans+TC:wght@300;400;700&display=swap');

:root {
    --gold: #D4AF37;
    --gold-light: #F0D060;
    --red: #FF4444;
    --green: #00CC88;
    --amber: #FFB347;
    --bg: #0A0A0F;
    --bg2: #111118;
    --bg3: #1A1A24;
    --border: #2A2A3A;
    --text: #E8E8F0;
    --muted: #888899;
}

html, body, [class*="css"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Noto Sans TC', sans-serif;
}

/* Header */
.main-header {
    background: linear-gradient(135deg, #0A0A0F 0%, #1A1020 50%, #0A0A0F 100%);
    border-bottom: 2px solid var(--gold);
    padding: 24px 32px;
    margin: -1rem -1rem 2rem -1rem;
    position: relative;
    overflow: hidden;
}
.main-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background: repeating-linear-gradient(
        90deg,
        transparent,
        transparent 60px,
        rgba(212,175,55,0.03) 60px,
        rgba(212,175,55,0.03) 61px
    );
}
.main-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3rem;
    letter-spacing: 0.15em;
    color: var(--gold);
    text-shadow: 0 0 40px rgba(212,175,55,0.4);
    margin: 0;
    line-height: 1;
}
.main-subtitle {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.75rem;
    color: var(--muted);
    letter-spacing: 0.3em;
    margin-top: 4px;
}

/* Signal Cards */
.signal-card {
    background: var(--bg3);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 12px;
    position: relative;
    overflow: hidden;
}
.signal-card.bullish { border-left: 4px solid var(--green); }
.signal-card.bearish { border-left: 4px solid var(--red); }
.signal-card.warning { border-left: 4px solid var(--amber); }
.signal-card.neutral { border-left: 4px solid var(--muted); }

.signal-title {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    color: var(--muted);
    text-transform: uppercase;
    margin-bottom: 6px;
}
.signal-value {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2rem;
    letter-spacing: 0.05em;
    line-height: 1;
}
.signal-value.bull { color: var(--green); }
.signal-value.bear { color: var(--red); }
.signal-value.warn { color: var(--amber); }
.signal-value.gold { color: var(--gold); }

.signal-desc {
    font-size: 0.75rem;
    color: var(--muted);
    margin-top: 4px;
}

/* Phase Badge */
.phase-badge {
    display: inline-block;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.15em;
    padding: 4px 10px;
    border-radius: 3px;
    text-transform: uppercase;
    margin: 2px;
}
.phase-acc { background: rgba(0,204,136,0.15); color: var(--green); border: 1px solid rgba(0,204,136,0.3); }
.phase-bull { background: rgba(212,175,55,0.15); color: var(--gold); border: 1px solid rgba(212,175,55,0.3); }
.phase-dist { background: rgba(255,179,71,0.15); color: var(--amber); border: 1px solid rgba(255,179,71,0.3); }
.phase-bear { background: rgba(255,68,68,0.15); color: var(--red); border: 1px solid rgba(255,68,68,0.3); }

/* Alert Box */
.alert-box {
    background: rgba(255,68,68,0.08);
    border: 1px solid rgba(255,68,68,0.3);
    border-radius: 6px;
    padding: 14px 18px;
    margin: 8px 0;
}
.alert-box.green {
    background: rgba(0,204,136,0.08);
    border-color: rgba(0,204,136,0.3);
}
.alert-box.amber {
    background: rgba(255,179,71,0.08);
    border-color: rgba(255,179,71,0.3);
}
.alert-title {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    margin-bottom: 4px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] .stTextInput input,
section[data-testid="stSidebar"] .stSelectbox select {
    background: var(--bg3) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    font-family: 'Share Tech Mono', monospace !important;
}

/* Metrics */
div[data-testid="metric-container"] {
    background: var(--bg3);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 12px !important;
}

/* Divider */
.gold-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--gold), transparent);
    margin: 24px 0;
    opacity: 0.4;
}

/* Rule list */
.rule-item {
    display: flex;
    gap: 12px;
    padding: 10px 14px;
    margin: 6px 0;
    background: var(--bg3);
    border-radius: 6px;
    border: 1px solid var(--border);
    align-items: flex-start;
}
.rule-num {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.4rem;
    color: var(--gold);
    opacity: 0.6;
    min-width: 24px;
    line-height: 1.2;
}
.rule-text {
    font-size: 0.82rem;
    color: var(--text);
    line-height: 1.5;
}

/* Streamlit overrides */
.stButton button {
    background: linear-gradient(135deg, #1A1020, #2A1A35) !important;
    border: 1px solid var(--gold) !important;
    color: var(--gold) !important;
    font-family: 'Share Tech Mono', monospace !important;
    letter-spacing: 0.1em !important;
    border-radius: 4px !important;
}
.stButton button:hover {
    background: rgba(212,175,55,0.15) !important;
    box-shadow: 0 0 20px rgba(212,175,55,0.2) !important;
}
h1, h2, h3 {
    font-family: 'Bebas Neue', sans-serif !important;
    letter-spacing: 0.08em !important;
    color: var(--gold) !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.1em !important;
}

/* Market Filter Banner */
.filter-banner {
    border-radius: 8px;
    padding: 14px 20px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 16px;
    border: 1px solid;
}
.filter-banner.bull-market {
    background: rgba(0,204,136,0.07);
    border-color: rgba(0,204,136,0.35);
}
.filter-banner.bear-market {
    background: rgba(255,68,68,0.07);
    border-color: rgba(255,68,68,0.35);
}
.filter-banner.mixed-market {
    background: rgba(255,179,71,0.07);
    border-color: rgba(255,179,71,0.35);
}
.filter-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
}
.filter-verdict {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.5rem;
    letter-spacing: 0.08em;
    line-height: 1;
}
.filter-meta {
    font-size: 0.7rem;
    color: var(--muted);
    margin-top: 2px;
}
.filter-blocked {
    background: rgba(255,68,68,0.1);
    border: 1px solid rgba(255,68,68,0.4);
    border-radius: 4px;
    padding: 3px 10px;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.65rem;
    color: #FF4444;
    letter-spacing: 0.1em;
}
.filter-allowed {
    background: rgba(0,204,136,0.1);
    border: 1px solid rgba(0,204,136,0.4);
    border-radius: 4px;
    padding: 3px 10px;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.65rem;
    color: #00CC88;
    letter-spacing: 0.1em;
}
.etf-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 4px 12px;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.68rem;
    margin: 3px;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# LIVERMORE ANALYSIS ENGINE
# ─────────────────────────────────────────────

def calculate_livermore_signals(df: pd.DataFrame) -> pd.DataFrame:
    """Core Livermore Volume-Price Divergence Analysis"""
    df = df.copy()

    # Basic price change
    df['price_change'] = df['Close'].pct_change()
    df['price_up'] = df['price_change'] > 0

    # Volume moving averages
    df['vol_ma20'] = df['Volume'].rolling(20).mean()
    df['vol_ma5'] = df['Volume'].rolling(5).mean()
    df['vol_ratio'] = df['Volume'] / df['vol_ma20']

    # Volume direction
    df['vol_above_avg'] = df['vol_ratio'] > 1.0
    df['vol_heavy'] = df['vol_ratio'] > 1.5
    df['vol_extreme'] = df['vol_ratio'] > 2.0

    # ── Livermore's 4 Key Day Types ──────────────────
    # Day 11 Pattern: Volume UP + Price DOWN = ABNORMAL (distribution warning)
    df['day11_pattern'] = df['vol_above_avg'] & ~df['price_up']

    # Day 12 Pattern: Volume DOWN + Price UP = weak rally (no conviction)
    df['day12_pattern'] = ~df['vol_above_avg'] & df['price_up']

    # Day 13 Pattern: Volume UP + Price DOWN again = advance not carried through
    df['day13_pattern'] = df['vol_above_avg'] & ~df['price_up']

    # Day 14 Pattern: Volume EXTREME + Price DOWN hard = crash / short signal
    df['day14_pattern'] = df['vol_extreme'] & ~df['price_up'] & (df['price_change'] < -0.02)

    # ── Accumulation Detection ──────────────────────
    # Price in range + gradually expanding volume
    df['price_high_20'] = df['High'].rolling(20).max()
    df['price_low_20'] = df['Low'].rolling(20).min()
    df['price_range_20'] = (df['price_high_20'] - df['price_low_20']) / df['price_low_20']
    df['in_range'] = df['price_range_20'] < 0.15  # within 15% range

    # Volume trend (expanding = accumulation)
    df['vol_expanding'] = df['Volume'].rolling(5).mean() > df['Volume'].rolling(20).mean() * 0.9

    df['accumulation_phase'] = df['in_range'] & df['vol_expanding']

    # ── Breakout Detection ──────────────────────────
    df['breakout'] = (
        (df['Close'] > df['price_high_20'].shift(1)) &
        df['vol_heavy']
    )

    # ── Distribution Detection ──────────────────────
    # After a run-up: volume erratic, rallies weak, declines heavy
    df['price_high_50'] = df['High'].rolling(50).max()
    df['near_highs'] = df['Close'] > df['price_high_50'] * 0.92

    # Count divergent days in last 5 sessions
    df['recent_day11'] = df['day11_pattern'].rolling(5).sum()
    df['recent_day12'] = df['day12_pattern'].rolling(5).sum()

    df['distribution_warning'] = (
        df['near_highs'] &
        (df['recent_day11'] >= 2) &
        (df['recent_day12'] >= 1)
    )

    # ── Composite Signal Score ──────────────────────
    # +2 = strong buy, +1 = mild buy, 0 = neutral, -1 = mild short, -2 = strong short
    score = pd.Series(0, index=df.index, dtype=float)

    # Bullish signals
    score += df['accumulation_phase'].astype(float) * 1
    score += df['breakout'].astype(float) * 2
    score += (df['price_up'] & df['vol_heavy']).astype(float) * 1.5

    # Bearish signals
    score -= df['day11_pattern'].astype(float) * 1
    score -= df['day12_pattern'].astype(float) * 0.5
    score -= df['day14_pattern'].astype(float) * 3
    score -= df['distribution_warning'].astype(float) * 2

    df['signal_score'] = score.clip(-5, 5)

    # ── Phase Classification ────────────────────────
    def classify_phase(row):
        if row['accumulation_phase'] and not row['near_highs']:
            return 'ACCUMULATION'
        elif row['breakout']:
            return 'BREAKOUT'
        elif row['near_highs'] and not row['distribution_warning']:
            return 'MARKUP'
        elif row['distribution_warning']:
            return 'DISTRIBUTION'
        elif row['signal_score'] < -2:
            return 'MARKDOWN'
        else:
            return 'NEUTRAL'

    df['phase'] = df.apply(classify_phase, axis=1)

    # ── Livermore Trend Lines ───────────────────────
    df['pivot_high'] = df['High'].rolling(5, center=True).max() == df['High']
    df['pivot_low'] = df['Low'].rolling(5, center=True).min() == df['Low']

    # Support / Resistance using recent pivots
    df['support'] = df['Low'].rolling(20).min()
    df['resistance'] = df['High'].rolling(20).max()

    return df


def get_current_signal(df: pd.DataFrame) -> dict:
    """Extract the current trading signal"""
    latest = df.iloc[-1]
    prev5 = df.iloc[-5:]

    # Day 14 check: multiple distribution signals in last week
    recent_score = df['signal_score'].iloc[-5:].mean()
    day14_recent = df['day14_pattern'].iloc[-3:].any()

    # Determine action
    if day14_recent or (df['distribution_warning'].iloc[-1] and df['signal_score'].iloc[-1] < -2):
        action = "放空"
        action_en = "SHORT"
        action_color = "bear"
        confidence = min(95, int(abs(df['signal_score'].iloc[-1]) / 5 * 100))
    elif df['breakout'].iloc[-3:].any() and recent_score > 1:
        action = "做多"
        action_en = "LONG"
        action_color = "bull"
        confidence = min(90, int(recent_score / 5 * 100))
    elif df['accumulation_phase'].iloc[-1] and recent_score > 0:
        action = "觀察累積"
        action_en = "WATCH"
        action_color = "gold"
        confidence = 60
    elif recent_score < -1:
        action = "警告"
        action_en = "CAUTION"
        action_color = "warn"
        confidence = int(min(80, abs(recent_score) / 5 * 100))
    else:
        action = "中性"
        action_en = "NEUTRAL"
        action_color = "gold"
        confidence = 50

    # Count recent pattern days
    day11_count = int(df['day11_pattern'].iloc[-5:].sum())
    day12_count = int(df['day12_pattern'].iloc[-5:].sum())
    day14_count = int(df['day14_pattern'].iloc[-5:].sum())

    return {
        'action': action,
        'action_en': action_en,
        'action_color': action_color,
        'confidence': confidence,
        'phase': latest['phase'],
        'score': round(float(latest['signal_score']), 2),
        'vol_ratio': round(float(latest['vol_ratio']), 2),
        'price_change': round(float(latest['price_change']) * 100, 2),
        'day11_count': day11_count,
        'day12_count': day12_count,
        'day14_count': day14_count,
        'distribution_warning': bool(latest['distribution_warning']),
        'breakout': bool(latest['breakout']),
        'support': round(float(latest['support']), 2),
        'resistance': round(float(latest['resistance']), 2),
        'close': round(float(latest['Close']), 2),
    }


def calculate_trade_plan(sig: dict, atr: float) -> dict:
    """Generate Livermore-style trade plan"""
    price = sig['close']
    action = sig['action_en']

    if action == 'LONG':
        entry = round(price, 2)
        stop = round(price - 2 * atr, 2)
        target1 = round(price + 3 * atr, 2)
        target2 = round(price + 5 * atr, 2)
        risk = round(price - stop, 2)
        rr = round((target1 - price) / risk, 1) if risk > 0 else 0
    elif action == 'SHORT':
        entry = round(price, 2)
        stop = round(price + 2 * atr, 2)
        target1 = round(price - 3 * atr, 2)
        target2 = round(price - 5 * atr, 2)
        risk = round(stop - price, 2)
        rr = round((price - target1) / risk, 1) if risk > 0 else 0
    else:
        return {}

    return {
        'entry': entry,
        'stop': stop,
        'target1': target1,
        'target2': target2,
        'risk': risk,
        'rr': rr,
        'atr': round(atr, 2),
    }


# ─────────────────────────────────────────────
# QQQ / SPY MARKET FILTER ENGINE
# ─────────────────────────────────────────────

@st.cache_data(ttl=300)
def load_market_etfs(period: str, interval: str) -> dict:
    """Download QQQ and SPY data for market trend filter"""
    result = {}
    for sym in ['QQQ', 'SPY']:
        try:
            raw = yf.download(sym, period=period, interval=interval, progress=False)
            if raw.empty:
                continue
            raw.columns = [c[0] if isinstance(c, tuple) else c for c in raw.columns]
            raw = raw.dropna()
            result[sym] = raw[['Close']]
        except Exception:
            pass
    return result


def calculate_market_filter(etf_data: dict, filter_mode: str, ema_fast: int = 20, ema_slow: int = 50) -> dict:
    """
    Compute QQQ/SPY trend and return market environment verdict.
    Returns dict with trend info for the latest date.
    """
    if not etf_data:
        return {'status': 'UNAVAILABLE', 'trend': 'UNKNOWN', 'color': 'gold',
                'allow_long': True, 'allow_short': True,
                'qqq_trend': 'N/A', 'spy_trend': 'N/A',
                'qqq_price': None, 'spy_price': None,
                'qqq_ema20': None, 'qqq_ema50': None,
                'spy_ema20': None, 'spy_ema50': None,
                'qqq_mom': None, 'spy_mom': None}

    trends = {}
    moms = {}
    prices = {}
    emas = {}

    for sym, df in etf_data.items():
        c = df['Close']
        e20 = c.ewm(span=ema_fast, adjust=False).mean()
        e50 = c.ewm(span=ema_slow, adjust=False).mean()
        mom = c.pct_change(20).iloc[-1]
        trend = 'BULL' if e20.iloc[-1] > e50.iloc[-1] else 'BEAR'
        trends[sym] = trend
        moms[sym] = float(mom) * 100
        prices[sym] = float(c.iloc[-1])
        emas[sym] = {'ema20': float(e20.iloc[-1]), 'ema50': float(e50.iloc[-1])}

    qqq_t = trends.get('QQQ', 'UNKNOWN')
    spy_t = trends.get('SPY', 'UNKNOWN')

    # Market environment
    if qqq_t == 'BULL' and spy_t == 'BULL':
        mkt_trend = 'BULL'
        mkt_color = 'bull'
        mkt_label = '大盤牛市'
        mkt_label_en = 'BULL MARKET'
    elif qqq_t == 'BEAR' and spy_t == 'BEAR':
        mkt_trend = 'BEAR'
        mkt_color = 'bear'
        mkt_label = '大盤熊市'
        mkt_label_en = 'BEAR MARKET'
    else:
        mkt_trend = 'MIXED'
        mkt_color = 'warn'
        mkt_label = '大盤混合'
        mkt_label_en = 'MIXED MARKET'

    # Filter logic
    if filter_mode == 'strict':
        allow_long  = (mkt_trend == 'BULL')
        allow_short = (mkt_trend == 'BEAR')
    elif filter_mode == 'moderate':
        allow_long  = (mkt_trend != 'BEAR')
        allow_short = (mkt_trend != 'BULL')
    elif filter_mode == 'momentum':
        qqq_mom = moms.get('QQQ', 0)
        spy_mom = moms.get('SPY', 0)
        allow_long  = not (qqq_mom < -3 or spy_mom < -3)
        allow_short = not (qqq_mom > 3 and spy_mom > 3)
    else:  # off
        allow_long  = True
        allow_short = True

    return {
        'status': 'OK',
        'trend': mkt_trend,
        'color': mkt_color,
        'label': mkt_label,
        'label_en': mkt_label_en,
        'allow_long': allow_long,
        'allow_short': allow_short,
        'qqq_trend': qqq_t,
        'spy_trend': spy_t,
        'qqq_price': prices.get('QQQ'),
        'spy_price': prices.get('SPY'),
        'qqq_ema20': emas.get('QQQ', {}).get('ema20'),
        'qqq_ema50': emas.get('QQQ', {}).get('ema50'),
        'spy_ema20': emas.get('SPY', {}).get('ema20'),
        'spy_ema50': emas.get('SPY', {}).get('ema50'),
        'qqq_mom': moms.get('QQQ'),
        'spy_mom': moms.get('SPY'),
    }


def apply_market_filter_to_signal(sig: dict, mf: dict) -> dict:
    """Override the trading signal based on market filter verdict"""
    sig = sig.copy()
    if mf['status'] == 'UNAVAILABLE':
        sig['filter_applied'] = False
        sig['filter_blocked'] = False
        return sig

    sig['filter_applied'] = True
    original_action = sig['action_en']

    # Block signal if market filter disagrees
    if original_action == 'LONG' and not mf['allow_long']:
        sig['action'] = '過濾屏蔽'
        sig['action_en'] = 'BLOCKED'
        sig['action_color'] = 'warn'
        sig['filter_blocked'] = True
        sig['filter_block_reason'] = f"大盤{mf['label']}，禁止做多"
    elif original_action == 'SHORT' and not mf['allow_short']:
        sig['action'] = '過濾屏蔽'
        sig['action_en'] = 'BLOCKED'
        sig['action_color'] = 'warn'
        sig['filter_blocked'] = True
        sig['filter_block_reason'] = f"大盤{mf['label']}，禁止放空"
    else:
        sig['filter_blocked'] = False
        sig['filter_block_reason'] = ''

    return sig


def build_market_filter_chart(etf_data: dict, period: str, ema_fast: int = 20, ema_slow: int = 50) -> go.Figure:
    """Build QQQ + SPY dual-panel trend chart with EMA overlay"""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        row_heights=[0.5, 0.5], vertical_spacing=0.04)

    colors_map = {'QQQ': ('#FFB347', '#FF8800'), 'SPY': ('#00AAFF', '#0066CC')}

    for row_idx, sym in enumerate(['QQQ', 'SPY'], 1):
        if sym not in etf_data:
            continue
        c = etf_data[sym]['Close']
        e20 = c.ewm(span=ema_fast, adjust=False).mean()
        e50 = c.ewm(span=ema_slow, adjust=False).mean()
        main_col, dark_col = colors_map[sym]

        fig.add_trace(go.Scatter(
            x=c.index, y=c.values, name=sym,
            line=dict(color=main_col, width=2),
        ), row=row_idx, col=1)
        fig.add_trace(go.Scatter(
            x=e20.index, y=e20.values, name=f'{sym} EMA{ema_fast}',
            line=dict(color='rgba(255,255,255,0.5)', width=1.2, dash='dot'),
        ), row=row_idx, col=1)
        fig.add_trace(go.Scatter(
            x=e50.index, y=e50.values, name=f'{sym} EMA{ema_slow}',
            line=dict(color='rgba(255,68,68,0.5)', width=1.2, dash='dash'),
        ), row=row_idx, col=1)

        # Shade bull/bear zones
        bull_mask = e20 > e50
        in_bull = False
        start_x = None
        dates = list(c.index)
        for i, (d, bv) in enumerate(zip(dates, bull_mask)):
            if bv and not in_bull:
                in_bull = True; start_x = d
            elif not bv and in_bull:
                in_bull = False
                fig.add_vrect(x0=start_x, x1=d,
                    fillcolor='rgba(0,204,136,0.06)', line_width=0,
                    row=row_idx, col=1)
        if in_bull and start_x:
            fig.add_vrect(x0=start_x, x1=dates[-1],
                fillcolor='rgba(0,204,136,0.06)', line_width=0,
                row=row_idx, col=1)

        # Label
        fig.add_annotation(x=0.01, xref='paper',
            y=1.0 if row_idx == 1 else 0.47, yref='paper',
            text=f"<b style='color:{main_col}'>{sym}</b>",
            showarrow=False, font=dict(size=11), xanchor='left')

    fig.update_layout(
        paper_bgcolor='#0A0A0F', plot_bgcolor='#111118',
        font=dict(family='Share Tech Mono', color='#888899', size=10),
        height=420, margin=dict(l=10, r=10, t=30, b=10),
        showlegend=True,
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=9),
                    orientation='h', yanchor='bottom', y=1.01),
        title=dict(
            text='<b style="color:#D4AF37">QQQ / SPY 大盤趨勢過濾器</b>',
            x=0.01, y=0.99, font=dict(size=13)),
        xaxis_rangeslider_visible=False,
    )
    for i in range(1, 3):
        fig.update_xaxes(gridcolor='rgba(255,255,255,0.04)', row=i, col=1)
        fig.update_yaxes(gridcolor='rgba(255,255,255,0.04)', row=i, col=1)

    return fig


# ─────────────────────────────────────────────
# CHART BUILDER
# ─────────────────────────────────────────────

def build_livermore_chart(df: pd.DataFrame, ticker: str) -> go.Figure:
    """Build the Livermore-style annotated chart"""
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        row_heights=[0.55, 0.25, 0.20],
        vertical_spacing=0.02,
        subplot_titles=('', '', '')
    )

    # ── Candlestick ──────────────────────────────
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='Price',
        increasing_line_color='#00CC88',
        decreasing_line_color='#FF4444',
        increasing_fillcolor='rgba(0,204,136,0.8)',
        decreasing_fillcolor='rgba(255,68,68,0.8)',
    ), row=1, col=1)

    # Support / Resistance
    fig.add_trace(go.Scatter(
        x=df.index, y=df['support'],
        line=dict(color='rgba(0,204,136,0.3)', width=1, dash='dot'),
        name='支撐位', showlegend=False
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=df['resistance'],
        line=dict(color='rgba(255,68,68,0.3)', width=1, dash='dot'),
        name='阻力位', showlegend=False
    ), row=1, col=1)

    # ── Annotations: Day 11/14 patterns ─────────
    for i, row_data in df.iterrows():
        if row_data['day14_pattern']:
            fig.add_annotation(
                x=i, y=row_data['High'] * 1.01,
                text="⚡14", showarrow=False,
                font=dict(color='#FF4444', size=11),
                row=1, col=1
            )
        elif row_data['day11_pattern']:
            fig.add_annotation(
                x=i, y=row_data['High'] * 1.01,
                text="⚠11", showarrow=False,
                font=dict(color='#FFB347', size=10),
                row=1, col=1
            )
        elif row_data['breakout']:
            fig.add_annotation(
                x=i, y=row_data['Low'] * 0.99,
                text="🚀", showarrow=False,
                font=dict(size=12),
                row=1, col=1
            )

    # Phase background shading
    phase_colors = {
        'ACCUMULATION': 'rgba(0,204,136,0.05)',
        'BREAKOUT': 'rgba(212,175,55,0.08)',
        'MARKUP': 'rgba(212,175,55,0.04)',
        'DISTRIBUTION': 'rgba(255,179,71,0.08)',
        'MARKDOWN': 'rgba(255,68,68,0.06)',
    }

    # ── Volume bars ──────────────────────────────
    colors_vol = []
    for i, row_data in df.iterrows():
        if row_data['day14_pattern']:
            colors_vol.append('#FF0000')
        elif row_data['day11_pattern']:
            colors_vol.append('#FF6644')
        elif row_data['day12_pattern']:
            colors_vol.append('#888800')
        elif row_data['price_up'] and row_data['vol_heavy']:
            colors_vol.append('#00CC88')
        elif row_data['price_up']:
            colors_vol.append('rgba(0,204,136,0.5)')
        elif row_data['vol_heavy']:
            colors_vol.append('rgba(255,68,68,0.8)')
        else:
            colors_vol.append('rgba(255,68,68,0.4)')

    fig.add_trace(go.Bar(
        x=df.index,
        y=df['Volume'],
        marker_color=colors_vol,
        name='Volume',
        showlegend=False
    ), row=2, col=1)

    # Vol MA
    fig.add_trace(go.Scatter(
        x=df.index, y=df['vol_ma20'],
        line=dict(color='rgba(212,175,55,0.6)', width=1.5),
        name='Vol MA20', showlegend=False
    ), row=2, col=1)

    # ── Signal Score ─────────────────────────────
    score_colors = ['#00CC88' if s > 0 else '#FF4444' for s in df['signal_score']]
    fig.add_trace(go.Bar(
        x=df.index,
        y=df['signal_score'],
        marker_color=score_colors,
        name='信號分數',
        showlegend=False
    ), row=3, col=1)
    fig.add_hline(y=0, line_color='rgba(255,255,255,0.2)', row=3, col=1)
    fig.add_hline(y=2, line_color='rgba(0,204,136,0.3)', line_dash='dot', row=3, col=1)
    fig.add_hline(y=-2, line_color='rgba(255,68,68,0.3)', line_dash='dot', row=3, col=1)

    # ── Layout ───────────────────────────────────
    fig.update_layout(
        paper_bgcolor='#0A0A0F',
        plot_bgcolor='#111118',
        font=dict(family='Share Tech Mono', color='#888899', size=11),
        title=dict(
            text=f'<b style="color:#D4AF37;font-size:16px">{ticker} — 利弗莫爾量價分析</b>',
            x=0.01, y=0.99
        ),
        xaxis_rangeslider_visible=False,
        margin=dict(l=10, r=10, t=40, b=10),
        height=680,
        showlegend=False,
        xaxis3=dict(
            showgrid=True,
            gridcolor='rgba(255,255,255,0.05)',
            zeroline=False,
        ),
    )

    for i in range(1, 4):
        fig.update_xaxes(
            gridcolor='rgba(255,255,255,0.05)',
            zerolinecolor='rgba(255,255,255,0.1)',
            showgrid=True,
            row=i, col=1
        )
        fig.update_yaxes(
            gridcolor='rgba(255,255,255,0.05)',
            zerolinecolor='rgba(255,255,255,0.1)',
            showgrid=True,
            row=i, col=1
        )

    # Row labels
    fig.add_annotation(x=0, xref='paper', y=1, yref='paper',
        text="<b>K線圖</b>", showarrow=False,
        font=dict(color='#D4AF37', size=10), xanchor='left')
    fig.add_annotation(x=0, xref='paper', y=0.42, yref='paper',
        text="<b>成交量</b>", showarrow=False,
        font=dict(color='#D4AF37', size=10), xanchor='left')
    fig.add_annotation(x=0, xref='paper', y=0.17, yref='paper',
        text="<b>利弗莫爾信號</b>", showarrow=False,
        font=dict(color='#D4AF37', size=10), xanchor='left')

    return fig


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style='font-family:Bebas Neue,sans-serif;font-size:1.8rem;
                color:#D4AF37;letter-spacing:0.15em;margin-bottom:4px;'>
        利弗莫爾系統
    </div>
    <div style='font-family:Share Tech Mono,monospace;font-size:0.65rem;
                color:#555566;letter-spacing:0.2em;margin-bottom:20px;'>
        LIVERMORE VOLUME · PRICE SYSTEM
    </div>
    """, unsafe_allow_html=True)

    # ── Multi-stock Watchlist ─────────────────
    st.markdown("""
    <div style='font-family:Share Tech Mono,monospace;font-size:0.65rem;
                color:#D4AF37;letter-spacing:0.15em;margin-bottom:8px;'>
        股票組合 · WATCHLIST
    </div>
    """, unsafe_allow_html=True)

    PRESETS = {
        "科技巨頭": "TSLA,AAPL,NVDA,MSFT,META",
        "Mag 7":   "TSLA,AAPL,NVDA,MSFT,META,AMZN,GOOGL",
        "半導體":   "NVDA,AMD,INTC,TSM,QCOM",
        "中概":    "BABA,JD,PDD,BIDU",
        "ETF":     "QQQ,SPY,ARKK,SOXL",
    }
    preset_cols = st.columns(len(PRESETS))
    preset_clicked = None
    for idx, (pname, ptickers) in enumerate(PRESETS.items()):
        with preset_cols[idx]:
            if st.button(pname, key=f"pre_{idx}", use_container_width=True):
                preset_clicked = ptickers
                st.session_state['watchlist_input'] = ptickers

    default_wl = st.session_state.get('watchlist_input', 'TSLA,AAPL,NVDA,MSFT,META')
    raw_input = st.text_input(
        "自訂股票（逗號分隔，最多10隻）",
        value=default_wl,
        help="例如：TSLA,AAPL,NVDA,MSFT",
        key="watchlist_text"
    )
    st.session_state['watchlist_input'] = raw_input

    tickers_list = [t.strip().upper() for t in raw_input.split(',') if t.strip()][:10]
    tickers_list = list(dict.fromkeys(tickers_list))  # deduplicate

    if not tickers_list:
        tickers_list = ['TSLA']

    # Active ticker for detail view
    if 'active_ticker' not in st.session_state or st.session_state.active_ticker not in tickers_list:
        st.session_state.active_ticker = tickers_list[0]

    # Active ticker pill selector
    st.markdown("""
    <div style='font-family:Share Tech Mono,monospace;font-size:0.6rem;
                color:#555566;letter-spacing:0.15em;margin:8px 0 4px;'>
        詳細分析股票
    </div>
    """, unsafe_allow_html=True)
    active_ticker = st.selectbox(
        "選擇詳細分析",
        tickers_list,
        index=tickers_list.index(st.session_state.active_ticker) if st.session_state.active_ticker in tickers_list else 0,
        label_visibility="collapsed",
        key="active_sel"
    )
    st.session_state.active_ticker = active_ticker

    # single legacy alias for rest of code
    ticker = active_ticker

    period_map = {
        "3個月 (3M)": "3mo",
        "6個月 (6M)": "6mo",
        "1年 (1Y)": "1y",
        "2年 (2Y)": "2y",
    }
    period_label = st.selectbox("時間週期", list(period_map.keys()), index=1)
    period = period_map[period_label]

    interval_map = {
        "日線 (1D)": "1d",
        "週線 (1W)": "1wk",
    }
    interval_label = st.selectbox("K線週期", list(interval_map.keys()), index=0)
    interval = interval_map[interval_label]

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div style='font-family:Share Tech Mono,monospace;font-size:0.65rem;
                color:#555566;letter-spacing:0.15em;margin-bottom:10px;'>
        訊號靈敏度設定
    </div>
    """, unsafe_allow_html=True)

    vol_threshold = st.slider("成交量倍數閾值", 1.2, 3.0, 1.5, 0.1,
                              help="高於此倍數視為放量")
    dist_days = st.slider("分銷偵測天數", 3, 10, 5,
                          help="掃描最近N天的背離日")

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    # ── Market Filter Settings ────────────────
    st.markdown("""
    <div style='font-family:Share Tech Mono,monospace;font-size:0.65rem;
                color:#D4AF37;letter-spacing:0.15em;margin-bottom:10px;'>
        🔰 QQQ / SPY 大盤過濾器
    </div>
    """, unsafe_allow_html=True)

    filter_mode_map = {
        "關閉 (不過濾)":  "off",
        "嚴格 (順勢才進)": "strict",
        "溫和 (不逆勢進)": "moderate",
        "動量 (20日動量)": "momentum",
    }
    filter_label = st.selectbox(
        "過濾模式",
        list(filter_mode_map.keys()),
        index=1,
        help="嚴格：牛市只做多 / 熊市只放空。溫和：不允許完全逆勢。動量：依20日漲跌過濾。"
    )
    filter_mode = filter_mode_map[filter_label]

    if filter_mode != 'off':
        ema_fast = st.slider("快線 EMA", 10, 30, 20, 1, help="EMA快線週期（預設20日）")
        ema_slow = st.slider("慢線 EMA", 30, 100, 50, 5, help="EMA慢線週期（預設50日）")
    else:
        ema_fast, ema_slow = 20, 50

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    analyze_btn = st.button("🔍  分析市場", use_container_width=True)

    st.markdown("""
    <div style='margin-top:16px;padding:12px;background:#111118;
                border:1px solid #2A2A3A;border-radius:6px;'>
    <div style='font-family:Share Tech Mono,monospace;font-size:0.6rem;
                color:#D4AF37;letter-spacing:0.15em;margin-bottom:8px;'>
        利弗莫爾四大異常日
    </div>
    <div style='font-size:0.68rem;color:#888899;line-height:1.9;'>
        ⚠️ <b style='color:#FFB347'>第11日</b> 量增價跌 — 異常<br>
        📉 <b style='color:#888899'>第12日</b> 量縮價漲 — 無力<br>
        🔄 <b style='color:#888899'>第13日</b> 量增價跌 — 未延續<br>
        ⚡ <b style='color:#FF4444'>第14日</b> 極量暴跌 — 放空!
    </div>
    </div>
    <div style='margin-top:10px;padding:12px;background:#111118;
                border:1px solid #2A2A3A;border-radius:6px;'>
    <div style='font-family:Share Tech Mono,monospace;font-size:0.6rem;
                color:#D4AF37;letter-spacing:0.15em;margin-bottom:8px;'>
        大盤過濾邏輯
    </div>
    <div style='font-size:0.66rem;color:#888899;line-height:1.9;'>
        📈 <b style='color:#00CC88'>牛市</b> QQQ+SPY EMA20&gt;EMA50<br>
        📉 <b style='color:#FF4444'>熊市</b> QQQ+SPY EMA20&lt;EMA50<br>
        ⚖️ <b style='color:#FFB347'>混合</b> 兩者方向不一致<br>
        <span style='opacity:0.4;'>─────────────────</span><br>
        嚴格：牛市只做多 / 熊市只放空<br>
        溫和：不完全逆勢即可進場<br>
        動量：依20日漲跌幅過濾
    </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────

st.markdown("""
<div class='main-header'>
    <div class='main-title'>利弗莫爾量價系統</div>
    <div class='main-subtitle'>JESSE LIVERMORE · VOLUME PRICE DIVERGENCE · SPECULATIVE CHART SYSTEM</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────

if 'data' not in st.session_state:
    st.session_state.data = {}          # dict: ticker -> raw df
    st.session_state.ticker_loaded = None
    st.session_state.etf_data = {}

@st.cache_data(ttl=300)
def load_data(ticker, period, interval):
    try:
        df = yf.download(ticker, period=period, interval=interval, progress=False)
        if df.empty:
            return None
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        df = df.dropna()
        return df
    except Exception:
        return None

# ── Load all tickers in watchlist ────────────
tickers_to_load = [t for t in tickers_list if t not in st.session_state.data]
if analyze_btn or tickers_to_load:
    with st.spinner(f"正在下載 {', '.join(tickers_list)} 及大盤數據..."):
        for t in tickers_list:
            if t not in st.session_state.data or analyze_btn:
                raw = load_data(t, period, interval)
                if raw is not None:
                    st.session_state.data[t] = raw
        etf_data = load_market_etfs(period, interval)
        st.session_state.etf_data = etf_data

# Remove stale tickers no longer in list
for stale in list(st.session_state.data.keys()):
    if stale not in tickers_list:
        del st.session_state.data[stale]

# Active ticker data
if active_ticker not in st.session_state.data:
    st.error(f"❌ 無法載入 {active_ticker} 數據，請確認股票代號是否正確。")
    st.stop()

df_raw       = st.session_state.data[active_ticker]
ticker_loaded = active_ticker
etf_data      = st.session_state.etf_data

# ── Run analysis for ACTIVE ticker ───────────
df   = calculate_livermore_signals(df_raw)
sig  = get_current_signal(df)
mf   = calculate_market_filter(etf_data, filter_mode, ema_fast, ema_slow)
sig  = apply_market_filter_to_signal(sig, mf)

high_low   = df['High'] - df['Low']
high_close = (df['High'] - df['Close'].shift()).abs()
low_close  = (df['Low']  - df['Close'].shift()).abs()
atr        = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1).rolling(14).mean().iloc[-1]
trade_plan = calculate_trade_plan(sig, float(atr))

# ── Pre-compute signals for ALL tickers ──────
@st.cache_data(ttl=300)
def compute_all_signals(tickers_key, period, interval, filter_mode, ema_fast, ema_slow):
    """Cache key uses frozen tuple of tickers."""
    return {}   # placeholder; real computation below

all_signals = {}
for t in tickers_list:
    if t in st.session_state.data:
        try:
            _df  = calculate_livermore_signals(st.session_state.data[t])
            _sig = get_current_signal(_df)
            _sig = apply_market_filter_to_signal(_sig, mf)
            _hl  = _df['High'] - _df['Low']
            _hc  = (_df['High'] - _df['Close'].shift()).abs()
            _lc  = (_df['Low']  - _df['Close'].shift()).abs()
            _atr = pd.concat([_hl, _hc, _lc], axis=1).max(axis=1).rolling(14).mean().iloc[-1]
            _sig['atr'] = round(float(_atr), 2)
            all_signals[t] = _sig
        except Exception:
            pass



# ─────────────────────────────────────────────
# MARKET FILTER BANNER
# ─────────────────────────────────────────────

if filter_mode != 'off' and mf['status'] == 'OK':
    trend_css  = {'BULL': 'bull-market', 'BEAR': 'bear-market', 'MIXED': 'mixed-market'}[mf['trend']]
    trend_icon = {'BULL': '📈', 'BEAR': '📉', 'MIXED': '⚖️'}[mf['trend']]
    val_color  = {'BULL': '#00CC88', 'BEAR': '#FF4444', 'MIXED': '#FFB347'}[mf['trend']]

    qqq_col = '#00CC88' if mf['qqq_trend'] == 'BULL' else '#FF4444'
    spy_col  = '#00CC88' if mf['spy_trend'] == 'BULL' else '#FF4444'

    allow_long_html  = "<span class='filter-allowed'>✅ 做多 ALLOWED</span>" if mf['allow_long']  else "<span class='filter-blocked'>🚫 做多 BLOCKED</span>"
    allow_short_html = "<span class='filter-allowed'>✅ 放空 ALLOWED</span>" if mf['allow_short'] else "<span class='filter-blocked'>🚫 放空 BLOCKED</span>"

    qqq_ema_diff = ((mf['qqq_ema20'] - mf['qqq_ema50']) / mf['qqq_ema50'] * 100) if mf['qqq_ema20'] else 0
    spy_ema_diff = ((mf['spy_ema20'] - mf['spy_ema50']) / mf['spy_ema50'] * 100) if mf['spy_ema20'] else 0
    qqq_mom_val  = mf['qqq_mom'] or 0
    spy_mom_val  = mf['spy_mom'] or 0
    qqq_mom_col  = '#00CC88' if qqq_mom_val > 0 else '#FF4444'
    spy_mom_col  = '#00CC88' if spy_mom_val > 0 else '#FF4444'
    mf_label     = mf['label']
    mf_label_en  = mf['label_en']
    qqq_trend_v  = mf['qqq_trend']
    spy_trend_v  = mf['spy_trend']

    banner_html = (
        f"<div class='filter-banner {trend_css}'>"
        f"<div style='font-size:2rem;'>{trend_icon}</div>"
        f"<div style='flex:1;'>"
        f"<div class='filter-label' style='color:{val_color};'>大盤環境 · MARKET ENVIRONMENT</div>"
        f"<div class='filter-verdict' style='color:{val_color};'>{mf_label} · {mf_label_en}</div>"
        f"<div class='filter-meta'>模式：{filter_label} &nbsp;|&nbsp;"
        f"<span class='etf-pill'>QQQ <span style='color:{qqq_col};font-weight:700;'>▪ {qqq_trend_v}</span>"
        f"&nbsp; EMA差 <span style='color:{qqq_col};'>{qqq_ema_diff:+.1f}%</span>"
        f"&nbsp; 動量 <span style='color:{qqq_mom_col};'>{qqq_mom_val:+.1f}%</span></span>"
        f"<span class='etf-pill'>SPY <span style='color:{spy_col};font-weight:700;'>▪ {spy_trend_v}</span>"
        f"&nbsp; EMA差 <span style='color:{spy_col};'>{spy_ema_diff:+.1f}%</span>"
        f"&nbsp; 動量 <span style='color:{spy_mom_col};'>{spy_mom_val:+.1f}%</span></span>"
        f"</div></div>"
        f"<div style='text-align:right;display:flex;flex-direction:column;gap:6px;'>"
        f"{allow_long_html}{allow_short_html}</div></div>"
    )
    st.markdown(banner_html, unsafe_allow_html=True)

elif filter_mode == 'off':
    st.markdown("""
    <div style='background:rgba(136,136,153,0.06);border:1px solid #2A2A3A;border-radius:8px;
                padding:10px 18px;margin-bottom:16px;font-family:Share Tech Mono,monospace;
                font-size:0.68rem;color:#555566;letter-spacing:0.1em;'>
        🔕 大盤過濾器已關閉 · MARKET FILTER OFF — 直接使用利弗莫爾原始信號
    </div>
    """, unsafe_allow_html=True)

elif mf['status'] == 'UNAVAILABLE':
    st.markdown("""
    <div style='background:rgba(255,179,71,0.06);border:1px solid rgba(255,179,71,0.3);
                border-radius:8px;padding:10px 18px;margin-bottom:16px;
                font-family:Share Tech Mono,monospace;font-size:0.68rem;color:#FFB347;'>
        ⚠️ 無法載入 QQQ/SPY 數據，過濾器暫停 — 使用原始信號
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# WATCHLIST OVERVIEW TABLE
# ─────────────────────────────────────────────

ACTION_ICON = {
    'LONG':    ('做多', '#00CC88', '📈'),
    'SHORT':   ('放空', '#FF4444', '📉'),
    'BLOCKED': ('屏蔽', '#FFB347', '🚫'),
    'WATCH':   ('觀察', '#D4AF37', '👁'),
    'CAUTION': ('警告', '#FFB347', '⚠️'),
    'NEUTRAL': ('中性', '#888899', '—'),
}
PHASE_ZH_BRIEF = {
    'ACCUMULATION': '累積', 'BREAKOUT': '突破', 'MARKUP': '主升',
    'DISTRIBUTION': '分銷', 'MARKDOWN': '下跌', 'NEUTRAL': '中性'
}

if len(tickers_list) > 1 and all_signals:
    st.markdown("""
    <div style='font-family:Share Tech Mono,monospace;font-size:0.65rem;color:#D4AF37;
                letter-spacing:0.15em;margin-bottom:10px;'>
        📋 自選股總覽 · WATCHLIST OVERVIEW
    </div>
    """, unsafe_allow_html=True)

    overview_cols = st.columns(len(tickers_list))
    for col_w, t in zip(overview_cols, tickers_list):
        if t not in all_signals:
            continue
        s = all_signals[t]
        act_en = s['action_en']
        act_zh, act_col, act_icon = ACTION_ICON.get(act_en, ('—', '#888899', '—'))
        phase_label = PHASE_ZH_BRIEF.get(s['phase'], s['phase'])
        score_col = '#00CC88' if s['score'] > 0 else '#FF4444' if s['score'] < 0 else '#888899'
        px_col    = '#00CC88' if s['price_change'] > 0 else '#FF4444'
        px_sign   = '+' if s['price_change'] > 0 else ''
        # Highlight active ticker
        border_col = '#D4AF37' if t == active_ticker else '#2A2A3A'
        bg_col     = 'rgba(212,175,55,0.06)' if t == active_ticker else '#151520'

        card_html = (
            f"<div style='background:{bg_col};border:1px solid {border_col};"
            f"border-top:3px solid {act_col};border-radius:6px;padding:12px 10px;"
            f"cursor:pointer;'>"
            f"<div style='font-family:Share Tech Mono,monospace;font-size:0.7rem;"
            f"color:#D4AF37;font-weight:700;letter-spacing:0.1em;'>{t}</div>"
            f"<div style='font-family:Bebas Neue,sans-serif;font-size:1.4rem;"
            f"color:{act_col};line-height:1.1;margin:4px 0;'>{act_icon} {act_zh}</div>"
            f"<div style='font-size:0.65rem;color:{score_col};font-family:monospace;"
            f"font-weight:700;'>信號分 {s['score']:+.1f}</div>"
            f"<div style='display:flex;justify-content:space-between;margin-top:6px;'>"
            f"<span style='font-size:0.62rem;color:#888899;'>{phase_label}</span>"
            f"<span style='font-size:0.62rem;color:{px_col};font-family:monospace;"
            f"font-weight:700;'>{px_sign}{s['price_change']:.1f}%</span>"
            f"</div>"
            f"<div style='font-size:0.65rem;color:#E8E8F0;font-family:monospace;"
            f"margin-top:4px;'>${s['close']}</div>"
            f"</div>"
        )
        with col_w:
            st.markdown(card_html, unsafe_allow_html=True)
            if st.button(f"分析 {t}", key=f"sel_{t}", use_container_width=True):
                st.session_state.active_ticker = t
                st.rerun()

    # Compact signal comparison table
    with st.expander("📊 信號對比表 — 全部股票", expanded=False):
        rows = []
        for t in tickers_list:
            if t not in all_signals:
                rows.append({'股票': t, '收盤': 'N/A', '漲跌%': 'N/A', '信號': 'N/A',
                             '信號分': 'N/A', '量比': 'N/A', '11日': 'N/A',
                             '14日': 'N/A', '分銷': 'N/A', '階段': 'N/A', 'ATR': 'N/A'})
                continue
            s = all_signals[t]
            act_zh2, _, _ = ACTION_ICON.get(s['action_en'], ('—', '#888899', '—'))
            rows.append({
                '股票':  t,
                '收盤':  f"${s['close']}",
                '漲跌%': f"{'+' if s['price_change']>0 else ''}{s['price_change']:.2f}%",
                '信號':  act_zh2,
                '信號分': f"{s['score']:+.1f}",
                '量比':  f"{s['vol_ratio']:.2f}x",
                '11日':  '⚠️' if s['day11_count'] >= 1 else '—',
                '14日':  '⚡' if s['day14_count'] >= 1 else '—',
                '分銷':  '🔴' if s['distribution_warning'] else '—',
                '階段':  PHASE_ZH_BRIEF.get(s['phase'], s['phase']),
                'ATR':   f"${s.get('atr', 0):.2f}",
            })
        overview_df = pd.DataFrame(rows)
        st.dataframe(overview_df, use_container_width=True, hide_index=True)

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TOP SIGNAL ROW  (active ticker)
# ─────────────────────────────────────────────

col1, col2, col3, col4, col5 = st.columns([2, 1.5, 1.5, 1.5, 1.5])

with col1:
    phase_css = {
        'ACCUMULATION': 'phase-acc', 'BREAKOUT': 'phase-bull',
        'MARKUP': 'phase-bull', 'DISTRIBUTION': 'phase-dist',
        'MARKDOWN': 'phase-bear', 'NEUTRAL': 'phase-acc'
    }
    phase_zh = {
        'ACCUMULATION': '累積期', 'BREAKOUT': '突破期',
        'MARKUP': '主升期', 'DISTRIBUTION': '分銷期',
        'MARKDOWN': '下跌期', 'NEUTRAL': '中性'
    }
    color_class = sig['action_color']
    action_card_color = {'bull': 'bullish', 'bear': 'bearish', 'warn': 'warning', 'gold': 'neutral'}[color_class]

    # Pre-compute everything to avoid double-quotes inside f-string
    sig_phase      = sig['phase']
    phase_css_cls  = phase_css.get(sig_phase, 'phase-acc')
    phase_zh_label = phase_zh.get(sig_phase, sig_phase)
    sig_action     = sig['action']
    sig_conf       = sig['confidence']

    blocked_html = ""
    if sig.get('filter_blocked'):
        block_reason = sig.get('filter_block_reason', '信號被過濾器屏蔽')
        blocked_html = (
            f"<div class='filter-blocked' style='margin-top:6px;display:inline-block;'>"
            f"🚫 {block_reason}</div>"
        )

    signal_card_html = (
        f"<div class='signal-card {action_card_color}'>"
        f"<div class='signal-title'>當前信號 · CURRENT SIGNAL</div>"
        f"<div class='signal-value {color_class}'>{sig_action}</div>"
        f"<div style='margin-top:8px;'>"
        f"<span class='phase-badge {phase_css_cls}'>{phase_zh_label}</span>"
        f"</div>"
        f"{blocked_html}"
        f"<div class='signal-desc'>{ticker_loaded} · 信心度 {sig_conf}%</div>"
        f"</div>"
    )
    st.markdown(signal_card_html, unsafe_allow_html=True)

with col2:
    score_color = 'bull' if sig['score'] > 0 else 'bear' if sig['score'] < 0 else 'gold'
    st.markdown(f"""
    <div class='signal-card neutral'>
        <div class='signal-title'>利弗莫爾分數</div>
        <div class='signal-value {score_color}'>{sig['score']:+.1f}</div>
        <div class='signal-desc'>範圍 -5 至 +5</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    vol_color = 'bear' if sig['vol_ratio'] > vol_threshold else 'bull' if sig['vol_ratio'] < 0.8 else 'gold'
    st.markdown(f"""
    <div class='signal-card neutral'>
        <div class='signal-title'>成交量倍數</div>
        <div class='signal-value {vol_color}'>{sig['vol_ratio']}x</div>
        <div class='signal-desc'>相對20日均量</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    px_color = 'bull' if sig['price_change'] > 0 else 'bear'
    px_sign = "+" if sig['price_change'] > 0 else ""
    st.markdown(f"""
    <div class='signal-card neutral'>
        <div class='signal-title'>日內漲跌</div>
        <div class='signal-value {px_color}'>{px_sign}{sig['price_change']}%</div>
        <div class='signal-desc'>收盤 ${sig['close']}</div>
    </div>
    """, unsafe_allow_html=True)

with col5:
    d11_color = 'bear' if sig['day11_count'] >= 2 else 'warn' if sig['day11_count'] == 1 else 'gold'
    st.markdown(f"""
    <div class='signal-card neutral'>
        <div class='signal-title'>5日異常日</div>
        <div class='signal-value {d11_color}'>{sig['day11_count'] + sig['day12_count'] + sig['day14_count']}</div>
        <div class='signal-desc'>11日:{sig['day11_count']} 12日:{sig['day12_count']} 14日:{sig['day14_count']}</div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊  量價圖表",
    "⚡  交易計劃",
    "🔍  信號分析",
    "🌐  大盤過濾器",
    "📚  利弗莫爾法則"
])

# ── TAB 1: Chart ─────────────────────────────
with tab1:
    fig = build_livermore_chart(df, ticker_loaded)
    st.plotly_chart(fig, use_container_width=True)

    # Pattern legend
    st.markdown("""
    <div style='display:flex;gap:16px;flex-wrap:wrap;padding:12px;
                background:#111118;border-radius:6px;border:1px solid #2A2A3A;'>
        <span style='font-family:Share Tech Mono,monospace;font-size:0.7rem;color:#888899;'>
            圖例：
        </span>
        <span style='font-size:0.72rem;color:#FFB347;'>⚠11 = 第11日異常（量增價跌）</span>
        <span style='font-size:0.72rem;color:#FF4444;'>⚡14 = 第14日崩潰（極量暴跌）</span>
        <span style='font-size:0.72rem;color:#00CC88;'>🚀 = 有效突破</span>
        <span style='font-size:0.72rem;color:#D4AF37;'>金線 = 20日均量</span>
    </div>
    """, unsafe_allow_html=True)


# ── TAB 2: Trade Plan ────────────────────────
with tab2:
    if trade_plan:
        action_zh  = {"LONG": "做多", "SHORT": "放空"}.get(sig['action_en'], "")
        plan_color = 'bullish' if sig['action_en'] == 'LONG' else 'bearish'
        plan_val_color = 'bull' if sig['action_en'] == 'LONG' else 'bear'
        sig_action_en  = sig['action_en']
        sig_conf       = sig['confidence']

        st.markdown(
            f"<div class='signal-card {plan_color}'>"
            f"<div class='signal-title'>利弗莫爾交易計劃 · {ticker_loaded}</div>"
            f"<div class='signal-value {plan_val_color}'>{action_zh} ({sig_action_en})</div>"
            f"<div class='signal-desc'>信心度 {sig_conf}% · ATR: ${trade_plan['atr']}</div>"
            f"</div>",
            unsafe_allow_html=True
        )

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"""
            <div class='signal-card neutral'>
                <div class='signal-title'>進場點</div>
                <div class='signal-value gold'>${trade_plan['entry']}</div>
                <div class='signal-desc'>市價或突破確認後進場</div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class='signal-card bearish'>
                <div class='signal-title'>止損點</div>
                <div class='signal-value bear'>${trade_plan['stop']}</div>
                <div class='signal-desc'>風險 ${trade_plan['risk']} · 2× ATR</div>
            </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class='signal-card bullish'>
                <div class='signal-title'>目標一 / 目標二</div>
                <div class='signal-value bull'>${trade_plan['target1']}</div>
                <div class='signal-desc'>T2: ${trade_plan['target2']} · 風報比 {trade_plan['rr']}:1</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

        # Support / Resistance
        sr_c1, sr_c2 = st.columns(2)
        with sr_c1:
            st.markdown(f"""
            <div class='alert-box green'>
                <div class='alert-title' style='color:#00CC88;'>📗 支撐位 (20日低點)</div>
                <div style='font-family:Bebas Neue,sans-serif;font-size:1.8rem;color:#00CC88;'>
                    ${sig['support']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with sr_c2:
            st.markdown(f"""
            <div class='alert-box'>
                <div class='alert-title' style='color:#FF4444;'>📕 阻力位 (20日高點)</div>
                <div style='font-family:Bebas Neue,sans-serif;font-size:1.8rem;color:#FF4444;'>
                    ${sig['resistance']}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Livermore rule reminder
        st.markdown("""
        <div class='alert-box amber' style='margin-top:16px;'>
            <div class='alert-title' style='color:#FFB347;'>⚖️ 利弗莫爾風控原則</div>
            <div style='font-size:0.78rem;color:#E8E8F0;line-height:1.8;margin-top:6px;'>
                1. 市場必須先<b>向你證明</b>方向，才能進場。<br>
                2. 止損是神聖的——永遠不要移動止損<b>對抗你</b>的倉位。<br>
                3. 讓利潤奔跑，在<b>強勢中分批出場</b>，而不是在弱勢中逃跑。<br>
                4. 當成交量無法支撐價格行動時，<b>趨勢正在死亡</b>。
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown("""
        <div class='alert-box amber'>
            <div class='alert-title' style='color:#FFB347;'>⏳ 等待明確信號</div>
            <div style='font-size:0.8rem;color:#E8E8F0;margin-top:4px;'>
                當前市場處於中性或觀察階段。利弗莫爾教導我們：<br>
                「不做任何事也是一個決定，通常是最好的決定。」
            </div>
        </div>
        """, unsafe_allow_html=True)


# ── TAB 3: Signal Analysis ───────────────────
with tab3:
    st.markdown("### 近期量價背離偵測")

    # Last 20 days signal table
    recent = df.tail(20)[['Close', 'Volume', 'vol_ratio', 'price_change',
                            'day11_pattern', 'day12_pattern', 'day14_pattern',
                            'breakout', 'distribution_warning', 'signal_score', 'phase']].copy()

    recent['日期'] = recent.index.strftime('%m/%d')
    recent['收盤'] = recent['Close'].round(2)
    recent['量比'] = recent['vol_ratio'].round(2)
    recent['漲跌%'] = (recent['price_change'] * 100).round(2)
    recent['第11日'] = recent['day11_pattern'].apply(lambda x: '⚠️ 是' if x else '—')
    recent['第12日'] = recent['day12_pattern'].apply(lambda x: '📉 是' if x else '—')
    recent['第14日'] = recent['day14_pattern'].apply(lambda x: '⚡ 是' if x else '—')
    recent['突破'] = recent['breakout'].apply(lambda x: '🚀 是' if x else '—')
    recent['分銷'] = recent['distribution_warning'].apply(lambda x: '🔴 是' if x else '—')
    recent['信號分'] = recent['signal_score'].round(1)

    phase_zh2 = {
        'ACCUMULATION': '累積', 'BREAKOUT': '突破',
        'MARKUP': '主升', 'DISTRIBUTION': '分銷',
        'MARKDOWN': '下跌', 'NEUTRAL': '中性'
    }
    recent['階段'] = recent['phase'].map(phase_zh2)

    display_cols = ['日期', '收盤', '量比', '漲跌%', '第11日', '第12日', '第14日', '突破', '分銷', '信號分', '階段']
    st.dataframe(
        recent[display_cols].tail(15),
        use_container_width=True,
        hide_index=True,
        column_config={
            '信號分': st.column_config.NumberColumn(format="%.1f"),
            '漲跌%': st.column_config.NumberColumn(format="%.2f%%"),
            '量比': st.column_config.NumberColumn(format="%.2fx"),
        }
    )

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    # Phase distribution
    st.markdown("### 市場階段分佈")
    phase_counts = df['phase'].value_counts()
    phase_fig = go.Figure(go.Bar(
        x=[phase_zh2.get(p, p) for p in phase_counts.index],
        y=phase_counts.values,
        marker_color=['#00CC88', '#D4AF37', '#D4AF37', '#FFB347', '#FF4444', '#888899'][:len(phase_counts)],
        text=phase_counts.values,
        textposition='outside',
        textfont=dict(color='#E8E8F0'),
    ))
    phase_fig.update_layout(
        paper_bgcolor='#0A0A0F',
        plot_bgcolor='#111118',
        font=dict(family='Share Tech Mono', color='#888899'),
        height=300,
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
    )
    st.plotly_chart(phase_fig, use_container_width=True)


# ── TAB 4: Market Filter ─────────────────────
with tab4:
    st.markdown("### 🌐 QQQ / SPY 大盤趨勢過濾器")

    if filter_mode == 'off':
        st.markdown("""
        <div class='alert-box amber'>
            <div class='alert-title' style='color:#FFB347;'>🔕 過濾器已關閉</div>
            <div style='font-size:0.8rem;color:#E8E8F0;margin-top:4px;'>
                請在左側側欄選擇過濾模式以啟用大盤方向過濾。
            </div>
        </div>
        """, unsafe_allow_html=True)
    elif mf['status'] == 'UNAVAILABLE':
        st.markdown("""
        <div class='alert-box amber'>
            <div class='alert-title' style='color:#FFB347;'>⚠️ 無法載入 ETF 數據</div>
            <div style='font-size:0.8rem;color:#E8E8F0;margin-top:4px;'>
                QQQ / SPY 數據暫時無法下載。請稍後再試或確認網絡連接。
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Filter status cards
        mf_cols = st.columns(4)
        etf_items = [
            ('QQQ', mf['qqq_trend'], mf['qqq_price'], mf['qqq_ema20'], mf['qqq_ema50'], mf['qqq_mom']),
            ('SPY', mf['spy_trend'], mf['spy_price'], mf['spy_ema20'], mf['spy_ema50'], mf['spy_mom']),
        ]
        with mf_cols[0]:
            trend_col = '#00CC88' if mf['trend'] == 'BULL' else '#FF4444' if mf['trend'] == 'BEAR' else '#FFB347'
            trend_icon2 = {'BULL': '📈', 'BEAR': '📉', 'MIXED': '⚖️'}[mf['trend']]
            st.markdown(f"""
            <div class='signal-card {"bullish" if mf["trend"]=="BULL" else "bearish" if mf["trend"]=="BEAR" else "warning"}'>
                <div class='signal-title'>大盤環境</div>
                <div class='signal-value {"bull" if mf["trend"]=="BULL" else "bear" if mf["trend"]=="BEAR" else "warn"}'>
                    {trend_icon2} {mf['label']}
                </div>
                <div class='signal-desc'>{mf['label_en']} · {filter_label}</div>
            </div>
            """, unsafe_allow_html=True)

        with mf_cols[1]:
            al_col = 'bull' if mf['allow_long'] else 'bear'
            st.markdown(f"""
            <div class='signal-card {"bullish" if mf["allow_long"] else "bearish"}'>
                <div class='signal-title'>做多許可</div>
                <div class='signal-value {al_col}'>{"✅ 允許" if mf["allow_long"] else "🚫 屏蔽"}</div>
                <div class='signal-desc'>LONG {"ALLOWED" if mf["allow_long"] else "BLOCKED"}</div>
            </div>
            """, unsafe_allow_html=True)

        with mf_cols[2]:
            as_col = 'bear' if mf['allow_short'] else 'bull'
            st.markdown(f"""
            <div class='signal-card {"bearish" if mf["allow_short"] else "bullish"}'>
                <div class='signal-title'>放空許可</div>
                <div class='signal-value {as_col}'>{"✅ 允許" if mf["allow_short"] else "🚫 屏蔽"}</div>
                <div class='signal-desc'>SHORT {"ALLOWED" if mf["allow_short"] else "BLOCKED"}</div>
            </div>
            """, unsafe_allow_html=True)

        with mf_cols[3]:
            blocked_now = sig.get('filter_blocked', False)
            st.markdown(f"""
            <div class='signal-card {"warning" if blocked_now else "neutral"}'>
                <div class='signal-title'>本次信號狀態</div>
                <div class='signal-value {"warn" if blocked_now else "gold"}'>
                    {"🚫 已屏蔽" if blocked_now else "✅ 通過"}
                </div>
                <div class='signal-desc'>{sig.get("filter_block_reason","") or "信號未被過濾"}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

        # ETF detail row
        ec1, ec2 = st.columns(2)
        for col_w, (sym, trend, price, e20, e50, mom) in zip([ec1, ec2], etf_items):
            if price is None:
                continue
            t_col = '#00CC88' if trend == 'BULL' else '#FF4444'
            ema_diff_pct = (e20 - e50) / e50 * 100 if e50 else 0
            with col_w:
                st.markdown(f"""
                <div class='signal-card {"bullish" if trend=="BULL" else "bearish"}'>
                    <div class='signal-title'>{sym} 大盤指數趨勢</div>
                    <div style='display:flex;justify-content:space-between;align-items:center;'>
                        <div class='signal-value {"bull" if trend=="BULL" else "bear"}'>{trend}</div>
                        <div style='text-align:right;'>
                            <div style='font-family:Bebas Neue,sans-serif;font-size:1.6rem;color:{t_col};'>${price:.2f}</div>
                        </div>
                    </div>
                    <div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-top:10px;'>
                        <div style='background:#0A0A0F;padding:8px;border-radius:5px;border:1px solid #2A2A3A;'>
                            <div style='font-family:Share Tech Mono,monospace;font-size:0.55rem;color:#888899;'>EMA{ema_fast}</div>
                            <div style='font-family:monospace;font-weight:700;color:#E8E8F0;font-size:0.85rem;'>${e20:.2f}</div>
                        </div>
                        <div style='background:#0A0A0F;padding:8px;border-radius:5px;border:1px solid #2A2A3A;'>
                            <div style='font-family:Share Tech Mono,monospace;font-size:0.55rem;color:#888899;'>EMA{ema_slow}</div>
                            <div style='font-family:monospace;font-weight:700;color:#E8E8F0;font-size:0.85rem;'>${e50:.2f}</div>
                        </div>
                        <div style='background:#0A0A0F;padding:8px;border-radius:5px;border:1px solid #2A2A3A;'>
                            <div style='font-family:Share Tech Mono,monospace;font-size:0.55rem;color:#888899;'>20日動量</div>
                            <div style='font-family:monospace;font-weight:700;font-size:0.85rem;
                                        color:{"#00CC88" if (mom or 0)>0 else "#FF4444"};'>
                                {(mom or 0):+.2f}%
                            </div>
                        </div>
                    </div>
                    <div style='margin-top:8px;font-size:0.72rem;color:#888899;'>
                        EMA差距：<span style='color:{t_col};font-weight:700;'>{ema_diff_pct:+.2f}%</span>
                        &nbsp;·&nbsp; {"EMA{} 在 EMA{} 之上 → 牛市".format(ema_fast, ema_slow) if trend=="BULL" else "EMA{} 在 EMA{} 之下 → 熊市".format(ema_fast, ema_slow)}
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

        # QQQ/SPY chart
        if etf_data:
            filter_fig = build_market_filter_chart(etf_data, period, ema_fast, ema_slow)
            st.plotly_chart(filter_fig, use_container_width=True)

        # Filter mode explanation
        filter_explanations = {
            'strict': {
                'title': '嚴格模式 · STRICT',
                'color': '#00CC88',
                'rules': [
                    ('📈 牛市（QQQ+SPY EMA20>EMA50）', '✅ 只允許做多信號，放空信號全部屏蔽'),
                    ('📉 熊市（QQQ+SPY EMA20<EMA50）', '✅ 只允許放空信號，做多信號全部屏蔽'),
                    ('⚖️ 混合（方向不一致）', '🚫 做多和放空均屏蔽，等待方向明確'),
                ],
                'note': '回測效果：勝率 42.9% → 75%，盈利因子 1.01 → 15.07，累積 +0.14% → +14.21%',
            },
            'moderate': {
                'title': '溫和模式 · MODERATE',
                'color': '#D4AF37',
                'rules': [
                    ('📈 大盤非熊市（至少1個ETF牛市）', '✅ 允許做多信號'),
                    ('📉 大盤非牛市（至少1個ETF熊市）', '✅ 允許放空信號'),
                    ('⚖️ 同方向時更靈活', '✅ 混合期仍可部分交易'),
                ],
                'note': '比嚴格模式保留更多交易機會，適合震盪市場或趨勢轉換期。',
            },
            'momentum': {
                'title': '動量模式 · MOMENTUM',
                'color': '#FFB347',
                'rules': [
                    ('QQQ 或 SPY 20日漲幅 > +3%', '🚫 禁止放空（強勢市場不對抗）'),
                    ('QQQ 和 SPY 20日均跌 > -3%', '🚫 禁止做多（弱勢市場不接飛刀）'),
                    ('動量在 -3% 至 +3% 之間', '✅ 做多放空均允許'),
                ],
                'note': '保留最多交易次數，適合希望靈活交易但仍要過濾極端行情的使用者。',
            },
        }
        if filter_mode in filter_explanations:
            ex = filter_explanations[filter_mode]
            ex_color = ex['color']
            ex_title = ex['title']
            ex_note  = ex['note']
            # Build rules HTML separately — no nested expressions
            rules_html = ""
            for r in ex['rules']:
                rules_html += (
                    "<div style='display:flex;gap:12px;margin-bottom:10px;padding:10px;"
                    "background:#0A0A0F;border-radius:6px;border:1px solid #2A2A3A;'>"
                    f"<div style='font-size:0.78rem;color:#E8E8F0;flex:1;'>{r[0]}</div>"
                    f"<div style='font-size:0.75rem;color:#00CC88;flex:1;text-align:right;'>{r[1]}</div>"
                    "</div>"
                )
            # rgba background from hex
            hx = ex_color.lstrip('#')
            r_val, g_val, b_val = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
            note_bg = f"rgba({r_val},{g_val},{b_val},0.08)"
            # Assemble full HTML string before passing to markdown
            full_html = (
                f"<div style='padding:18px;background:#111118;border:1px solid #2A2A3A;"
                f"border-radius:8px;border-left:4px solid {ex_color};'>"
                f"<div style='font-family:Bebas Neue,sans-serif;font-size:1.1rem;"
                f"color:{ex_color};letter-spacing:0.1em;margin-bottom:14px;'>"
                f"{ex_title} — 過濾邏輯詳解</div>"
                f"{rules_html}"
                f"<div style='margin-top:12px;padding:10px 12px;background:{note_bg};"
                f"border-radius:5px;font-size:0.73rem;color:#E8E8F0;'>📊 {ex_note}</div>"
                f"</div>"
            )
            st.markdown(full_html, unsafe_allow_html=True)

# ── TAB 5: Livermore Rules ───────────────────
with tab5:
    st.markdown("### 利弗莫爾八大市場法則")

    rules = [
        ("市場以行為說話", "不在乎人們說什麼。觀察價格和成交量做了什麼。當行為改變時，趨勢正在準備改變。"),
        ("每一次大動作都從安靜的累積開始", "專業人士緩慢、悄無聲息且耐心買入。這是「裝載階段」——大眾從未察覺。"),
        ("突破不是開始——它是確認", "當股票伴隨著強勁成交量衝出區間時，那是動作的證明。在市場證明自己時進場，而不是之前。"),
        ("強勢必須接續強勢", "突破後的下一次回調才是真正的考驗。如果價格守住且成交量控制得宜，趨勢就是健康的。"),
        ("最快的獲利發生在趨勢中段", "早期階段緩慢。晚期階段危險。中期階段是賺錢的地方。這就是「阻力最小的線」。"),
        ("分銷對業餘人士是隱形的", "價格仍在上漲…但成交量變得不穩定。上漲乏力。下跌加劇。專業人士在強勢中賣出。"),
        ("在下跌趨勢開始前，市場會設下最後陷阱", "伴隨著疲弱成交量的弱勢反彈。看起來像是復甦——但並非如此。這是準備放空的時刻。"),
        ("下跌趨勢是上漲趨勢的鏡像", "更高的低點→更低的高點。下跌時成交量沉重，上漲時成交量疲弱。相同的邏輯——反轉。"),
    ]

    for i, (title, desc) in enumerate(rules, 1):
        st.markdown(f"""
        <div class='rule-item'>
            <div class='rule-num'>{i:02d}</div>
            <div>
                <div style='font-family:Share Tech Mono,monospace;font-size:0.78rem;
                            color:#D4AF37;margin-bottom:4px;letter-spacing:0.05em;'>
                    {title}
                </div>
                <div class='rule-text'>{desc}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div style='padding:20px;background:#111118;border:1px solid #2A2A3A;
                border-radius:8px;border-left:4px solid #D4AF37;'>
        <div style='font-family:Bebas Neue,sans-serif;font-size:1.2rem;
                    color:#D4AF37;letter-spacing:0.1em;margin-bottom:12px;'>
            利弗莫爾核心量價背離規則
        </div>
        <div style='display:grid;grid-template-columns:1fr 1fr;gap:12px;'>
            <div style='background:#0A0A0F;padding:14px;border-radius:6px;border:1px solid #2A2A3A;'>
                <div style='color:#00CC88;font-family:Share Tech Mono,monospace;
                            font-size:0.7rem;margin-bottom:6px;'>健康趨勢</div>
                <div style='font-size:0.75rem;color:#E8E8F0;line-height:1.8;'>
                    ✅ 上漲時：量增價升<br>
                    ✅ 下跌時：量縮價跌（正常回調）
                </div>
            </div>
            <div style='background:#0A0A0F;padding:14px;border-radius:6px;border:1px solid #2A2A3A;'>
                <div style='color:#FFB347;font-family:Share Tech Mono,monospace;
                            font-size:0.7rem;margin-bottom:6px;'>分銷警告</div>
                <div style='font-size:0.75rem;color:#E8E8F0;line-height:1.8;'>
                    ⚠️ 上漲時：量縮價升（買盤疲弱）<br>
                    ⚠️ 下跌時：量增價跌（賣壓沉重）
                </div>
            </div>
            <div style='background:#0A0A0F;padding:14px;border-radius:6px;
                        border:1px solid #2A2A3A;grid-column:1/-1;'>
                <div style='color:#FF4444;font-family:Share Tech Mono,monospace;
                            font-size:0.7rem;margin-bottom:6px;'>放空觸發條件（第14日）</div>
                <div style='font-size:0.75rem;color:#E8E8F0;line-height:1.8;'>
                    🔴 連續放量但價格無法創新高<br>
                    🔴 大量出現時價格反而急跌（跌幅 > 2%）<br>
                    🔴 前述配合2個以上「第11日」異常 → 確認放空信號
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("""
<div style='text-align:center;padding:24px;margin-top:32px;
            border-top:1px solid #2A2A3A;'>
    <div style='font-family:Bebas Neue,sans-serif;font-size:1rem;
                color:#D4AF37;letter-spacing:0.2em;opacity:0.5;'>
        利弗莫爾量價系統 · LIVERMORE SPECULATIVE CHART SYSTEM
    </div>
    <div style='font-family:Share Tech Mono,monospace;font-size:0.6rem;
                color:#555566;letter-spacing:0.15em;margin-top:4px;'>
        ⚠️ 本工具僅供教育及研究用途，不構成投資建議。交易有風險，入市需謹慎。
    </div>
</div>
""", unsafe_allow_html=True)
