# eBird Analysis Project

This project is a reproducible framework for analyzing eBird data using DuckDB and Python. 
It is designed to manage large-scale bird observation datasets efficiently while keeping code, queries, and scripts version-controlled.


## Project Structure

ebird_project/
├── queries.py and run_queries.py/ # Pre-defined DuckDB/SQL queries
├── schema.txt/ # Structure of the DB
├── data/ # Raw or intermediate data (ignored in Git)
├── db/ # DuckDB databases (ignored in Git)
├── .gitignore # Ensures large datasets and logs are not tracked
├── README.md
└── requirements.txt # Python dependencies
└── profiler.py # Automatic table/column profiler for exploration & reporting


Note: The raw eBird dataset is large and not tracked in Git. Download it separately and place it in data/ and also create the db/ folder

Usage
Run scripts
python3 build_db.py   # Build DuckDB database from raw data
python3 run_queries.py      # Execute analytical queries
python3 profiler.py. # Analysis of the db/ ebird overview