import yfinance as yf
import pandas as pd


def get_price_data(symbol, period="2Y"):
    try:
        df = yf.download(
            symbol,
            period=period,
            auto_adjust=True,
            progress=False
        )

        if df is None or df.empty:
            return None

        df = df.copy()

        # Handle Yahoo Finance MultiIndex columns
        if isinstance(df.columns, pd.MultiIndex):

            required = {"Open", "High", "Low", "Close"}

            for level in range(df.columns.nlevels):
                labels = df.columns.get_level_values(level)

                if required.issubset(set(labels)):
                    df.columns = labels
                    break

        # Remove duplicate columns
        df = df.loc[:, ~df.columns.duplicated()]

        # Validate required price columns
        required = ["Open", "High", "Low", "Close"]

        if not all(col in df.columns for col in required):
            return None

        # Convert price columns to numeric Series
        for col in required:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

        df = df.dropna(subset=required)
        df = df.sort_index()

        if df.empty:
            return None

        return df

    except Exception as e:
        print(f"Price data error for {symbol}: {e}")
        return None


def get_fundamental_info(symbol):
    try:
        return yf.Ticker(symbol).info
    except Exception as e:
        print(f"Fundamental data error: {e}")
        return {}
