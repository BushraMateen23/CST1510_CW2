# COVID Data App
 
A web app for COVID-19 country data, made for CST1510 (Coursework 2).
 
**Live app:** https://cst1510cw2-covid.streamlit.app/
 
> Accounts on the live app can reset when it restarts. If your login stops working, just register again.
 
## What it does
 
- **Register and log in.** Passwords are stored as bcrypt hashes, never as plain text.
- **Data page:** look at the data, search it and sort it.
- **Dashboard page:** total cases, total deaths and death rate, plus two charts.
- **Manage page:** add, change and delete rows.
- **Ask AI page:** ask questions about the data (uses the free Groq service).
 
Every page except the home page needs a login.
 
## Data
 
Country statistics from the disease.sh API: https://disease.sh/v3/covid-19/countries
 
## Run it on your computer
 
You need Python 3 installed. In a terminal, inside the project folder:
 
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python load_data.py              # puts the data in the database
streamlit run main.py            # starts the app
```
 
`DATA/raw.csv` is already in the repository, so you can start straight away.
To download fresh data first, run `python fetch_data.py` before `python load_data.py`.
 
Open the **Register** tab, create a user, then log in. The menu on the left has the pages.
 
### Optional: turn on the Ask AI page
 
The other pages work without this.
 
1. Get a free API key at https://console.groq.com
2. Create a file called `.streamlit/secrets.toml` with one line (use your own key):
   ```
   AI_API_KEY = "paste-your-key-here"
   ```
3. Restart the app.
 
`.streamlit/secrets.toml.example` shows the format. The real `secrets.toml` is listed in `.gitignore` and is never uploaded.
 
## Run the tests
 
```
python -m pytest
```
 
## Project files
 
| File | Job |
|---|---|
| `fetch_data.py` | gets the data from the API, cleans it and saves `DATA/raw.csv` |
| `load_data.py` | copies the CSV into the SQLite database `DATA/app.db` |
| `main.py` | home page: register and log in |
| `pages/1_Data.py` | view, search and sort the data |
| `pages/2_Dashboard.py` | metrics and charts |
| `pages/3_Manage.py` | add, change and delete rows |
| `pages/4_Ask_AI.py` | chat about the data |
| `app_model/db.py` | connects to the database |
| `app_model/schema.py` | creates the users table |
| `app_model/users.py` | password hashing (bcrypt), register, login |
| `app_model/records.py` | read, search, add, change and delete rows |
| `app_model/covid_data.py` | the `CovidData` class: totals, death rate, top countries, continent totals |
| `app_model/session.py` | remembers who is logged in |
| `app_model/ai.py` | sends a summary of the data and the question to the AI |
| `tests/test_project.py` | automatic tests (no internet needed) |
| `requirements.txt` | the libraries the app needs |
 
## Security notes
 
- Only password hashes are stored. `DATA/app.db`, `DATA/users.txt` and `.streamlit/secrets.toml` are in `.gitignore`.
- All database commands use `?` placeholders, so typed text cannot change the SQL.
- The API key lives in `.streamlit/secrets.toml` on my computer and in the Secrets box on Streamlit Cloud. It is not in the code.
 