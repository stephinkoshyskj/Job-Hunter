import os
import sys
import json
import subprocess
from flask import Flask, render_template, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "infopark_tracker_secret"

@app.route('/')
def index():
    try:
        with open('jobs.json', 'r') as f:
            jobs = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        jobs = []
    return render_template('index.html', jobs=jobs)

@app.route('/run-scraper')
def run_scraper():
    try:
        # Get absolute paths to prevent Windows directory errors
        base_dir = os.path.dirname(os.path.abspath(__file__))
        script_path = os.path.join(base_dir, "main.py")
        
        # Run main.py using the exact same Python interpreter as Flask
        subprocess.run([sys.executable, script_path], check=True, cwd=base_dir)
        
        flash("Successfully updated job list!", "success")
    except Exception as e:
        flash(f"Scraper Error: {e}", "danger")
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)