"""Streamlit UI for Trading Floor Agent."""

import streamlit as st
import pandas as pd
import plotly.express as px
from trading_floor_agent.models.account import Account
from trading_floor_agent.utils.database import read_log
from trading_floor_agent.trading_floor import names, lastnames, short_model_names
import threading
import asyncio
from trading_floor_agent.trading_floor import run_every_n_minutes
from trading_floor_agent.utils.strategies import reset_traders
import time

# Page config
st.set_page_config(
    page_title="Trading Floor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize session state
if "trading_running" not in st.session_state:
    st.session_state.trading_running = False
if "trading_thread" not in st.session_state:
    st.session_state.trading_thread = None


def get_trader_data(name: str):
    """Get trader account data."""
    account = Account.get(name)
    return account


def get_portfolio_value_chart(account: Account):
    """Create portfolio value chart."""
    if not account.portfolio_value_time_series:
        return None
    df = pd.DataFrame(account.portfolio_value_time_series, columns=["datetime", "value"])
    df["datetime"] = pd.to_datetime(df["datetime"])
    fig = px.line(df, x="datetime", y="value", title="Portfolio Value Over Time")
    fig.update_layout(
        height=300,
        margin=dict(l=40, r=20, t=40, b=40),
        xaxis_title="Date",
        yaxis_title="Value ($)",
    )
    return fig


def get_holdings_df(account: Account) -> pd.DataFrame:
    """Convert holdings to DataFrame."""
    holdings = account.get_holdings()
    if not holdings:
        return pd.DataFrame(columns=["Symbol", "Quantity"])
    df = pd.DataFrame(
        [{"Symbol": symbol, "Quantity": quantity} for symbol, quantity in holdings.items()]
    )
    return df


def get_transactions_df(account: Account) -> pd.DataFrame:
    """Convert transactions to DataFrame."""
    transactions = account.list_transactions()
    if not transactions:
        return pd.DataFrame(columns=["Timestamp", "Symbol", "Quantity", "Price", "Rationale"])
    return pd.DataFrame(transactions)


def get_logs_html(name: str, last_n: int = 13) -> str:
    """Get logs as HTML."""
    logs = read_log(name, last_n=last_n)
    html = '<div style="height:250px; overflow-y:auto; font-family: monospace; font-size: 12px;">'
    color_map = {
        "trace": "#87CEEB",
        "agent": "#00dddd",
        "function": "#00dd00",
        "generation": "#dddd00",
        "response": "#aa00dd",
        "account": "#dd0000",
    }
    for log in logs:
        timestamp, log_type, message = log
        color = color_map.get(log_type, "#ffffff")
        html += f'<div style="color:{color}">{timestamp} : [{log_type}] {message}</div>'
    html += "</div>"
    return html


def start_trading():
    """Start trading floor in background thread."""
    if not st.session_state.trading_running:
        st.session_state.trading_running = True

        def run_trading():
            asyncio.run(run_every_n_minutes())

        thread = threading.Thread(target=run_trading, daemon=True)
        thread.start()
        st.session_state.trading_thread = thread


def stop_trading():
    """Stop trading floor."""
    st.session_state.trading_running = False


# Sidebar
with st.sidebar:
    st.title("Trading Floor Control")
    st.markdown("---")

    if st.button("Reset All Traders", type="secondary"):
        reset_traders()
        st.success("All traders reset!")
        st.rerun()

    st.markdown("---")
    st.markdown("### Trading Status")
    if st.session_state.trading_running:
        st.error("🟢 Trading Active")
        if st.button("Stop Trading"):
            stop_trading()
            st.rerun()
    else:
        st.info("⚪ Trading Inactive")
        if st.button("Start Trading"):
            start_trading()
            st.rerun()

    st.markdown("---")
    st.markdown("### Configuration")
    st.info(
        """
        **Traders:**
        - Warren (Patience) - Value Investor
        - George (Bold) - Macro Trader
        - Ray (Systematic) - Risk Parity
        - Cathie (Crypto) - Innovation Focus
        """
    )


# Main content
st.title("📈 Trading Floor Dashboard")
st.markdown("Autonomous trading floor with 4 agents making trades powered by 6 MCP servers")

# Create columns for each trader
cols = st.columns(4)

for idx, (name, lastname, model_name) in enumerate(zip(names, lastnames, short_model_names)):
    with cols[idx]:
        st.markdown(f"### {name} {lastname}")
        st.caption(f"Model: {model_name}")

        # Get account data
        account = get_trader_data(name)

        # Portfolio value
        portfolio_value = account.calculate_portfolio_value() or 0.0
        pnl = account.calculate_profit_loss(portfolio_value) or 0.0
        pnl_color = "green" if pnl >= 0 else "red"
        pnl_emoji = "⬆" if pnl >= 0 else "⬇"

        st.metric(
            "Portfolio Value",
            f"${portfolio_value:,.0f}",
            delta=f"{pnl_emoji} ${pnl:,.0f}",
            delta_color="normal" if pnl >= 0 else "inverse",
        )

        # Strategy
        with st.expander("Strategy"):
            strategy = account.get_strategy()
            st.text(strategy[:200] + "..." if len(strategy) > 200 else strategy)

        # Holdings
        holdings_df = get_holdings_df(account)
        if not holdings_df.empty:
            st.markdown("**Holdings:**")
            st.dataframe(holdings_df, use_container_width=True, hide_index=True)
        else:
            st.info("No holdings")

        # Recent transactions
        transactions_df = get_transactions_df(account)
        if not transactions_df.empty:
            with st.expander("Recent Transactions"):
                st.dataframe(
                    transactions_df.tail(5), use_container_width=True, hide_index=True
                )
        else:
            st.info("No transactions yet")

        # Portfolio chart
        chart = get_portfolio_value_chart(account)
        if chart:
            st.plotly_chart(chart, use_container_width=True)

        # Logs
        with st.expander("Activity Logs"):
            logs_html = get_logs_html(name)
            st.markdown(logs_html, unsafe_allow_html=True)

# Auto-refresh
if st.session_state.trading_running:
    time.sleep(2)
    st.rerun()
