import pandas as pd  # import pandas for reading and working with data files
import sqlite3  # import sqlite3 for creating and querying the database
import matplotlib  # import matplotlib for creating charts
matplotlib.use('Agg')  # use non-interactive backend so charts save without a display
import matplotlib.pyplot as plt  # import pyplot interface for drawing charts
import seaborn as sns  # import seaborn for nicer chart styling
import os  # import os for checking and creating folders

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — LOAD ALL FILES
# ─────────────────────────────────────────────────────────────────────────────

print("=" * 60)  # print a separator line
print("STEP 1: Loading all data files...")  # announce step 1
print("=" * 60)  # print another separator

try:  # try block so a single file error doesn't crash everything
    matches_df = pd.read_csv("data/matches.csv")  # load the matches CSV file
    matches_df["date"] = pd.to_datetime(matches_df["date"], dayfirst=True).dt.strftime("%Y-%m-%d")  # convert DD-MM-YYYY strings to YYYY-MM-DD so SQLite can sort dates correctly
    print(f"\nmatches.csv loaded successfully")  # confirm it loaded
    print(f"  Shape: {matches_df.shape}")  # print rows x columns
    print(f"  Columns: {list(matches_df.columns)}")  # print column names

    deliveries_df = pd.read_csv("data/deliveries.csv")  # load the deliveries CSV file
    print(f"\ndeliveries.csv loaded successfully")  # confirm it loaded
    print(f"  Shape: {deliveries_df.shape}")  # print rows x columns
    print(f"  Columns: {list(deliveries_df.columns)}")  # print column names

    players_df = pd.read_excel("data/Players.xlsx")  # load the players Excel file
    print(f"\nPlayers.xlsx loaded successfully")  # confirm it loaded
    print(f"  Shape: {players_df.shape}")  # print rows x columns
    print(f"  Columns: {list(players_df.columns)}")  # print column names

    teams_df = pd.read_csv("data/teams.csv")  # load the teams CSV file
    print(f"\nteams.csv loaded successfully")  # confirm it loaded
    print(f"  Shape: {teams_df.shape}")  # print rows x columns
    print(f"  Columns: {list(teams_df.columns)}")  # print column names

    player_match_path = "data/Player_match.csv"  # set the expected path for Player_match.csv
    if os.path.exists(player_match_path):  # check if the file actually exists on disk
        player_match_df = pd.read_csv(player_match_path)  # load it only if it exists
        print(f"\nPlayer_match.csv loaded successfully")  # confirm it loaded
        print(f"  Shape: {player_match_df.shape}")  # print rows x columns
        print(f"  Columns: {list(player_match_df.columns)}")  # print column names
    else:  # if file is not found
        player_match_df = pd.DataFrame()  # create an empty dataframe as placeholder
        print(f"\nPlayer_match.csv not found — skipping (empty table will be created)")  # warn user

    print("\nLoading complete")  # announce all files are loaded

except Exception as e:  # catch any file loading error
    print(f"Error loading files: {e}")  # print what went wrong
    raise  # re-raise so execution stops since data is required

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — LOAD INTO SQLITE DATABASE
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)  # blank line then separator
print("STEP 2: Creating SQLite database...")  # announce step 2
print("=" * 60)  # separator

try:  # try block to catch database errors
    db_path = "data/ipl.db"  # set the path where the database file will be saved
    conn = sqlite3.connect(db_path)  # create (or open) the SQLite database file
    print(f"\nConnected to database: {db_path}")  # confirm connection

    matches_df.to_sql("matches", conn, if_exists="replace", index=False)  # write matches dataframe as 'matches' table
    print("  Table 'matches' created")  # confirm table created

    deliveries_df.to_sql("deliveries", conn, if_exists="replace", index=False)  # write deliveries dataframe as 'deliveries' table
    print("  Table 'deliveries' created")  # confirm table created

    players_df.to_sql("players", conn, if_exists="replace", index=False)  # write players dataframe as 'players' table
    print("  Table 'players' created")  # confirm table created

    teams_df.to_sql("teams", conn, if_exists="replace", index=False)  # write teams dataframe as 'teams' table
    print("  Table 'teams' created")  # confirm table created

    if not player_match_df.empty:  # only write the table if we actually have data
        player_match_df.to_sql("player_match", conn, if_exists="replace", index=False)  # write player_match dataframe
        print("  Table 'player_match' created")  # confirm table created
    else:  # if no file was found, skip creating an empty table
        print("  Table 'player_match' skipped (no file found)")  # inform user

    print("\nDatabase created successfully")  # announce step 2 done

except Exception as e:  # catch any database error
    print(f"Error creating database: {e}")  # print what went wrong
    raise  # re-raise since we need the database for all queries

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — SQL ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)  # blank line then separator
print("STEP 3: Running SQL queries...")  # announce step 3
print("=" * 60)  # separator

os.makedirs("charts", exist_ok=True)  # create charts/ folder if it does not already exist

# ── Question 1: Which team has won the most IPL matches overall? ─────────────

print("\n--- Question 1: Top 10 Teams by Total Wins ---")  # announce question 1

q1_sql = """
SELECT
    winner,                      -- the team that won
    COUNT(*) AS wins             -- count how many times they appear as winner
FROM matches
WHERE winner IS NOT NULL         -- exclude no-result matches where there is no winner
GROUP BY winner                  -- group rows so each team is counted separately
ORDER BY wins DESC               -- sort so the team with most wins appears first
LIMIT 10                         -- keep only the top 10 teams
"""  # multi-line string that holds the SQL query

print("\nSQL Query:")  # tell user we are printing the query
print(q1_sql)  # print the actual query so the user can read and learn from it

try:  # try block for this question
    q1_result = pd.read_sql_query(q1_sql, conn)  # run the query and load results into a dataframe
    print("\nQuery Result:")  # announce we are printing results
    print(q1_result.to_string(index=False))  # print the full table without row numbers
except Exception as e:  # catch query errors
    print(f"Error in Question 1: {e}")  # print what went wrong
    q1_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 2: Top 10 highest run scorers ───────────────────────────────────

print("\n--- Question 2: Top 10 Highest Run Scorers ---")  # announce question 2

q2_sql = """
SELECT
    batsman,                      -- the name of the batsman
    SUM(batsman_runs) AS total_runs  -- add up all runs scored by that batsman
FROM deliveries
GROUP BY batsman                  -- group so each batsman is totalled separately
ORDER BY total_runs DESC          -- sort highest scorer first
LIMIT 10                          -- keep top 10 only
"""  # SQL query for question 2

print("\nSQL Query:")  # label the query
print(q2_sql)  # print query for learning

try:  # try block for this question
    q2_result = pd.read_sql_query(q2_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q2_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 2: {e}")  # print what went wrong
    q2_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 3: Top 10 wicket takers ────────────────────────────────────────

print("\n--- Question 3: Top 10 Wicket Takers ---")  # announce question 3

q3_sql = """
SELECT
    bowler,                       -- the name of the bowler
    COUNT(*) AS wickets           -- count each row where a dismissal happened
FROM deliveries
WHERE
    dismissal_kind IS NOT NULL    -- only include rows where someone was dismissed
    AND dismissal_kind != ''      -- exclude blank strings (no dismissal)
    AND dismissal_kind NOT IN (
        'run out',                -- run outs are not credited to the bowler
        'retired hurt',           -- retired hurt is not a bowler's wicket
        'obstructed the field'    -- obstruction is not a bowler's wicket
    )
GROUP BY bowler                   -- group so each bowler is counted separately
ORDER BY wickets DESC             -- sort most wickets first
LIMIT 10                          -- keep top 10 only
"""  # SQL query for question 3

print("\nSQL Query:")  # label the query
print(q3_sql)  # print query for learning

try:  # try block for this question
    q3_result = pd.read_sql_query(q3_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q3_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 3: {e}")  # print what went wrong
    q3_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 4: Best strike rate (minimum 500 balls faced) ──────────────────

print("\n--- Question 4: Top 10 Batsmen by Strike Rate (min 500 balls) ---")  # announce question 4

q4_sql = """
SELECT
    batsman,                      -- the name of the batsman
    SUM(batsman_runs) AS total_runs,  -- total runs they scored
    COUNT(*) AS balls_faced,      -- total balls they faced (each delivery row = 1 ball)
    ROUND(
        SUM(batsman_runs) * 100.0 / COUNT(*),  -- strike rate formula: (runs/balls)*100
        2                         -- round to 2 decimal places
    ) AS strike_rate
FROM deliveries
WHERE wide_runs = 0               -- exclude wide deliveries because batsmen do not face them
GROUP BY batsman                  -- group so each batsman is calculated separately
HAVING balls_faced >= 500         -- only include batsmen who have faced at least 500 balls
ORDER BY strike_rate DESC         -- sort highest strike rate first
LIMIT 10                          -- keep top 10 only
"""  # SQL query for question 4

print("\nSQL Query:")  # label the query
print(q4_sql)  # print query for learning

try:  # try block for this question
    q4_result = pd.read_sql_query(q4_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q4_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 4: {e}")  # print what went wrong
    q4_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 5: Top 10 venues by matches hosted ──────────────────────────────

print("\n--- Question 5: Top 10 Venues by Matches Hosted ---")  # announce question 5

q5_sql = """
SELECT
    venue,                        -- the name of the stadium
    COUNT(*) AS matches_hosted    -- count how many matches were played at this venue
FROM matches
GROUP BY venue                    -- group so each venue is counted separately
ORDER BY matches_hosted DESC      -- sort most-used venue first
LIMIT 10                          -- keep top 10 only
"""  # SQL query for question 5

print("\nSQL Query:")  # label the query
print(q5_sql)  # print query for learning

try:  # try block for this question
    q5_result = pd.read_sql_query(q5_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q5_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 5: {e}")  # print what went wrong
    q5_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 6: Team wins per season (for heatmap) ───────────────────────────

print("\n--- Question 6: Team Wins Per Season ---")  # announce question 6

q6_sql = """
SELECT
    Season,                       -- the IPL season year
    winner,                       -- the team that won
    COUNT(*) AS wins              -- count wins for that team in that season
FROM matches
WHERE winner IS NOT NULL          -- exclude no-result matches
GROUP BY Season, winner           -- group by both season and team
ORDER BY Season, wins DESC        -- sort by season then by most wins
"""  # SQL query for question 6

print("\nSQL Query:")  # label the query
print(q6_sql)  # print query for learning

try:  # try block for this question
    q6_result = pd.read_sql_query(q6_sql, conn)  # run query and load results
    print("\nQuery Result (first 20 rows):")  # label results with note
    print(q6_result.head(20).to_string(index=False))  # print first 20 rows to avoid flooding
except Exception as e:  # catch query errors
    print(f"Error in Question 6: {e}")  # print what went wrong
    q6_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 7: Win percentage by team (min 30 matches) ─────────────────────

print("\n--- Question 7: Win Percentage by Team (min 30 matches) ---")  # announce question 7

q7_sql = """
WITH all_team_matches AS (
    -- combine team1 and team2 so we count every match a team appeared in
    SELECT team1 AS team FROM matches   -- team1 column gives one team per match
    UNION ALL                            -- use UNION ALL to keep duplicates (both teams)
    SELECT team2 AS team FROM matches   -- team2 column gives the other team per match
),
total_played AS (
    -- count how many total matches each team has played
    SELECT team, COUNT(*) AS total_matches
    FROM all_team_matches
    GROUP BY team                        -- one row per team
),
total_wins AS (
    -- count how many matches each team has won
    SELECT winner AS team, COUNT(*) AS wins
    FROM matches
    WHERE winner IS NOT NULL             -- skip no-result matches
    GROUP BY winner                      -- one row per winning team
)
SELECT
    tp.team,                             -- team name
    tp.total_matches,                    -- total matches played
    COALESCE(tw.wins, 0) AS wins,        -- wins (0 if team has never won)
    ROUND(
        COALESCE(tw.wins, 0) * 100.0 / tp.total_matches,  -- win percentage formula
        2                                -- round to 2 decimal places
    ) AS win_percentage
FROM total_played tp
LEFT JOIN total_wins tw ON tp.team = tw.team  -- left join keeps teams with 0 wins
WHERE tp.total_matches >= 30             -- only include teams with at least 30 matches
ORDER BY win_percentage DESC             -- sort highest win percentage first
"""  # SQL query for question 7

print("\nSQL Query:")  # label the query
print(q7_sql)  # print query for learning

try:  # try block for this question
    q7_result = pd.read_sql_query(q7_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q7_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 7: {e}")  # print what went wrong
    q7_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 8: Win percentage vs matches played (min 10 matches) ─────────────

print("\n--- Question 8: Win Percentage vs Matches Played (min 10 matches) ---")  # announce question 8

q8_sql = """
WITH all_team_matches AS (
    SELECT team1 AS team FROM matches   -- team1 column gives one team per match
    UNION ALL                            -- keep all rows from both columns
    SELECT team2 AS team FROM matches   -- team2 column gives the other team per match
),
total_played AS (
    SELECT team, COUNT(*) AS total_matches  -- count total matches per team
    FROM all_team_matches
    GROUP BY team
),
total_wins AS (
    SELECT winner AS team, COUNT(*) AS wins  -- count wins per team
    FROM matches
    WHERE winner IS NOT NULL
    GROUP BY winner
)
SELECT
    tp.team,                             -- team name
    tp.total_matches,                    -- total matches played
    COALESCE(tw.wins, 0) AS wins,        -- wins (0 if team never won)
    ROUND(
        COALESCE(tw.wins, 0) * 100.0 / tp.total_matches,  -- win percentage
        2
    ) AS win_percentage
FROM total_played tp
LEFT JOIN total_wins tw ON tp.team = tw.team
WHERE tp.total_matches >= 10             -- lower threshold to include newer/smaller teams
ORDER BY win_percentage DESC             -- sort by win percentage
"""  # SQL query for question 8

print("\nSQL Query:")  # label the query
print(q8_sql)  # print query for learning

try:  # try block for this question
    q8_result = pd.read_sql_query(q8_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q8_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 8: {e}")  # print what went wrong
    q8_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 9: Finals appearances per team ──────────────────────────────────

print("\n--- Question 9: Finals Appearances Per Team (Champion & Runner-up) ---")  # announce question 9
print("NOTE: This dataset has no match_type column, so the final is identified")  # explain approach
print("      as the LAST match of each season ordered by date.")  # continue explanation

q9_sql = """
WITH ranked_by_date AS (
    -- rank every match within its season, with the latest date ranked 1st
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY Season        -- reset rank for each season
            ORDER BY date DESC         -- latest date = rank 1 (the final)
        ) AS match_rank
    FROM matches
    WHERE winner IS NOT NULL           -- only include matches with a result
),
finals AS (
    -- keep only the last match of each season (the final)
    SELECT Season, team1, team2, winner
    FROM ranked_by_date
    WHERE match_rank = 1               -- rank 1 = the final
),
champions AS (
    -- the winner of the final is the champion (Position 1)
    SELECT winner AS team, 'Champion' AS position
    FROM finals
),
runners_up AS (
    -- the team that lost the final is the runner-up (Position 2)
    -- a team is the runner-up if they played in the final but did not win
    SELECT
        CASE
            WHEN team1 = winner THEN team2  -- if team1 won, team2 is runner-up
            ELSE team1                       -- otherwise team1 is runner-up
        END AS team,
        'Runner-up' AS position
    FROM finals
),
all_positions AS (
    -- combine champions and runners-up into one list
    SELECT team, position FROM champions
    UNION ALL
    SELECT team, position FROM runners_up
)
SELECT
    team,                                 -- team name
    SUM(CASE WHEN position = 'Champion' THEN 1 ELSE 0 END) AS champion_count,  -- times they won title
    SUM(CASE WHEN position = 'Runner-up' THEN 1 ELSE 0 END) AS runnerup_count, -- times they were runner-up
    COUNT(*) AS total_finals              -- total finals appearances
FROM all_positions
GROUP BY team
ORDER BY total_finals DESC, champion_count DESC  -- sort by most finals first, then most titles
"""  # SQL query for question 9

print("\nSQL Query:")  # label the query
print(q9_sql)  # print query for learning

try:  # try block for this question
    q9_result = pd.read_sql_query(q9_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q9_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 9: {e}")  # print what went wrong
    q9_result = pd.DataFrame()  # set empty dataframe so script continues

# ── Question 10: Most consistent top-4 finishes ──────────────────────────────

print("\n--- Question 10: Most Consistent Top-4 Finishing Teams ---")  # announce question 10
print("NOTE: Top 4 is identified by teams appearing in the last 4 matches of each season")  # explain approach
print("      (Qualifier 1, Eliminator, Qualifier 2, Final).")  # continue explanation

q10_sql = """
WITH ranked_by_date AS (
    -- rank every match within its season, latest date ranked first
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY Season
            ORDER BY date DESC         -- latest match = rank 1
        ) AS match_rank
    FROM matches
),
playoff_matches AS (
    -- the last 4 matches of each season are the playoff matches (top 4 stage)
    SELECT Season, team1, team2
    FROM ranked_by_date
    WHERE match_rank <= 4              -- keep only the last 4 matches per season
),
playoff_teams AS (
    -- get every team that appeared in a playoff match
    SELECT Season, team1 AS team FROM playoff_matches  -- team1 column
    UNION                                               -- UNION removes duplicates within same season
    SELECT Season, team2 AS team FROM playoff_matches  -- team2 column
)
SELECT
    team,                              -- team name
    COUNT(DISTINCT Season) AS top4_seasons  -- count unique seasons where they reached top 4
FROM playoff_teams
GROUP BY team
ORDER BY top4_seasons DESC             -- most consistent team first
"""  # SQL query for question 10

print("\nSQL Query:")  # label the query
print(q10_sql)  # print query for learning

try:  # try block for this question
    q10_result = pd.read_sql_query(q10_sql, conn)  # run query and load results
    print("\nQuery Result:")  # label results
    print(q10_result.to_string(index=False))  # print full table
except Exception as e:  # catch query errors
    print(f"Error in Question 10: {e}")  # print what went wrong
    q10_result = pd.DataFrame()  # set empty dataframe so script continues

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — CREATE CHARTS
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)  # blank line then separator
print("STEP 4: Creating charts...")  # announce step 4
print("=" * 60)  # separator

plt.style.use("seaborn-v0_8-whitegrid")  # apply the whitegrid style to all charts

# ── Chart 1: Top 10 teams by wins ───────────────────────────────────────────

print("\nCreating Chart 1: Top 10 Teams by Wins...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a figure 14 inches wide and 7 inches tall
    ax.barh(q1_result["winner"], q1_result["wins"], color="steelblue")  # horizontal bar chart in steel blue
    ax.set_xlabel("Number of Wins", fontsize=13)  # label the x axis
    ax.set_ylabel("Team", fontsize=13)  # label the y axis
    ax.set_title("Top 10 IPL Teams by Total Match Wins", fontsize=16, fontweight="bold")  # chart title
    ax.invert_yaxis()  # flip so the team with most wins appears at the top
    plt.tight_layout()  # adjust layout so nothing gets cut off
    plt.savefig("charts/01_team_wins.png", dpi=150)  # save the chart to the charts folder
    plt.close()  # close the figure to free up memory
    print("  Saved: charts/01_team_wins.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 1: {e}")  # print what went wrong

# ── Chart 2: Top 10 run scorers ──────────────────────────────────────────────

print("\nCreating Chart 2: Top 10 Run Scorers...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    ax.barh(q2_result["batsman"], q2_result["total_runs"], color="coral")  # horizontal bar in coral/orange
    ax.set_xlabel("Total Runs Scored", fontsize=13)  # label x axis
    ax.set_ylabel("Batsman", fontsize=13)  # label y axis
    ax.set_title("Top 10 Highest Run Scorers in IPL History", fontsize=16, fontweight="bold")  # title
    ax.invert_yaxis()  # flip so highest scorer is at top
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/02_top_run_scorers.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/02_top_run_scorers.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 2: {e}")  # print what went wrong

# ── Chart 3: Top 10 wicket takers ────────────────────────────────────────────

print("\nCreating Chart 3: Top 10 Wicket Takers...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    ax.barh(q3_result["bowler"], q3_result["wickets"], color="mediumseagreen")  # horizontal bar in green
    ax.set_xlabel("Total Wickets", fontsize=13)  # label x axis
    ax.set_ylabel("Bowler", fontsize=13)  # label y axis
    ax.set_title("Top 10 Wicket Takers in IPL History", fontsize=16, fontweight="bold")  # title
    ax.invert_yaxis()  # flip so most wickets at top
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/03_top_wicket_takers.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/03_top_wicket_takers.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 3: {e}")  # print what went wrong

# ── Chart 4: Top 10 batsmen by strike rate ───────────────────────────────────

print("\nCreating Chart 4: Top 10 Batsmen by Strike Rate...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    ax.barh(q4_result["batsman"], q4_result["strike_rate"], color="orchid")  # horizontal bar in purple/orchid
    ax.set_xlabel("Strike Rate (runs per 100 balls)", fontsize=13)  # label x axis
    ax.set_ylabel("Batsman", fontsize=13)  # label y axis
    ax.set_title("Top 10 Batsmen by Strike Rate (min 500 balls faced)", fontsize=16, fontweight="bold")  # title
    ax.invert_yaxis()  # flip so highest strike rate at top
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/04_best_strike_rates.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/04_best_strike_rates.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 4: {e}")  # print what went wrong

# ── Chart 5: Top 10 venues ───────────────────────────────────────────────────

print("\nCreating Chart 5: Top 10 Venues by Matches Hosted...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    ax.barh(q5_result["venue"], q5_result["matches_hosted"], color="goldenrod")  # horizontal bar in gold
    ax.set_xlabel("Number of Matches Hosted", fontsize=13)  # label x axis
    ax.set_ylabel("Venue", fontsize=13)  # label y axis
    ax.set_title("Top 10 IPL Venues by Matches Hosted", fontsize=16, fontweight="bold")  # title
    ax.invert_yaxis()  # flip so most-used venue at top
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/05_top_venues.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/05_top_venues.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 5: {e}")  # print what went wrong

# ── Chart 6: Heatmap of team wins per season ─────────────────────────────────

print("\nCreating Chart 6: Season Wins Heatmap...")  # announce this chart

try:  # try block for chart creation
    pivot = q6_result.pivot_table(  # reshape data so rows=teams, columns=seasons, values=wins
        index="winner",             # each row is a team
        columns="Season",           # each column is a season
        values="wins",              # cell values are win counts
        fill_value=0                # fill missing combinations with 0
    ).astype(int)  # convert floats to integers so the 'd' format code works in annotations
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    sns.heatmap(  # draw the heatmap using seaborn
        pivot,                      # the pivoted dataframe
        annot=True,                 # show the win count number inside each cell
        fmt="d",                    # format numbers as integers (no decimals)
        cmap="YlOrRd",              # color scheme: yellow to orange to red
        linewidths=0.5,             # thin lines between cells
        ax=ax                       # draw on our axes
    )
    ax.set_title("IPL Team Wins Per Season (Heatmap)", fontsize=16, fontweight="bold")  # title
    ax.set_xlabel("Season", fontsize=13)  # label x axis
    ax.set_ylabel("Team", fontsize=13)  # label y axis
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/06_season_heatmap.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/06_season_heatmap.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 6: {e}")  # print what went wrong

# ── Chart 7: Win percentage (green palette) ──────────────────────────────────

print("\nCreating Chart 7: Win Percentage by Team...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    colors = plt.cm.Greens(  # generate shades of green for each bar
        [0.4 + 0.6 * i / max(len(q7_result) - 1, 1) for i in range(len(q7_result))]  # evenly spread shades
    )
    ax.barh(q7_result["team"], q7_result["win_percentage"], color=colors)  # horizontal bar with green shades
    ax.set_xlabel("Win Percentage (%)", fontsize=13)  # label x axis
    ax.set_ylabel("Team", fontsize=13)  # label y axis
    ax.set_title("IPL Team Win Percentage (min 30 matches played)", fontsize=16, fontweight="bold")  # title
    ax.invert_yaxis()  # flip so highest win percentage at top
    for i, (pct, team) in enumerate(zip(q7_result["win_percentage"], q7_result["team"])):  # loop through each bar
        ax.text(pct + 0.3, i, f"{pct}%", va="center", fontsize=10)  # add percentage label at end of bar
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/07_win_percentage.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/07_win_percentage.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 7: {e}")  # print what went wrong

# ── Chart 8: Bubble chart — win % vs matches played ─────────────────────────

print("\nCreating Chart 8: Win Percentage vs Matches Played (bubble chart)...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    bubble_sizes = q8_result["win_percentage"] * 20  # scale win percentage up to make visible bubble sizes
    scatter = ax.scatter(  # draw the bubble chart as a scatter plot with sized markers
        q8_result["total_matches"],   # x axis = total matches played
        q8_result["win_percentage"],  # y axis = win percentage
        s=bubble_sizes,               # bubble size = scaled win percentage
        alpha=0.7,                    # slight transparency so overlapping bubbles are visible
        c=q8_result["win_percentage"],  # color each bubble by win percentage
        cmap="RdYlGn",                # red for low win %, green for high win %
        edgecolors="grey",            # grey border around each bubble
        linewidths=0.8                # thin border width
    )
    for _, row in q8_result.iterrows():  # loop through each team row
        ax.annotate(  # add a text label for each team bubble
            row["team"],              # the team name to display
            (row["total_matches"], row["win_percentage"]),  # position of the bubble
            fontsize=8,               # small font so labels fit
            ha="center",              # centre-align the text horizontally
            va="bottom",              # place text just above the bubble
            xytext=(0, 6),            # offset text 6 points above the point
            textcoords="offset points"  # offset is in points (screen units)
        )
    plt.colorbar(scatter, ax=ax, label="Win Percentage (%)")  # add color legend on the side
    ax.set_xlabel("Total Matches Played", fontsize=13)  # label x axis
    ax.set_ylabel("Win Percentage (%)", fontsize=13)  # label y axis
    ax.set_title("Win Percentage vs Matches Played (min 10 matches)", fontsize=16, fontweight="bold")  # title
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/08_win_percentage_vs_matches.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/08_win_percentage_vs_matches.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 8: {e}")  # print what went wrong

# ── Chart 9: Stacked bar — finals appearances ────────────────────────────────

print("\nCreating Chart 9: Finals Appearances per Team...")  # announce this chart

try:  # try block for chart creation
    q9_plot = q9_result.set_index("team")  # use team name as the row index for easy plotting
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    q9_plot[["champion_count", "runnerup_count"]].plot(  # plot champion and runner-up counts as stacked bars
        kind="barh",                  # horizontal bar chart
        stacked=True,                 # stack champion and runner-up bars together
        color=["gold", "silver"],     # gold for champions, silver for runners-up
        ax=ax,                        # draw on our axes
        edgecolor="grey",             # grey border on each bar segment
        linewidth=0.6                 # thin border
    )
    ax.set_xlabel("Number of Finals Appearances", fontsize=13)  # label x axis
    ax.set_ylabel("Team", fontsize=13)  # label y axis
    ax.set_title("IPL Finals Appearances per Team\n(Gold = Champion, Silver = Runner-up)", fontsize=16, fontweight="bold")  # title
    ax.invert_yaxis()  # flip so team with most finals at top
    ax.legend(["Champion (1st)", "Runner-up (2nd)"], loc="lower right")  # add legend
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/09_team_finishing_positions.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/09_team_finishing_positions.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 9: {e}")  # print what went wrong

# ── Chart 10: Top-4 consistency (purple palette) ─────────────────────────────

print("\nCreating Chart 10: Most Consistent Top-4 Teams...")  # announce this chart

try:  # try block for chart creation
    fig, ax = plt.subplots(figsize=(14, 7))  # create a 14x7 figure
    colors = plt.cm.Purples(  # generate shades of purple for each bar
        [0.4 + 0.6 * i / max(len(q10_result) - 1, 1) for i in range(len(q10_result))]  # evenly spread shades
    )
    ax.barh(q10_result["team"], q10_result["top4_seasons"], color=colors)  # horizontal bar with purple shades
    ax.set_xlabel("Number of Seasons Finishing in Top 4", fontsize=13)  # label x axis
    ax.set_ylabel("Team", fontsize=13)  # label y axis
    ax.set_title("Most Consistent IPL Teams — Top 4 Finishes Across All Seasons", fontsize=16, fontweight="bold")  # title
    ax.invert_yaxis()  # flip so most consistent team at top
    for i, (count, team) in enumerate(zip(q10_result["top4_seasons"], q10_result["team"])):  # loop through each bar
        ax.text(count + 0.05, i, str(count), va="center", fontsize=11, fontweight="bold")  # add count label at end
    plt.tight_layout()  # prevent clipping
    plt.savefig("charts/10_most_consistent_top4.png", dpi=150)  # save chart
    plt.close()  # free memory
    print("  Saved: charts/10_most_consistent_top4.png")  # confirm saved
except Exception as e:  # catch chart errors
    print(f"Error creating Chart 10: {e}")  # print what went wrong

# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — PRINT INSIGHTS SUMMARY
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)  # blank line then separator
print("STEP 5: Insights Summary")  # announce step 5
print("=" * 60)  # separator

try:  # try block so a missing result doesn't crash the summary
    most_wins_team = q1_result.iloc[0]["winner"]  # get name of team with most wins
    most_wins_count = int(q1_result.iloc[0]["wins"])  # get the win count as integer
except Exception:  # if q1 result is missing
    most_wins_team, most_wins_count = "N/A", 0  # use placeholder values

try:  # try block for run scorer summary
    top_scorer = q2_result.iloc[0]["batsman"]  # get name of highest run scorer
    top_scorer_runs = int(q2_result.iloc[0]["total_runs"])  # get their total runs
except Exception:  # if q2 result is missing
    top_scorer, top_scorer_runs = "N/A", 0  # placeholder

try:  # try block for wicket taker summary
    top_wickets = q3_result.iloc[0]["bowler"]  # get name of highest wicket taker
    top_wickets_count = int(q3_result.iloc[0]["wickets"])  # get their wicket count
except Exception:  # if q3 result is missing
    top_wickets, top_wickets_count = "N/A", 0  # placeholder

try:  # try block for strike rate summary
    best_sr_player = q4_result.iloc[0]["batsman"]  # get name of batsman with best strike rate
    best_sr_value = float(q4_result.iloc[0]["strike_rate"])  # get their strike rate
except Exception:  # if q4 result is missing
    best_sr_player, best_sr_value = "N/A", 0.0  # placeholder

try:  # try block for venue summary
    top_venue = q5_result.iloc[0]["venue"]  # get name of most-used venue
    top_venue_count = int(q5_result.iloc[0]["matches_hosted"])  # get match count
except Exception:  # if q5 result is missing
    top_venue, top_venue_count = "N/A", 0  # placeholder

try:  # try block for win percentage summary
    best_winpct_team = q7_result.iloc[0]["team"]  # team with highest win percentage
    best_winpct_value = float(q7_result.iloc[0]["win_percentage"])  # their win percentage
except Exception:  # if q7 result is missing
    best_winpct_team, best_winpct_value = "N/A", 0.0  # placeholder

try:  # try block for most efficient team (high win % with fewer matches)
    most_efficient = q8_result.iloc[0]["team"]  # top team by win percentage among min-10 matches
    most_efficient_pct = float(q8_result.iloc[0]["win_percentage"])  # their win percentage
    most_efficient_matches = int(q8_result.iloc[0]["total_matches"])  # number of matches they played
except Exception:  # if q8 result is missing
    most_efficient, most_efficient_pct, most_efficient_matches = "N/A", 0.0, 0  # placeholder

try:  # try block for finals appearances summary
    most_finals_team = q9_result.iloc[0]["team"]  # team with most finals appearances
    most_finals_count = int(q9_result.iloc[0]["total_finals"])  # their finals count
except Exception:  # if q9 result is missing
    most_finals_team, most_finals_count = "N/A", 0  # placeholder

try:  # try block for top-4 consistency summary
    most_consistent_team = q10_result.iloc[0]["team"]  # most consistent top-4 team
    most_consistent_count = int(q10_result.iloc[0]["top4_seasons"])  # their top-4 season count
except Exception:  # if q10 result is missing
    most_consistent_team, most_consistent_count = "N/A", 0  # placeholder

print("\n  IPL Performance Dashboard — Key Insights")  # section header
print("  " + "-" * 45)  # decorative line
print(f"  Most successful team           : {most_wins_team} with {most_wins_count} wins")  # Q1 insight
print(f"  Highest run scorer             : {top_scorer} with {top_scorer_runs} runs")  # Q2 insight
print(f"  Highest wicket taker           : {top_wickets} with {top_wickets_count} wickets")  # Q3 insight
print(f"  Best strike rate               : {best_sr_player} ({best_sr_value}) — min 500 balls")  # Q4 insight
print(f"  Most used venue                : {top_venue} with {top_venue_count} matches")  # Q5 insight
print(f"  Highest win % (min 30 matches) : {best_winpct_team} with {best_winpct_value}%")  # Q7 insight
print(f"  Most efficient team            : {most_efficient} — {most_efficient_pct}% in {most_efficient_matches} matches")  # Q8 insight
print(f"  Most finals appearances        : {most_finals_team} with {most_finals_count} finals")  # Q9 insight
print(f"  Most consistent top-4 team     : {most_consistent_team} with {most_consistent_count} top-4 finishes")  # Q10 insight
print("  " + "-" * 45)  # decorative line
print("\nAll done! Charts saved in the charts/ folder.")  # final message

conn.close()  # close the database connection to release the file
