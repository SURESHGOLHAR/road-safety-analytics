# Road accident & safety analytics

When and where do simulated severe incidents cluster?

**Synthetic portfolio study** · 5,000 unique records from 2025. All relationships reflect simulation choices. No personal records or external API calls.

## Explore

Download and extract this repository. Open **dashboard.html** in a browser. Select a region or period and compare groups. All figures respond to the same filters. The dashboard runs offline.

## What the sample shows

Each row represents a simulated incident. Serious and fatal incidents count as severe. The generator increases severity on highways, before 06:00 and in adverse weather. Counts lack traffic exposure and cannot estimate real road risk. Coordinates represent approximate city centres only. In Power BI assign Latitude and Longitude categories to lat and lon, use a bubble map sized by Incidents and format Severe share as a percentage.

First rows of the unfiltered SQL result, in query order

```csv
weather,road,period,incidents,severe_pct
Rain,Highway,00-05,165,36.36
Fog,Highway,18-23,120,35.83
Fog,Highway,00-05,153,32.68
Rain,Highway,18-23,154,31.17
Rain,Highway,06-11,155,27.74
```

## Reproduce

From this directory with Python 3.11 or 3.12

```sh
python -m pip install -r requirements.txt
python run.py
```

The script overwrites generated files. It creates raw.csv with 25 duplicate exports, normalizes area labels, validates the data, writes facts.csv and executes analysis.sql in SQLite to produce numbered summary CSVs. It embeds the cleaned records in template.html to regenerate dashboard.html. Edit the template to change the design. The SQL also targets PostgreSQL using the same facts table and numeric types for quantities and amounts.

## Power BI Desktop

1. Import facts.csv as **facts**. Set event_date to Date, month to Text and id to Whole number. Keep amounts and coordinates numeric.
2. Add each line of measures.dax separately with Modeling → New measure. Place each measure on a card.
3. Add slicers for area, month, weather, road, period. Plot the first measure by month sorted ascending. Build a matrix with the row hierarchy weather → road → period → severity and enable drill down. Compare the remaining measures at each level.
4. Check unfiltered numbers against the SQL summaries and browser dashboard before saving the report. The repository supplies build instructions and measures, without a native PBIX file.
