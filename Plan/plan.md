# I am an intermediate level data analyst learning Python and SQL. 
I have 5 data files in my data/ folder:
- matches.csv
- deliveries.csv
- players.xlsx (Excel file)
- Player_match.csv
- teams.csv

# Help me build a complete IPL Sports Performance Dashboard in a file 
called analysis.py

# Here is what I want to do:

 # STEP 1 — LOAD ALL FILES
- Load all 5 files into pandas dataframes
- Print the shape and column names of each file
- Print "Loading complete" when done

# STEP 2 — LOAD INTO SQLITE DATABASE
- Create a SQLite database called ipl.db in the data/ folder
- Load all 5 dataframes as tables into this database
- The table names should be: matches, deliveries, players, player_match, teams
- Print "Database created successfully" when done

# STEP 3 — SQL ANALYSIS (write a SQL query for each question)
Run each of these questions as a SQL query on the database:

Question 1: Which team has won the most IPL matches overall?
- Query the matches table
- Count wins per team
- Show top 10 teams

Question 2: Who are the top 10 highest run scorers across all IPL seasons?
- Query the deliveries table
- Sum total runs scored by each batsman
- Show top 10 batsmen with their total runs

Question 3: Who are the top 10 wicket takers across all IPL seasons?
- Query the deliveries table
- Count wickets taken by each bowler
- Exclude dismissal types: run out, retired hurt, obstructed the field
  because those are not credited to the bowler
- Show top 10 bowlers with their wicket count

Question 4: Which batsman has the best strike rate? (minimum 500 balls faced)
- Strike rate = (total runs / balls faced) x 100
- Only include batsmen who have faced at least 500 balls
- Show top 10

Question 5: Which venue has hosted the most IPL matches?
- Query the matches table
- Count matches per venue
- Show top 10 venues

Question 6: How many matches did each team win per season?
- Query the matches table
- Group by season and winner
- This will be used for a heatmap chart

STEP 4 — CREATE CHARTS (one chart per question)

Chart 1: Horizontal bar chart — top 10 teams by wins
Chart 2: Horizontal bar chart — top 10 run scorers
Chart 3: Horizontal bar chart — top 10 wicket takers
Chart 4: Horizontal bar chart — top 10 batsmen by strike rate
Chart 5: Horizontal bar chart — top 10 venues by matches hosted
Chart 6: Heatmap — teams vs seasons showing wins count

Save all charts to the charts/ folder as:
charts/01_team_wins.png
charts/02_top_run_scorers.png
charts/03_top_wicket_takers.png
charts/04_best_strike_rates.png
charts/05_top_venues.png
charts/06_season_heatmap.png

STEP 5 — PRINT INSIGHTS SUMMARY
At the end print a clean summary like:
- Most successful team: X with Y wins
- Highest run scorer: X with Y runs
- Highest wicket taker: X with Y wickets
- Best strike rate: X (minimum 500 balls faced)
- Most used venue: X with Y matches

Important instructions:
- Add a comment on every single line explaining what it does
- Print progress messages at every step so I know what is happening
- Print each SQL query result as a table before making the chart
- Use figure size (14, 7) for all charts
- Use seaborn style called seaborn-v0_8-whitegrid
- Use a different color for each chart so they all look different
- Handle any errors gracefully with try/except blocks

I already have an analysis.py file for IPL data analysis with 6 questions. 
I want to add 4 more questions to it. Please add these after the existing 
STEP 3 and STEP 4 sections without removing anything already there.

The database ipl.db already exists in data/ folder with these tables:
matches, deliveries, players, player_match, teams

Add these 4 new SQL questions and their charts:

Question 7: Which team has the highest win percentage?
- Count total matches played by each team
- A team appears in a match as either team1 or team2
- So count matches where team name appears in either team1 or team2 column
- Count total wins from the winner column
- Calculate win percentage as (wins / total matches played) x 100
- Only include teams that have played at least 30 matches to make it fair
- Round win percentage to 2 decimal places
- Show all teams sorted by win percentage highest to lowest
- Save chart as charts/07_win_percentage.png
- Use a green color palette for this chart

Question 8: Which team has the highest win percentage with the least matches played?
- Same as question 7 but this time include teams with minimum 10 matches
- This will show smaller or newer teams that performed well
- Add two columns in the chart: win percentage AND matches played
- Create a bubble chart where:
  x axis = total matches played
  y axis = win percentage  
  bubble size = win percentage (bigger bubble = higher win percentage)
  label each bubble with the team name
- This way we can visually see teams that won a lot despite playing fewer games
- Save chart as charts/08_win_percentage_vs_matches.png

Question 9: Which position did each team finish in most across all seasons?
- IPL has 4 important finishing positions:
  Position 1 = Champion (won the final)
  Position 2 = Runner up (lost the final)  
  Position 3/4 = Lost in semifinals (top 4 finish)
  Eliminated = Did not make top 4
- From the matches table find:
  * Who won the final each season = Position 1
  * Who lost the final each season = Position 2
- Create a stacked bar chart showing each team and how many times 
  they finished in Position 1, Position 2 across all seasons
- Sort by total finals appearances (Position 1 + Position 2)
- Save chart as charts/09_team_finishing_positions.png

Question 10: Which are the most consistent teams finishing in top 4?
- The top 4 teams each season are the two finalists plus two semifinalists
- From the matches table identify top 4 teams each season by finding:
  * Teams that played in finals = top 2
  * Teams that played in eliminators or qualifiers = top 4
- Count how many seasons each team has finished in top 4
- Plot a horizontal bar chart sorted by most top 4 finishes
- Add the actual number at the end of each bar
- Use a purple color palette
- Save chart as charts/10_most_consistent_top4.png

After all 4 charts add these insights to the summary print at the end:
- Team with highest win percentage (min 30 matches): X with Y%
- Most efficient team (high win % with few matches): X with Y% in Z matches
- Most finals appearances: X team with Y finals
- Most consistent team (top 4 finishes): X with Y top 4 finishes

Important instructions:
- Add a comment on every single line explaining what it does
- Print each SQL query result as a table before making the chart
- Print progress messages for each new question
- Handle any errors gracefully with try/except
- Figure size (14, 7) for all charts
- Print the SQL query itself before running it so I can learn what the 
  query does