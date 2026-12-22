
import os
import sys
from pathlib import Path

import certifi
from dotenv import load_dotenv


# --------------------------------------------------
# 1. Configure SSL certificates for Windows
# --------------------------------------------------

if sys.platform == "win32":
    os.environ.setdefault("SSL_CERT_FILE", certifi.where())

print("SSL certificate bundle:", os.environ.get("SSL_CERT_FILE"))


# Import Neo4j after configuring SSL
from neo4j import GraphDatabase


# --------------------------------------------------
# 2. Load environment configuration
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
ENV_FILE = PROJECT_DIR / ".env"

load_dotenv(ENV_FILE, override=True)

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")


# --------------------------------------------------
# 3. Validate configuration
# --------------------------------------------------

def validate_configuration():

    missing_variables = []

    if not NEO4J_URI:
        missing_variables.append("NEO4J_URI")

    if not NEO4J_USERNAME:
        missing_variables.append("NEO4J_USERNAME")

    if not NEO4J_PASSWORD:
        missing_variables.append("NEO4J_PASSWORD")

    if missing_variables:
        raise ValueError(
            "Missing environment variables: "
            + ", ".join(missing_variables)
        )

    print("Neo4j configuration loaded successfully.")


# --------------------------------------------------
# 4. Create Neo4j connection
# --------------------------------------------------

def create_connection():

    validate_configuration()

    driver = GraphDatabase.driver(
        NEO4J_URI,
        auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
    )

    return driver


# --------------------------------------------------
# 5. Verify database connectivity
# --------------------------------------------------

def verify_connection(driver):

    print("\nVerifying Neo4j AuraDB connection...")

    try:

        driver.verify_connectivity()

        print("Connection established successfully!")

        return True

    except Exception as error:

        print("\nNeo4j connection failed.")
        print("Error type:", type(error).__name__)
        print("Error:", error)

        return False


# --------------------------------------------------
# 6. Execute test query
# --------------------------------------------------

def run_test_query(driver):

    print("\nExecuting test query...")

    query = """
    RETURN
        'Neo4j AuraDB Connected' AS message,
        1 AS test_result,
        datetime() AS server_time
    """

    try:

        with driver.session(database=NEO4J_DATABASE) as session:

            result = session.run(query)
            record = result.single()

            if record:

                print("\nTest Query Result")
                print("-" * 45)

                print("Message     :", record["message"])
                print("Test Result :", record["test_result"])
                print("Server Time :", record["server_time"])

                print("-" * 45)

                return True

        return False

    except Exception as error:

        print("\nTest query execution failed.")
        print("Error type:", type(error).__name__)
        print("Error:", error)

        return False


# --------------------------------------------------
# 7. Main application
# --------------------------------------------------

def main():

    driver = None

    try:

        print("=" * 50)
        print("TAMIL NADU KNOWLEDGE GRAPH")
        print("NEO4J AURADB CONNECTION TEST")
        print("=" * 50)

        driver = create_connection()

        connection_status = verify_connection(driver)

        if not connection_status:
            return

        query_status = run_test_query(driver)

        if query_status:

            print("\nNeo4j AuraDB integration is ready!")

        else:

            print(
                "\nDatabase connection succeeded, "
                "but the test query failed."
            )

    except Exception as error:

        print("\nApplication error:", error)

    finally:

        if driver is not None:

            driver.close()

            print("\nNeo4j connection closed.")


if __name__ == "__main__":
    main()
