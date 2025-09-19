import mysql.connector
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from dotenv import load_dotenv
import os
import time

# Load environment variables from .env file
load_dotenv()

# MySQL Configuration
MYSQL_HOST = os.getenv('MYSQL_HOST', '127.0.0.1')
MYSQL_USER = os.getenv('MYSQL_USER', 'myuser')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'mypassword')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'myapp_db')

# Elasticsearch Configuration
ES_HOST = os.getenv('ES_HOST', 'http://127.0.0.1:9200')
ES_INDEX_NAME = os.getenv('ES_INDEX_NAME', 'products')

def get_mysql_data():
    """Connects to MySQL and fetches product data."""
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        cursor = conn.cursor(dictionary=True) # Return rows as dictionaries
        cursor.execute("SELECT id, name, description, price FROM products")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        print(f"Fetched {len(data)} records from MySQL.")
        return data
    except mysql.connector.Error as err:
        print(f"Error connecting to MySQL or fetching data: {err}")
        return []

def format_for_elasticsearch(data):
    """Formats MySQL data into Elasticsearch bulk API format."""
    actions = []
    for item in data:
        action = {
            "_index": ES_INDEX_NAME,
            "_id": item['id'], # Use MySQL ID as Elasticsearch document ID
            "_source": item
        }
        actions.append(action)
    return actions

def index_data_to_elasticsearch(actions):
    """Indexes data into Elasticsearch using the bulk API."""
    if not actions:
        print("No data to index.")
        return

    es = Elasticsearch(ES_HOST)
    
    # Ensure the index exists, create if not
    if not es.indices.exists(index=ES_INDEX_NAME):
        print(f"Creating Elasticsearch index: {ES_INDEX_NAME}")
        es.indices.create(index=ES_INDEX_NAME, ignore=400)

    try:
        success, failed = bulk(es, actions, index=ES_INDEX_NAME, raise_on_error=True)
        print(f"Successfully indexed {success} documents. Failed to index {len(failed)} documents.")
        if failed:
            print("Failed documents:", failed)
    except Exception as e:
        print(f"Error during bulk indexing: {e}")

if __name__ == "__main__":
    print("Starting data synchronization...")
    
    # Give Elasticsearch a moment to fully start up if it's just been deployed
    print("Waiting for Elasticsearch to be ready...")
    es_client = Elasticsearch(ES_HOST)
    for _ in range(30): # Try for 30 seconds
        try:
            if es_client.ping():
                print("Elasticsearch is ready.")
                break
        except Exception:
            pass
        time.sleep(1)
    else:
        print("Elasticsearch not ready after timeout. Exiting.")
        exit(1)

    mysql_data = get_mysql_data()
    if mysql_data:
        es_actions = format_for_elasticsearch(mysql_data)
        index_data_to_elasticsearch(es_actions)
    print("Data synchronization complete.")