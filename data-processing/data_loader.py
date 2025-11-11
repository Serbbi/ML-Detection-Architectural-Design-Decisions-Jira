import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import psycopg2
from psycopg2 import sql

def connect_to_mongo(repo_name):
    # Fetch MongoDB URI from the environment variable or use the default value
    mongo_uri = os.environ.get('MONGO_URI', 'mongodb://root:my-secret-pw@localhost:27017/')
    try:
        client = MongoClient(mongo_uri)
        client.admin.command('ismaster')  # Check if MongoDB is reachable
        print("Connected to MongoDB.")
        return client[repo_name]
    except ConnectionFailure as e:
        print(f"Failed to connect to MongoDB: {e}")

def connect_to_postgres():
    # Connects to the PostgreSQL database
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            dbname=os.environ.get('POSTGRES_DATABASE_DB'),
            user=os.environ.get('POSTGRES_DATABASE_USER'),
            password=os.environ.get('POSTGRES_DATABASE_PASSWORD'),
            host=os.environ.get('POSTGRES_HOST', 'localhost'),
            port=os.environ.get('POSTGRES_PORT', '5432')
        )
        print("Connected to PostgreSQL.")
        return conn
    except Exception as e:
        print(f"Failed to connect to PostgreSQL: {e}")
        return None

def sanitize_string(value):
    # Remove null characters from strings.
    if isinstance(value, str):
        return value.replace('\x00', '')
    return value

def migrate_issues_and_mining():
    repo_name = 'JiraRepos'
    # Transfer issues from MongoDB to PostgreSQL.
    mongo_db_jira_repos = connect_to_mongo(repo_name)
    repo_name = 'MiningDesignDecisions'
    mongo_db_mining = connect_to_mongo(repo_name)
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()

    # Create PostgreSQL table if not exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id TEXT PRIMARY KEY,
            key TEXT,
            summary TEXT,
            description TEXT,
            existence BOOLEAN,
            property BOOLEAN,
            executive BOOLEAN,
            has_ADD BOOLEAN
        )
    """)
    postgres_conn.commit()

    try:
        mining_design_decisions = mongo_db_mining['IssueLabels']
        # Loop through all collections in MongoDB
        for collection in mongo_db_jira_repos.list_collection_names():
            print(f"Processing collection: {collection}")
            issues = mongo_db_jira_repos[collection].find()
            for issue in issues:
                try:
                    # Flatten and sanitize MongoDB data
                    issue_id = f"{collection}-{issue['id']}"
                    key = sanitize_string(issue.get('key'))
                    fields = issue.get('fields', {})
                    summary = sanitize_string(fields.get('summary'))
                    description = sanitize_string(fields.get('description'))
                    label_data = mining_design_decisions.find_one({'_id': issue_id})
                    if not label_data:
                        raise ValueError(f"No label data found for issue {issue_id}")
                    
                    existence = label_data['existence']
                    property = label_data['property']
                    executive = label_data['executive']
                    has_ADD = existence or property or executive
                    print(f"Inserting issue: {issue_id}")

                    # Insert into PostgreSQL
                    cursor.execute(
                        """
                        INSERT INTO issues (id, key, summary, description, existence, property, executive, has_ADD)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (id) DO NOTHING
                        """,
                        [issue_id, key, summary, description, existence, property, executive, has_ADD]
                    )
                    postgres_conn.commit()  # Commit for every successful insert
                except Exception as issue_error:
                    print(f"Error inserting issue {issue_id}: {issue_error}")
                    postgres_conn.rollback()  # Rollback on error
    except Exception as e:
        print(f"Error while accessing MongoDB collections: {e}")
    finally:
        cursor.close()
        postgres_conn.close()

def migrate_tags():
    # Transfer tags from MongoDB to PostgreSQL.
    repo_name = 'MiningDesignDecisions'
    mongo_db = connect_to_mongo(repo_name)
    postgres_conn = connect_to_postgres()
    counter = 0
    tag_map = {}

    try:
        with postgres_conn.cursor() as cursor:
            # Create tables if not exists
            print("Creating tables and migrating data...")

            # Create tags table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tags (
                    id SERIAL PRIMARY KEY,
                    name TEXT UNIQUE
                )
            """)

            # Create issues_tags table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS issues_tags (
                    id SERIAL PRIMARY KEY,
                    issue_id TEXT REFERENCES issues(id) ON DELETE CASCADE,
                    tag_id INT REFERENCES tags(id) ON DELETE CASCADE,
                    UNIQUE (issue_id, tag_id)  
                )
            """)

            print("Tables created successfully.")

            # Fetch documents from MongoDB
            collection = mongo_db['IssueLabels']
            documents = list(collection.find())
            len_documents = len(documents)

            print(f"Processing tags...")

            # Insert tags
            for doc in documents:
                for tag in doc.get('tags', []):
                    if tag not in tag_map:
                        cursor.execute("""
                            INSERT INTO tags (name)
                            VALUES (%s)
                            ON CONFLICT (name) DO NOTHING
                            RETURNING id;
                        """, (tag,))
                        tag_id = cursor.fetchone()
                        if tag_id:
                            tag_map[tag] = tag_id[0]  # Newly inserted tag ID
                        else:
                            # Fetch existing tag ID
                            cursor.execute("SELECT id FROM tags WHERE name = %s;", (tag,))
                            tag_map[tag] = cursor.fetchone()[0]
                    # Insert Relationship between issue and tag
                    doc_id = doc['_id']
                    cursor.execute("""
                        INSERT INTO issues_tags (issue_id, tag_id)
                        VALUES (%s, %s)
                        ON CONFLICT (issue_id, tag_id) DO NOTHING;
                        """, (doc_id, tag_map[tag]))

            # Commit all changes in a single transaction
            postgres_conn.commit()

        print("Migration completed successfully.")

    except Exception as e:
        print(f"Error during migration: {e}")

    finally:
        postgres_conn.close()

if __name__ == "__main__":
    # The data loading pipeline into the database which is done in two steps
    migrate_issues_and_mining()
    migrate_tags()
