import pandas as pd
import sqlite3
import os

def create_database():
    if not os.path.exists('job_market.db'):
        df = pd.read_csv('cleaned_jobs.csv')
        conn = sqlite3.connect('job_market.db')
        
        jobs = df[['job_id', 'title', 'work_type', 'pay_period', 'compensation',
                   'level', 'job_domain', 'state', 'remote_allowed', 
                   'sponsored', 'company_id']].copy()
        engagement = df[['job_id', 'views', 'applies']].copy()
        descriptions = df[['job_id', 'description']].copy()
        
        jobs.to_sql('jobs', conn, if_exists='replace', index=False)
        engagement.to_sql('engagement', conn, if_exists='replace', index=False)
        descriptions.to_sql('descriptions', conn, if_exists='replace', index=False)
        
        conn.commit()
        conn.close()
        print("Database created successfully")
    else:
        print("Database already exists")