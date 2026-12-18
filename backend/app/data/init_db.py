from backend.app.data.database import Base, engine
from backend.app.data.market_data_model import MarketData

def initialize_database():
    Base.metadata.create_all(bind=engine)

    print("Database initialized successfully!")
    print("Market data table created.")

if __name__ == "__main__":
    initialize_database()
    