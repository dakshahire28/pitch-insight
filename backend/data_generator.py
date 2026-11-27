"""Reproducible, football-aware synthetic dataset generator (seed=42).

Generates coherent match, team, and player records across 2 competitions,
16 clubs, 272 unique players, and 3 seasons (816 player-season rows).
All entities and statistics are fictional and clearly marked as synthetic.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42

COMPETITIONS = {
    "Apex Premier": {
        "teams": [
            ("Northbridge FC", 1.28),
            ("Riverside United", 1.22),
            ("Stonegate City", 1.15),
            ("Redmont FC", 1.10),
            ("Sunhill Athletic", 1.04),
            ("Lakeshore Wanderers", 0.98),
            ("Crestwood Town", 0.93),
            ("Valley Albion", 0.88),
            ("Harbor City", 0.83),
            ("Ironvale Rovers", 0.78),
        ],
        "rounds": 2,
    },
    "Continental Shield": {
        "teams": [
            ("Valkyrie SC", 1.24),
            ("Olympia Sporting", 1.14),
            ("Solstice FC", 1.05),
            ("Meridian Athletic", 0.96),
            ("Cobalt Rangers", 0.89),
            ("Highland United", 0.82),
        ],
        "rounds": 2,
    },
}

SEASONS = ["2022/23", "2023/24", "2024/25"]
SQUAD_TEMPLATE = {"GK": 2, "DEF": 6, "MID": 5, "FWD": 4}  # 17 players/club

NATIONALITIES = [
    "England", "Spain", "France", "Germany", "Brazil", "Argentina",
    "Portugal", "Netherlands", "Italy", "Nigeria", "Japan", "India",
    "Belgium", "Croatia", "Morocco", "Colombia",
]

FIRST_NAMES = [
    "Mateo", "Lucas", "Noah", "Kai", "Rohan", "Diego", "Omar", "Leon",
    "Ethan", "Hugo", "Samuel", "Ivan", "Arjun", "Felix", "Tariq", "Jonas",
    "Rafael", "Elias", "Soren", "Marco", "Julian", "Liam", "Timo", "Bastian",
    "Aarav", "Victor", "Gabriel", "Yuki", "Kofi", "Tomas",
]

LAST_NAMES = [
    "Silva", "Garcia", "Muller", "Rossi", "Okafor", "Tanaka", "Dubois",
    "Santos", "Novak", "Patel", "Costa", "Fischer", "Reyes", "Andersen",
    "Moreau", "Khan", "Ferrari", "Mendes", "Kovac", "Alvarez", "Varga",
    "Lindqvist", "Bauer", "Diallo", "Fernandes", "Nakamura", "Sterling",
    "Haddad", "Moreira", "Sato",
]


def _minmax(s: pd.Series) -> pd.Series:
    rng = s.max() - s.min()
    return (s - s.min()) / rng if rng > 0 else pd.Series(0.0, index=s.index)


def _season_start_year(season: str) -> int:
    return int(season.split("/")[0])


def generate_all(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate coherent matches, teams, and player-season DataFrames."""
    rng = np.random.default_rng(seed)

    # 1. Build stable player profiles across seasons
    profiles: list[dict] = []
    seen_names: dict[str, int] = {}
    pid = 1
    team_id_map: dict[str, int] = {}
    tid = 1

    for comp_name, comp_cfg in COMPETITIONS.items():
        for team_name, team_strength in comp_cfg["teams"]:
            team_id_map[team_name] = tid
            tid += 1
            for pos, count in SQUAD_TEMPLATE.items():
                for slot in range(count):
                    raw_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
                    seen_names[raw_name] = seen_names.get(raw_name, 0) + 1
                    player_name = raw_name if seen_names[raw_name] == 1 else f"{raw_name} {seen_names[raw_name]}"

                    # Starter bias for first slots
                    starter_bias = 1.15 if slot < (1 if pos == "GK" else 4 if pos == "DEF" else 3 if pos == "MID" else 2) else 0.78
                    skill = float(np.clip(rng.normal(team_strength * starter_bias, 0.16), 0.55, 1.55))
                    profiles.append({
                        "player_id": pid,
                        "player_name": player_name,
                        "base_team": team_name,
                        "competition": comp_name,
                        "position": pos,
                        "nationality": str(rng.choice(NATIONALITIES)),
                        "age0": int(rng.integers(18, 33)),
                        "skill": skill,
                        "starter_tier": slot,
                    })
                    pid += 1

    # 2. Simulate round-robin matches per competition & season
    match_rows: list[dict] = []
    match_id = 1
    for season_idx, season in enumerate(SEASONS):
        start_dt = date(_season_start_year(season), 8, 12)
        for comp_name, comp_cfg in COMPETITIONS.items():
            teams = comp_cfg["teams"]
            n_teams = len(teams)
            # Slight season-to-season form drift
            strength_map = {
                t: float(np.clip(s * rng.normal(1.0, 0.06), 0.72, 1.38))
                for t, s in teams
            }
            # Double round robin schedule
            pairings = []
            for i in range(n_teams):
                for j in range(i + 1, n_teams):
                    pairings.append((teams[i][0], teams[j][0]))
                    pairings.append((teams[j][0], teams[i][0]))
            rng.shuffle(pairings)

            matches_per_day = n_teams // 2
            for idx, (home, away) in enumerate(pairings):
                matchday = (idx // matches_per_day) + 1
                m_date = start_dt + timedelta(days=matchday * 7 + int(rng.integers(0, 3)))
                hs, aws = strength_map[home], strength_map[away]

                home_xg = float(np.clip(rng.gamma(shape=2.6, scale=0.58 * (hs / aws) ** 0.7 + 0.15), 0.25, 4.4))
                away_xg = float(np.clip(rng.gamma(shape=2.3, scale=0.52 * (aws / hs) ** 0.7 + 0.12), 0.20, 3.9))

                home_goals = int(rng.poisson(home_xg))
                away_goals = int(rng.poisson(away_xg))
                home_shots = max(home_goals, int(round(home_xg * rng.uniform(6.8, 10.2) + rng.integers(1, 5))))
                away_shots = max(away_goals, int(round(away_xg * rng.uniform(6.8, 10.2) + rng.integers(1, 5))))
                home_poss = float(np.clip(50 + (hs - aws) * 22 + rng.normal(0, 5.5), 31, 71))
                away_poss = round(100.0 - home_poss, 1)

                match_rows.append({
                    "match_id": match_id,
                    "season": season,
                    "competition": comp_name,
                    "matchday": matchday,
                    "date": m_date.isoformat(),
                    "home_team": home,
                    "away_team": away,
                    "home_goals": home_goals,
                    "away_goals": away_goals,
                    "home_xg": round(home_xg, 2),
                    "away_xg": round(away_xg, 2),
                    "home_shots": home_shots,
                    "away_shots": away_shots,
                    "home_possession": round(home_poss, 1),
                    "away_possession": away_poss,
                })
                match_id += 1

    matches_df = pd.DataFrame(match_rows)

    # 3. Aggregate team-season standings directly from matches_df
    team_rows: list[dict] = []
    for season in SEASONS:
        for comp_name, comp_cfg in COMPETITIONS.items():
            comp_matches = matches_df[
                (matches_df["season"] == season) & (matches_df["competition"] == comp_name)
            ]
            for team_name, _ in comp_cfg["teams"]:
                hm = comp_matches[comp_matches["home_team"] == team_name]
                am = comp_matches[comp_matches["away_team"] == team_name]
                mp = len(hm) + len(am)
                wins = int((hm["home_goals"] > hm["away_goals"]).sum() + (am["away_goals"] > am["home_goals"]).sum())
                draws = int((hm["home_goals"] == hm["away_goals"]).sum() + (am["away_goals"] == am["home_goals"]).sum())
                losses = mp - wins - draws
                gf = int(hm["home_goals"].sum() + am["away_goals"].sum())
                ga = int(hm["away_goals"].sum() + am["home_goals"].sum())
                xg_for = float(hm["home_xg"].sum() + am["away_xg"].sum())
                xg_against = float(hm["away_xg"].sum() + am["home_xg"].sum())
                cs = int((hm["away_goals"] == 0).sum() + (am["home_goals"] == 0).sum())
                poss_avg = float(
                    (hm["home_possession"].sum() + am["away_possession"].sum()) / max(mp, 1)
                )
                shots_for = int(hm["home_shots"].sum() + am["away_shots"].sum())
                shots_against = int(hm["away_shots"].sum() + am["home_shots"].sum())

                team_rows.append({
                    "team_id": team_id_map[team_name],
                    "team": team_name,
                    "competition": comp_name,
                    "season": season,
                    "matches_played": mp,
                    "wins": wins,
                    "draws": draws,
                    "losses": losses,
                    "goals_scored": gf,
                    "goals_conceded": ga,
                    "goal_difference": gf - ga,
                    "points": wins * 3 + draws,
                    "xg_for": round(xg_for, 2),
                    "xg_against": round(xg_against, 2),
                    "clean_sheets": cs,
                    "possession_avg": round(poss_avg, 1),
                    "shots_for": shots_for,
                    "shots_against": shots_against,
                })

    teams_df = pd.DataFrame(team_rows)

    # 4. Generate player-season rows reconciled with team match totals
    profiles_df = pd.DataFrame(profiles)
    team_lookup = teams_df.set_index(["team", "season"]).to_dict("index")
    player_rows: list[dict] = []

    # Pre-assign player team per season (occasional same-competition transfer across seasons)
    player_team_by_season: dict[tuple[int, str], str] = {}
    for _, prof in profiles_df.iterrows():
        cur_team = prof["base_team"]
        comp_teams = [t for t, _ in COMPETITIONS[prof["competition"]]["teams"]]
        for s_idx, season in enumerate(SEASONS):
            if s_idx > 0 and rng.random() < 0.08:
                others = [t for t in comp_teams if t != cur_team]
                cur_team = str(rng.choice(others))
            player_team_by_season[(int(prof["player_id"]), season)] = cur_team

    for season_idx, season in enumerate(SEASONS):
        for comp_name, comp_cfg in COMPETITIONS.items():
            for team_name, _ in comp_cfg["teams"]:
                t_stats = team_lookup[(team_name, season)]
                team_mp = int(t_stats["matches_played"])
                team_goals = int(t_stats["goals_scored"])
                team_conceded = int(t_stats["goals_conceded"])
                team_cs = int(t_stats["clean_sheets"])
                team_xg = float(t_stats["xg_for"])
                team_shots = int(t_stats["shots_for"])
                team_shots_against = int(t_stats["shots_against"])
                team_poss = float(t_stats["possession_avg"])

                squad = profiles_df[
                    profiles_df["player_id"].apply(
                        lambda pid_val: player_team_by_season[(int(pid_val), season)] == team_name
                    )
                ].copy()
                if squad.empty:
                    continue

                # Playing time allocation per squad member
                squad_records = []
                for _, p in squad.iterrows():
                    pos = p["position"]
                    tier = int(p["starter_tier"])
                    if pos == "GK":
                        base_share = 0.85 if tier == 0 else 0.15
                    elif pos == "DEF":
                        base_share = 0.84 if tier < 4 else 0.36
                    elif pos == "MID":
                        base_share = 0.84 if tier < 3 else 0.45
                    else:
                        base_share = 0.84 if tier < 2 else 0.42

                    mp = int(np.clip(round(team_mp * rng.uniform(base_share * 0.72, min(1.0, base_share * 1.18))), 1, team_mp))
                    starts = int(np.clip(round(mp * rng.uniform(0.65 if base_share > 0.6 else 0.28, 0.98)), 0, mp))
                    avg_mins = rng.uniform(76, 89) if starts >= mp * 0.6 else rng.uniform(28, 62)
                    minutes = int(np.clip(round(mp * avg_mins), mp * 12, mp * 90))
                    squad_records.append({
                        **p.to_dict(),
                        "matches_played": mp,
                        "starts": starts,
                        "minutes_played": minutes,
                    })

                sq = pd.DataFrame(squad_records)
                # Allocate team goals across outfield players weighted by position & skill & minutes
                goal_weights = sq.apply(
                    lambda r: (
                        (0.0 if r["position"] == "GK" else 0.9 if r["position"] == "DEF" else 3.2 if r["position"] == "MID" else 8.0)
                        * (r["skill"] ** 1.4)
                        * (r["minutes_played"] / max(team_mp * 90, 1))
                    ),
                    axis=1,
                ).to_numpy()
                if goal_weights.sum() == 0:
                    goal_weights = np.ones(len(sq))
                goal_probs = goal_weights / goal_weights.sum()
                allocated_goals = rng.multinomial(team_goals, goal_probs)

                # Assists (~74% of team goals have an assist)
                total_assists = int(round(team_goals * rng.uniform(0.68, 0.80)))
                assist_weights = sq.apply(
                    lambda r: (
                        (0.05 if r["position"] == "GK" else 1.3 if r["position"] == "DEF" else 4.6 if r["position"] == "MID" else 3.4)
                        * (r["skill"] ** 1.25)
                        * (r["minutes_played"] / max(team_mp * 90, 1))
                    ),
                    axis=1,
                ).to_numpy()
                assist_probs = assist_weights / assist_weights.sum()
                allocated_assists = rng.multinomial(total_assists, assist_probs)

                # Allocate team shots (respecting >= goals)
                extra_shots = max(0, team_shots - team_goals)
                shot_weights = sq.apply(
                    lambda r: (
                        (0.02 if r["position"] == "GK" else 1.1 if r["position"] == "DEF" else 3.4 if r["position"] == "MID" else 6.8)
                        * r["skill"]
                        * (r["minutes_played"] / max(team_mp * 90, 1))
                    ),
                    axis=1,
                ).to_numpy()
                shot_probs = shot_weights / shot_weights.sum()
                allocated_shots = allocated_goals + rng.multinomial(extra_shots, shot_probs)

                # Allocate team xG coherently with shots and goals
                raw_xg = allocated_shots * rng.uniform(0.075, 0.145, size=len(sq)) + allocated_goals * 0.18
                xg_scale = team_xg / raw_xg.sum() if raw_xg.sum() > 0 else 1.0
                allocated_xg = np.round(raw_xg * xg_scale, 2)

                # GK saves / goals conceded / clean sheets
                gk_mask = sq["position"] == "GK"
                gk_mins = sq.loc[gk_mask, "minutes_played"].sum()

                for idx_i, (_, row) in enumerate(sq.iterrows()):
                    pos = row["position"]
                    mp = int(row["matches_played"])
                    mins = int(row["minutes_played"])
                    load = mins / max(team_mp * 90, 1)
                    skill = float(row["skill"])

                    goals = int(allocated_goals[idx_i])
                    assists = int(allocated_assists[idx_i])
                    shots = int(allocated_shots[idx_i])
                    xg = float(allocated_xg[idx_i])

                    # Shots on target: goals <= sot <= shots
                    if shots > goals:
                        sot_rate = 0.44 if pos == "FWD" else 0.38 if pos == "MID" else 0.30
                        sot = goals + int(rng.binomial(shots - goals, sot_rate))
                    else:
                        sot = goals

                    # Passing (scaled by team possession and position)
                    poss_factor = team_poss / 50.0
                    pass_base = {"GK": 26, "DEF": 54, "MID": 62, "FWD": 30}[pos]
                    passes_att = max(5, int(rng.poisson(pass_base * (mins / 90.0) * poss_factor)))
                    p_acc_target = {"GK": 74.0, "DEF": 85.0, "MID": 87.0, "FWD": 78.5}[pos] + (skill - 1.0) * 5.5
                    p_acc_target = float(np.clip(rng.normal(p_acc_target, 2.8), 58.0, 95.0))
                    passes_comp = int(np.clip(round(passes_att * p_acc_target / 100.0), 0, passes_att))

                    prog_ratio = {"GK": 0.08, "DEF": 0.12, "MID": 0.16, "FWD": 0.11}[pos]
                    prog_att = max(0, int(round(passes_att * rng.uniform(prog_ratio * 0.75, prog_ratio * 1.25))))
                    prog_acc = float(np.clip(p_acc_target - rng.uniform(6.0, 13.0), 42.0, 92.0))
                    prog_comp = int(np.clip(round(prog_att * prog_acc / 100.0), 0, prog_att))

                    long_passes = int(rng.poisson({"GK": 9.0, "DEF": 5.5, "MID": 4.2, "FWD": 1.2}[pos] * (mins / 90.0)))
                    crosses = int(rng.poisson({"GK": 0.0, "DEF": 1.4, "MID": 2.3, "FWD": 1.9}[pos] * (mins / 90.0)))

                    key_passes = max(assists, int(rng.poisson({"GK": 0.1, "DEF": 0.6, "MID": 1.9, "FWD": 1.4}[pos] * skill * (mins / 90.0))))
                    xa = round(float(np.clip(key_passes * rng.uniform(0.08, 0.16) + assists * 0.22, 0.0, key_passes * 0.45 + 0.5)), 2)

                    # Defensive
                    tackles = int(rng.poisson({"GK": 0.1, "DEF": 2.4, "MID": 2.1, "FWD": 0.7}[pos] * (mins / 90.0)))
                    tackle_win_p = float(np.clip(0.58 + (skill - 1.0) * 0.12, 0.40, 0.82))
                    tackles_won = int(rng.binomial(tackles, tackle_win_p)) if tackles > 0 else 0
                    interceptions = int(rng.poisson({"GK": 0.1, "DEF": 1.7, "MID": 1.3, "FWD": 0.35}[pos] * (mins / 90.0)))
                    recoveries = int(rng.poisson({"GK": 1.5, "DEF": 5.2, "MID": 6.1, "FWD": 2.4}[pos] * (mins / 90.0)))
                    blocks = int(rng.poisson({"GK": 0.0, "DEF": 1.1, "MID": 0.5, "FWD": 0.2}[pos] * (mins / 90.0)))
                    clearances = int(rng.poisson({"GK": 0.7, "DEF": 3.8, "MID": 0.9, "FWD": 0.3}[pos] * (mins / 90.0)))
                    aerial_duels = int(rng.poisson({"GK": 0.6, "DEF": 3.4, "MID": 1.9, "FWD": 2.6}[pos] * (mins / 90.0)))
                    aerial_p = float(np.clip({"GK": 0.78, "DEF": 0.58, "MID": 0.48, "FWD": 0.45}[pos] + (skill - 1.0) * 0.1, 0.25, 0.90))
                    aerial_won = int(rng.binomial(aerial_duels, aerial_p)) if aerial_duels > 0 else 0

                    # Goalkeeping
                    if pos == "GK":
                        gk_share = mins / max(gk_mins, 1)
                        goals_conc = int(round(team_conceded * gk_share))
                        shots_faced = goals_conc + int(rng.poisson(max(1.0, (team_shots_against * 0.42 - team_conceded) * gk_share + 2.2 * (mins / 90.0))))
                        saves = max(0, shots_faced - goals_conc)
                        cs = int(np.clip(round(team_cs * gk_share), 0, mp))
                    else:
                        goals_conc = 0
                        shots_faced = 0
                        saves = 0
                        cs = int(np.clip(round(team_cs * (mp / max(team_mp, 1))), 0, mp)) if pos == "DEF" else 0

                    yellow = int(np.clip(rng.poisson({"GK": 0.04, "DEF": 0.19, "MID": 0.17, "FWD": 0.11}[pos] * mp), 0, 12))
                    red = int(np.clip(rng.binomial(1, 0.045 * load), 0, 2))

                    player_rows.append({
                        "player_id": int(row["player_id"]),
                        "player_name": row["player_name"],
                        "team": team_name,
                        "competition": comp_name,
                        "season": season,
                        "position": pos,
                        "age": int(row["age0"]) + season_idx,
                        "nationality": row["nationality"],
                        "matches_played": mp,
                        "starts": int(row["starts"]),
                        "minutes_played": mins,
                        "goals": goals,
                        "assists": assists,
                        "shots": shots,
                        "shots_on_target": sot,
                        "xg": xg,
                        "xa": xa,
                        "key_passes": key_passes,
                        "passes_completed": passes_comp,
                        "passes_attempted": passes_att,
                        "progressive_passes": prog_att,
                        "progressive_passes_completed": prog_comp,
                        "long_passes": long_passes,
                        "crosses": crosses,
                        "tackles": tackles,
                        "tackles_won": tackles_won,
                        "interceptions": interceptions,
                        "recoveries": recoveries,
                        "blocks": blocks,
                        "clearances": clearances,
                        "aerial_duels": aerial_duels,
                        "aerial_duels_won": aerial_won,
                        "saves": saves,
                        "shots_faced": shots_faced,
                        "clean_sheets": cs,
                        "goals_conceded": goals_conc,
                        "yellow_cards": yellow,
                        "red_cards": red,
                    })

    players_df = pd.DataFrame(player_rows)

    # Compute transparent position-aware composite rating (5.0 - 9.5)
    p90_factor = 90.0 / players_df["minutes_played"].clip(lower=90)
    g90 = players_df["goals"] * p90_factor
    a90 = players_df["assists"] * p90_factor
    kp90 = players_df["key_passes"] * p90_factor
    def90 = (players_df["tackles"] + players_df["interceptions"] + players_df["clearances"]) * p90_factor
    pass_acc = (players_df["passes_completed"] / players_df["passes_attempted"].clip(lower=1)) * 100.0
    save_pct = np.where(
        players_df["shots_faced"] > 0,
        players_df["saves"] / players_df["shots_faced"].clip(lower=1) * 100.0,
        0.0,
    )

    # Position-specific blend so GK/DEF/MID/FWD ratings reflect their actual role
    raw_score = np.zeros(len(players_df), dtype=float)
    pos_series = players_df["position"]
    mins_norm = _minmax(players_df["minutes_played"])

    fwd_mask = pos_series == "FWD"
    mid_mask = pos_series == "MID"
    def_mask = pos_series == "DEF"
    gk_mask = pos_series == "GK"

    raw_score[fwd_mask] = (
        0.40 * _minmax(g90[fwd_mask])
        + 0.22 * _minmax(a90[fwd_mask])
        + 0.16 * _minmax(kp90[fwd_mask])
        + 0.10 * _minmax(pass_acc[fwd_mask])
        + 0.12 * mins_norm[fwd_mask]
    )
    raw_score[mid_mask] = (
        0.22 * _minmax(g90[mid_mask])
        + 0.25 * _minmax(a90[mid_mask])
        + 0.23 * _minmax(kp90[mid_mask])
        + 0.18 * _minmax(pass_acc[mid_mask])
        + 0.12 * _minmax(def90[mid_mask])
    )
    raw_score[def_mask] = (
        0.38 * _minmax(def90[def_mask])
        + 0.22 * _minmax(pass_acc[def_mask])
        + 0.18 * _minmax(players_df.loc[def_mask, "clean_sheets"])
        + 0.10 * _minmax(a90[def_mask])
        + 0.12 * mins_norm[def_mask]
    )
    raw_score[gk_mask] = (
        0.40 * _minmax(pd.Series(save_pct[gk_mask], index=players_df.index[gk_mask]))
        + 0.28 * _minmax(players_df.loc[gk_mask, "clean_sheets"])
        + 0.16 * _minmax(pass_acc[gk_mask])
        + 0.16 * mins_norm[gk_mask]
    )

    players_df["rating"] = (5.3 + pd.Series(raw_score).clip(0, 1) * 4.0).round(2)
    return players_df, teams_df, matches_df


def write_raw_datasets(out_dir: Path, seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    out_dir.mkdir(parents=True, exist_ok=True)
    players_df, teams_df, matches_df = generate_all(seed=seed)
    players_df.to_csv(out_dir / "players_raw.csv", index=False)
    teams_df.to_csv(out_dir / "teams_raw.csv", index=False)
    matches_df.to_csv(out_dir / "matches_raw.csv", index=False)
    return players_df, teams_df, matches_df


if __name__ == "__main__":
    raw_dir = Path(__file__).resolve().parent.parent / "data" / "raw"
    p, t, m = write_raw_datasets(raw_dir)
    print(f"Generated synthetic datasets in {raw_dir}:")
    print(f"  players_raw.csv: {len(p)} rows, {p['player_id'].nunique()} unique players")
    print(f"  teams_raw.csv:   {len(t)} rows, {t['team'].nunique()} unique teams")
    print(f"  matches_raw.csv: {len(m)} rows across {m['season'].nunique()} seasons")
