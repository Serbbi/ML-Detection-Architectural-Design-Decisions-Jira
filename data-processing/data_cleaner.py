import os
import psycopg2
from psycopg2 import sql, extras
import string
import contractions
import re
from tqdm import tqdm
from joblib import Parallel, delayed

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

def remove_contractions_from_text(text):
    # Expands contractions in the text
    expanded_text = []
    # For each word in the text, expand the contraction
    for word in text.split():
        # Expand the contraction
        expanded_text.append(contractions.fix(word))
    return ' '.join(expanded_text)

def remove_non_english_from_text(text):
    # Removes characters that do not exist in the English keyboard
    valid_chars = set(string.ascii_letters + string.digits + string.punctuation + string.whitespace)
    if text is None:
            return ''
    return ''.join(char if char in valid_chars else ' ' for char in text)

def remove_stack_trace_from_text(text):
    # Removes stack traces from the text
    if text is None:
        return ''
    
    # Regular expression to detect stack traces
    stack_trace_pattern = re.compile(
        r"(Exception|Error|Caused by:|^\s+at\s+[\w\.]+\([^)]*\)|\s+\.\.\. \d+ more).*", 
        re.MULTILINE
    )
    return re.sub(stack_trace_pattern, ' ', text)

def remove_links_from_text(text):
    # Removes links from the text
    if text is None:
        return ''
    
    # Regular expression to detect links
    link_pattern = re.compile(r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+", re.MULTILINE)
    return re.sub(link_pattern, ' ', text)

def remove_markdown_from_text(text):
    # Removes markdown from the text
    if text is None:
        return ''
    
    # Regular expression to detect markdown
    markdown_pattern = re.compile(r"\[.*\]\(.*\)|^#{1,6} .*", re.MULTILINE)
    return re.sub(markdown_pattern, ' ', text)

def remove_html_from_text(text):
    # Removes HTML from the text
    if text is None:
        return ''
    
    # Regular expression to detect HTML
    html_pattern = re.compile(r"<.*?>", re.MULTILINE)
    return re.sub(html_pattern, ' ', text)

def remove_code_snippets_from_text(text):
    # Removes code snippets from the text
    if text is None:
        return ''
    # Regex patterns
    patterns = [
        r"/\*.*?\*/",  # Multi-line comments
        r"//.*",       # Single-line comments
        r"import .*?;", # Imports
        r"public class.*?{",  # Class definitions
        r"System\.out.*?;",   # Debugging output
        r"[{}\[\]()]",  # Braces and brackets
        r"\s+",  # Extra whitespace
        r"\{([a-zA-Z]+):?[^\}]*\}.*?\{\1\}" # Code snippets
    ]

    for pattern in patterns:
        code_snippet_pattern = re.compile(pattern, re.MULTILINE)
        text_return = re.sub(code_snippet_pattern, ' ', text)
    return text_return
    
def remove_non_english_characters():
    # Removes characters that do not exist in the English keyboard
    # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    # Fetch all issues
    cursor.execute("""
        SELECT * FROM issues
    """)
    issues = cursor.fetchall()
    issues_len = len(issues)
    # For each issue, remove markdown from the description
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue
            summary = remove_non_english_from_text(summary)
            description = remove_non_english_from_text(description)
            return (issue_id, summary, description)
        except Exception as e:
            print(f"Failed to process issue {issue[0]}")
            return None

    results = Parallel(n_jobs=-1)(delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues"))

    # Batch update the issues in the database
    update_query = """
        UPDATE issues
        SET summary = data.summary, description = data.description
        FROM (VALUES %s) AS data(id, summary, description)
        WHERE issues.id = data.id
    """
    update_values = [(result[0], result[1], result[2]) for result in results if result]
    extras.execute_values(cursor, update_query, update_values, template=None, page_size=100)
    # Commit the changes
    postgres_conn.commit()
    
def remove_contractions():
    # Removes contractions from words in the summary and description
    # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    # Fetch all issues
    cursor.execute("""
        SELECT * FROM issues
    """)
    issues = cursor.fetchall()
    issues_len = len(issues)
    # For each issue, remove contractions from the description and summary
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue
            summary = remove_contractions_from_text(summary)
            description = remove_contractions_from_text(description)
            return (issue_id, summary, description)
        except Exception as e:
            print(f"Failed to process issue {issue[0]}")
            return None

    results = Parallel(n_jobs=-1)(delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues"))

    # Batch update the issues in the database
    update_query = """
        UPDATE issues
        SET summary = data.summary, description = data.description
        FROM (VALUES %s) AS data(id, summary, description)
        WHERE issues.id = data.id
    """
    update_values = [(result[0], result[1], result[2]) for result in results if result]
    extras.execute_values(cursor, update_query, update_values, template=None, page_size=100)
    
    # Commit the changes
    postgres_conn.commit()

def remove_stack_trace():
    # Removes stack traces from the description
        # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    cursor.execute("""
        SELECT * FROM issues
    """)
    # Fetch all issues
    issues = cursor.fetchall()
    issues_len = len(issues)
    # For each issue, remove stack trace from the description and summary
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue
            summary = remove_stack_trace_from_text(summary)
            description = remove_stack_trace_from_text(description)
            return (issue_id, summary, description)
        except Exception as e:
            print(f"Failed to process issue {issue[0]}")
            return None

    results = Parallel(n_jobs=-1)(delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues"))

    # Batch update the issues in the database
    update_query = """
        UPDATE issues
        SET summary = data.summary, description = data.description
        FROM (VALUES %s) AS data(id, summary, description)
        WHERE issues.id = data.id
    """
    update_values = [(result[0], result[1], result[2]) for result in results if result]
    extras.execute_values(cursor, update_query, update_values, template=None, page_size=100)

    # Commit the changes
    postgres_conn.commit()

def remove_links():
    # Removes links from the description
    # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    # Fetch all issues
    cursor.execute("""
        SELECT * FROM issues
    """)
    issues = cursor.fetchall()
    issues_len = len(issues)
    # For each issue, remove links from the description and summary
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue
            summary = remove_links_from_text(summary)
            description = remove_links_from_text(description)
            return (issue_id, summary, description)
        except Exception as e:
            print(f"Failed to process issue {issue[0]}")
            return None

    results = Parallel(n_jobs=-1)(delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues"))

    # Batch update the issues in the database
    update_query = """
        UPDATE issues
        SET summary = data.summary, description = data.description
        FROM (VALUES %s) AS data(id, summary, description)
        WHERE issues.id = data.id
    """
    update_values = [(result[0], result[1], result[2]) for result in results if result]
    extras.execute_values(cursor, update_query, update_values, template=None, page_size=100)

    # Commit the changes
    postgres_conn.commit()

def remove_markdown():
    # Removes markdown from the description
    # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    cursor.execute("""
        SELECT * FROM issues
    """)
    # Fetch all issues
    issues = cursor.fetchall()
    issues_len = len(issues)
    # For each issue, remove markdown from the description and summary
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue
            summary = remove_markdown_from_text(summary)
            description = remove_markdown_from_text(description)
            return (issue_id, summary, description)
        except Exception as e:
            print(f"Failed to process issue {issue[0]}")
            return None

    results = Parallel(n_jobs=-1)(delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues"))

    # Batch update the issues in the database
    update_query = """
        UPDATE issues
        SET summary = data.summary, description = data.description
        FROM (VALUES %s) AS data(id, summary, description)
        WHERE issues.id = data.id
    """
    update_values = [(result[0], result[1], result[2]) for result in results if result]
    extras.execute_values(cursor, update_query, update_values, template=None, page_size=100)

    # Commit the changes
    postgres_conn.commit()

def remove_html():
    # Removes HTML from the description
    # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    # Fetch all issues
    cursor.execute("""
        SELECT * FROM issues
    """)
    issues = cursor.fetchall()
    issues_len = len(issues)
    # For each issue, remove HTML from the description and summary
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue
            summary = remove_html_from_text(summary)
            description = remove_html_from_text(description)
            return (issue_id, summary, description)
        except Exception as e:
            print(f"Failed to process issue {issue[0]}")
            return None

    results = Parallel(n_jobs=-1)(delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues"))

    # Batch update the issues in the database
    update_query = """
        UPDATE issues
        SET summary = data.summary, description = data.description
        FROM (VALUES %s) AS data(id, summary, description)
        WHERE issues.id = data.id
    """
    update_values = [(result[0], result[1], result[2]) for result in results if result]
    extras.execute_values(cursor, update_query, update_values, template=None, page_size=100)

    # Commit the changes
    postgres_conn.commit()

def remove_code_snippets():
    # Removes code snippets from the description
    # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    # Fetch all issues
    cursor.execute("""
        SELECT * FROM issues
    """)
    issues = cursor.fetchall()
    issues_len = len(issues)

    # For each issue, remove code snippets from the description and summary
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue
            summary = remove_code_snippets_from_text(summary)
            description = remove_code_snippets_from_text(description)
            return (issue_id, summary, description)
        except Exception as e:
            print(f"Failed to process issue {issue[0]}")
            return None

    results = Parallel(n_jobs=-1)(delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues"))

    # Batch update the issues in the database
    update_query = """
        UPDATE issues
        SET summary = data.summary, description = data.description
        FROM (VALUES %s) AS data(id, summary, description)
        WHERE issues.id = data.id
    """
    update_values = [(result[0], result[1], result[2]) for result in results if result]
    extras.execute_values(cursor, update_query, update_values, template=None, page_size=100)
    
    # Commit the changes
    postgres_conn.commit()    

def remove_entries_with_short_descriptions():
    # Removes entries from the 'issues' table where the description has fewer than 10 characters.

    # Connect to PostgreSQL
    postgres_conn = connect_to_postgres()
    cursor = postgres_conn.cursor()
    
    # Fetch all issues
    cursor.execute("""
        SELECT * FROM issues
    """)
    issues = cursor.fetchall()
    issues_len = len(issues)

    # Identify entries to delete
    def process_issue(issue):
        try:
            issue_id, key, summary, description, existence, property, executive, has_ADD = issue            # Mark for deletion if description is less than 10 characters or NULL or has no more than 10% alphabetical characters or (has no more than 10% alphabetical characters and has_ADD is null)
            if (
                not description 
                or len(description) < 10 
                or (len(re.findall(r'[a-zA-Z]', description)) / len(description) < 0.1 and has_ADD is None)
                or (len(summary) < 10 and  has_ADD is None)
                or (len(re.findall(r'[a-zA-Z]', summary)) / len(summary) < 0.1 and has_ADD is None)):
                return issue_id
            return None
        except Exception as e:
            print(f"Failed to process issue {issue[0]}: {e}")
            return None

    issue_ids_to_delete = Parallel(n_jobs=-1)(
        delayed(process_issue)(issue) for issue in tqdm(issues, total=issues_len, desc="Processing issues")
    )

    # Filter out None results
    issue_ids_to_delete = [issue_id for issue_id in issue_ids_to_delete if issue_id]

    if issue_ids_to_delete:
        # Delete entries in batches
        delete_query = "DELETE FROM issues WHERE id = ANY(%s)"
        batch_size = 100

        for i in range(0, len(issue_ids_to_delete), batch_size):
            batch = issue_ids_to_delete[i:i+batch_size]
            cursor.execute(delete_query, (batch,))
        
        postgres_conn.commit()
        print(f"Successfully deleted {len(issue_ids_to_delete)} entries.")
    else:
        print("No entries found with short descriptions.")

    # Close the connection
    cursor.close()
    postgres_conn.close()

if __name__ == '__main__':
    # The data cleaning pipeline
    remove_non_english_characters()
    remove_stack_trace()
    remove_contractions()
    remove_links()
    remove_markdown()
    remove_html()
    remove_code_snippets()
    remove_entries_with_short_descriptions()  
    
