
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


# Load project environment variables
PROJECT_DIR = Path(__file__).resolve().parent
ENV_FILE = PROJECT_DIR / ".env"

load_dotenv(ENV_FILE, override=True)


# Enable detailed Neo4j driver logging
logging.basicConfig(
    stream=sys.stdout,
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)


# Read credentials
URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")


def main():

    print("=" * 60)
    print("NEO4J AURADB CONNECTION DIAGNOSTIC")
    print("=" * 60)

    print("URI:", URI)
    print("USERNAME:", USERNAME)
    print("DATABASE:", DATABASE)
    print("PASSWORD loaded:", bool(PASSWORD))

    driver = None

    try:

        print("\nCreating Neo4j driver...")

        driver = GraphDatabase.driver(
            URI,
            auth=(USERNAME, PASSWORD)
        )

        print("\nVerifying connectivity...")

        driver.verify_connectivity()

        print("\nSUCCESS: Neo4j connection established!")

        with driver.session(database=DATABASE) as session:

            result = session.run(
                "RETURN 'AuraDB connection successful' AS message"
            )

            record = result.single()

            print("Query result:", record["message"])

    except Exception as error:

        print("\nCONNECTION FAILED")
        print("-" * 60)

        print("Error type:", type(error).__name__)
        print("Error message:", repr(error))
        print("Underlying cause:", repr(error.__cause__))

        print("-" * 60)

    finally:

        if driver is not None:

            driver.close()

            print("\nDriver closed.")


if __name__ == "__main__":
    main()
