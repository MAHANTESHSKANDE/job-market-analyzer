from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import redis
import os
load_dotenv()
print("=" * 50)
print("JOB MARKET ANALYZER - CONNECTION TEST")
print("=" * 50)
# Main PostgreSQL database
try:
    engine = create_engine(os.environ["DATABASE_URL"])
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        )
        print("PostgreSQL: CONNECTED")
        print("Database:", result.scalar())
except Exception as error:
    print("PostgreSQL: FAILED")
    print("Error type:", type(error).__name__)
# Testing database
try:
    test_engine = create_engine(
        os.environ["DATABASE_TEST_URL"]
    )
    with test_engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        )
        print("Test Database: CONNECTED")
        print("Database:", result.scalar())
except Exception as error:
    print("Test Database: FAILED")
    print("Error type:", type(error).__name__)
# Redis connection
try:
    client = redis.from_url(
        os.environ["REDIS_URL"],
        socket_connect_timeout=5,
        socket_timeout=5
    )
    if client.ping():
        print("Redis: CONNECTED")
except Exception as error:
    print("Redis: FAILED")
    print("Error type:", type(error).__name__)
print("=" * 50)
