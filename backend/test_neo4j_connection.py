from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

uri = os.getenv("NEO4J_URI")
user = os.getenv("NEO4J_USER")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(uri, auth=(user, password))

def test_connection():
    with driver.session() as session:
        result = session.run("RETURN 'Neo4j Connected Successfully!' AS message")
        for record in result:
            print(record["message"])

if __name__ == "__main__":
    try:
        test_connection()
    except Exception as e:
        print("❌ Connection failed:", e)
    finally:
        driver.close()
