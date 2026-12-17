# COVID Data App
 
A small web app that shows COVID-19 numbers for every country, charts them, and lets a logged-in user add, edit and delete rows.
Made for CST1510.
 
**Data:** country statistics from the disease.sh API, https://disease.sh/v3/covid-19/countries
 
## Run it
 
You need Python 3 installed. In a terminal, inside the project folder:
 
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python load_data.py              # put the data in the database
streamlit run main.py            # start the app
```
 
`DATA/raw.csv` is already in the repository, so you can run the app straight away.
To download fresh data first, run `python fetch_data.py` before `python load_data.py`.
 
Open the **Register** tab, create a user, then log in. The menu on the left has **Data**, **Dashboard** and **Manage**.
 
Run the tests with `python -m pytest`.
 
## What is in it
 
| File | Job |
|---|---|
| `fetch_data.py` | gets the data from the API, cleans it and saves `DATA/raw.csv` |
| `load_data.py` | copies the CSV into the SQLite database `DATA/app.db` |
| `main.py`, `pages/` | the Streamlit app: login and register, Data, Dashboard, Manage |
| `app_model/db.py` | connects to the database |
| `app_model/schema.py` | creates the users table |
| `app_model/users.py` | password hashing (bcrypt), register, login, user SQL |
| `app_model/records.py` | read, search, add, edit and delete the COVID rows |
| `app_model/covid_data.py` | the `CovidData` class: totals, death rate, top countries, continent totals |
| `app_model/session.py` | remembers who is logged in |
| `tests/` | automatic checks (no internet needed) |
 
## Notes
 
- Passwords are never stored: only bcrypt hashes are saved. `DATA/app.db` and `DATA/users.txt` are listed in `.gitignore` and are not uploaded.
- All database commands use `?` placeholders, so typed text cannot change the SQL.
 