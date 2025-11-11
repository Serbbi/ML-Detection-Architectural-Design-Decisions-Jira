"""
This script loads the labelled data into a Postgres database.
"""

import datetime
import os
import json

import psycopg2

def load_data_to_postgres(file_path, db_config):
   conn = psycopg2.connect(**db_config)
   cursor = conn.cursor()

   cursor.execute("""
   SELECT EXISTS (
      SELECT FROM information_schema.tables 
      WHERE table_name = 'issues_labeled'
   );
   """)
   exists = cursor.fetchone()[0]

   if exists:
      print("Table already exists. Assuming the issues have already been inserted. Skipping loading.")

   if not exists:
      print("Creating table issues_labeled.")
      cursor.execute("""
        CREATE TABLE IF NOT EXISTS issues_labeled (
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
      conn.commit()
   
   with open(file_path, 'r') as f:
      print("Inserting issues.")


      data = json.load(f)

      for record in data:
         print(record)
         cursor.execute("""
                     INSERT INTO issues_labeled (id, key, summary, description, existence, property, executive, has_ADD)
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                     ON CONFLICT (id) DO NOTHING
                     """, (
            record['id'], record['key'], record['summary'],
            record['description'], record['existence'], record['property'],
            record['executive'], record['has_add']
         ))

   conn.commit()
   cursor.close()
   conn.close()

if __name__ == "__main__":
   
   DB_CONFIG = {
      'dbname': 'issues',
      'user': 'postgres',
      'password': 'my-secret-pw',
      'host': 'postgres',
      'port': '5432'
   }
   dataset_file_path = '../data/labelled_data.json'
   load_data_to_postgres(dataset_file_path, DB_CONFIG)
   print("Data loaded.")
