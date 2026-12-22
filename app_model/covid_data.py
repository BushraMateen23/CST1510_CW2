import pandas as pd

from app_model.db import connect_database
from app_model.records import get_all_records


class CovidData:
    """Loads the records table once, then answers questions about it."""

    def __init__(self, conn):
        self.conn = conn                        # the database connection
        self.df = get_all_records(conn)         # the table, stored in the object

    def refresh(self):
        """Reload the table (use this after adding, editing or deleting a row)."""
        self.df = get_all_records(self.conn)

    def total_cases(self):
        """All cases, added up."""
        return int(self.df["cases"].sum())

    def total_deaths(self):
        """All deaths, added up."""
        return int(self.df["deaths"].sum())

    def death_rate(self):
        """Deaths as a percentage of cases. Returns 0.0 if there are no cases."""
        cases = self.total_cases()
        if cases == 0:
            return 0.0
        return round(self.total_deaths() / cases * 100, 2)

    def top_countries(self, n=5):
        """The n countries with the most cases."""
        return self.df.sort_values("cases", ascending=False).head(n)[["country", "cases", "deaths"]]

    def by_continent(self):
        """Total cases and deaths for each continent (rows with no continent are skipped)."""
        return self.df.groupby("continent")[["cases", "deaths"]].sum()


    def continent_names(self):
        """The continent names, in alphabetical order (rows with no continent are skipped)."""
        return sorted(self.df["continent"].dropna().unique())

    def filter_continent(self, continent):
        """Keep only the rows from one continent. After this, every method answers for just those rows."""
        self.df = self.df[self.df["continent"] == continent]

    def top_by_rate(self, n=5):
        """The n countries with the most cases per 100,000 people. Countries with population 0 are left out."""
        df = self.df[self.df["population"] > 0]                  # dividing by 0 is not possible
        rate = (df["cases"] / df["population"] * 100000).round(1)
        table = pd.DataFrame({"country": df["country"], "cases_per_100k": rate})
        return table.sort_values("cases_per_100k", ascending=False).head(n)


if __name__ == "__main__":
    conn = connect_database()
    data = CovidData(conn)
    print("Total cases:", data.total_cases())
    print("Total deaths:", data.total_deaths())
    print("Death rate (%):", data.death_rate())
    print(data.top_countries(3))
    print(data.by_continent())
    conn.close()
