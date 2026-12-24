
from fastapi import FastAPI, HTTPException

from backend.app.api.trading_service import TradingService


app = FastAPI(
    title="Intelligent Adaptive Algorithmic Trading Engine",
    description=(
        "An AI-powered algorithmic trading "
        "and market intelligence platform."
    ),
    version="1.0.0"
)


@app.get("/")
def home():

    return {
        "message": "Intelligent Trading Engine is running!",
        "status": "active",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Trading Engine"
    }


@app.get("/api/v1/market/latest")
def get_latest_market_data():

    try:
        service = TradingService()

        data = service.load_market_data()

        latest = data.iloc[-1]

        return {
            "symbol": service.symbol,
            "timestamp": str(latest["Datetime"]),
            "open": float(latest["Open"]),
            "high": float(latest["High"]),
            "low": float(latest["Low"]),
            "close": float(latest["Close"]),
            "volume": float(latest["Volume"])
        }

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


@app.get("/api/v1/prediction/latest")
def get_latest_prediction():

    try:
        service = TradingService()

        return service.generate_latest_analysis()

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


@app.get("/api/v1/backtest")
def run_backtest():

    try:
        service = TradingService()

        return service.run_backtest()

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )
