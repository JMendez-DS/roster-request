import requests
import pandas as pd
import os
from datetime import datetime

DEFAULT_TEAM = "EDM" 
SEASON = "20252026"

def fetch_team_roster_stats(team_abbrev):
    os.makedirs('team_data', exist_ok=True)
    
    url = f"https://api-web.nhle.com/v1/club-stats/{team_abbrev}/now"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print(f"Error: Team {team_abbrev} not found ({response.status_code})")
            return
        data = response.json()
    except Exception as e:
        print(f"Connection error: {e}")
        return

    skaters = data.get('skaters', [])
    report_rows = []

    for player in skaters:
        first_name = player.get('firstName', {}).get('default', '')
        last_name = player.get('lastName', {}).get('default', '')
        
        row = {
            "Player Name": f"{first_name} {last_name}",
            "Position": player.get('positionCode'),
            "Games Played": player.get('gamesPlayed'),
            "Goals": player.get('goals'),
            "Assists": player.get('assists'),
            "Points": player.get('points'),
            "Shooting %": player.get('shootingPctg', 0) * 100  # Convert to percentage
        }
        report_rows.append(row)

    if report_rows:
        df = pd.DataFrame(report_rows)
        df = df.sort_values(by="Points", ascending=False)
        
        filename = f"{team_abbrev}_stats_{datetime.now().strftime('%Y%m%d')}.csv"
        save_path = os.path.join('team_data', filename)
        
        df.to_csv(save_path, index=False)
        print(f"Report generated for {team_abbrev}: {len(report_rows)} players processed.")
        print(f"File saved at: {save_path}")
    else:
        print("No player data found.")

if __name__ == "__main__":
    user_input = input("Enter team abbreviation (e.g., CHI) or press Enter for EDM: ").strip().upper()
    
    target_team = user_input if user_input else DEFAULT_TEAM
    fetch_team_roster_stats(target_team)