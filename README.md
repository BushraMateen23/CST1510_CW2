# COVID Data App
 
A web app for exploring COVID-19 data for every country. You register, log in, then search the data, see charts, and add, change or delete rows. Made for CST1510 (Coursework 2).
 
**Live app:** https://cst1510cw2-covid.streamlit.app/
(Free apps go to sleep when nobody uses them. If you see a "get this app back up" button, click it and wait a minute.)
 
> Accounts on the live app can reset when it restarts. If your login stops working, just register again.
 
## What it does
 
- **Register and log in.** Passwords are saved as bcrypt hashes, never as plain text. A password needs 8+ characters with a letter and a number.
- **Lock after 3 wrong passwords** for a username (until the page is reloaded).
- **Data page:** search, filter by continent and sort the table.
- **Dashboard page:** total cases, deaths and death rate, a continent dropdown, and three charts (cases by continent, most cases, cases per 100,000 people).
- **Manage page:** add, change and delete rows. It checks the input and shows the row before you delete it.
- **Ask AI page:** ask questions about the data (optional, needs a free Groq key).
- **Log out** button on every page.
 
## Data
 
Country statistics from the disease.sh API: https://disease.sh/v3/covid-19/countries
A cleaned copy is already saved in `DATA/raw.csv`, so you do not need internet to run the app.
 
## Run it on your computer
 
You need Python 3.12 or newer. Open a terminal in the project folder:
 
```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python load_data.py                # puts the data into the database
streamlit run main.py              # starts the app
```
 
Then open the address Streamlit prints (usually http://localhost:8501), go to the **Register** tab, make an account and log in. The pages are in the menu on the left.
 
To download fresh data first, run `python fetch_data.py` before `python load_data.py`.
 
### Optional: turn on the Ask AI page
 
Every other page works without this.
 
1. Get a free key at https://console.groq.com
2. Create a file called `.streamlit/secrets.toml` containing one line (use your own key):
   ```
   AI_API_KEY = "paste-your-key-here"
   ```
3. Restart the app.
 
`.streamlit/secrets.toml.example` shows the format. The real `secrets.toml` is in `.gitignore` and is never uploaded.
 
## Run the tests
 
```
python -m pytest
```
 
There are 31 tests. They need no internet and use temporary databases, so your real data is not touched.
 
## Project files
 
```
main.py               home page: register and log in
fetch_data.py         downloads and cleans the data, saves DATA/raw.csv
load_data.py          puts the CSV into the database (DATA/app.db)
requirements.txt      the libraries the app needs
pages/                1_Data, 2_Dashboard, 3_Manage, 4_Ask_AI
app_model/
    db.py             connects to the database
    schema.py         creates the users table
    users.py          passwords (bcrypt), register and login
    records.py        read, search, add, change and delete rows
    covid_data.py     CovidData class: totals, death rate, top countries
    login_guard.py    LoginGuard class: counts wrong passwords
    session.py        remembers who is logged in
    ai.py             sends a summary of the data and your question to the AI
tests/                automatic tests
DATA/raw.csv          the cleaned data
```
 
`auth.py` is the earlier Week 9 login code. The app now uses `app_model/users.py`.
 
## If something goes wrong
 
- **No module named ...** Run `python -m pip install -r requirements.txt` with the virtual environment active.
- **No data on the pages.** Run `python load_data.py`, then restart the app.
- **Blank page or the menu is missing.** Stop old runs with `pkill -f streamlit`, start again, and open the address it prints. The `pages` folder must sit next to `main.py`.
 
## Security notes
 
- Only password hashes are stored. `DATA/app.db`, `DATA/users.txt` and `.streamlit/secrets.toml` are listed in `.gitignore`.
- Every database command uses `?` placeholders, so typed text cannot change the SQL.
- The Groq key is kept in `.streamlit/secrets.toml` on my computer and in the Secrets box on Streamlit Cloud. It is not in the code.
 