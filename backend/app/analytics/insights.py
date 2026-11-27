"""Dynamic, evidence-based analytical insight generation engine."""
import pandas as pd

from app.analytics.metrics import aggregate_players, aggregate_teams, safe_div
from app.analytics.statistics import linear_regression_summary
from app.config import DEFAULT_MIN_ELIGIBLE_MINUTES


def generate_insights(
    players_df: pd.DataFrame,
    teams_df: pd.DataFrame,
    min_minutes: int = DEFAULT_MIN_ELIGIBLE_MINUTES,
) -> dict:
    """Generate structured, non-causal insights directly from filtered data."""
    if players_df.empty:
        return {"min_minutes": min_minutes, "sample_size": 0, "insights": []}

    agg_p = aggregate_players(players_df)
    eligible = agg_p[agg_p["minutes_played"] >= min_minutes]
    fallback_note = ""
    if eligible.empty:
        eligible = agg_p
        fallback_note = f" (fallback to all {len(agg_p)} players because none met {min_minutes} mins)"

    insights = []

    # 1. Top Goal Scorer
    top_scorer = agg_p.sort_values(["goals", "goals_p90", "minutes_played"], ascending=False).iloc[0]
    insights.append({
        "id": "top-scorer",
        "category": "Attacking Leaders",
        "severity": "highlight",
        "title": f"Top Goal Scorer: {top_scorer['player_name']}",
        "metric": f"{int(top_scorer['goals'])} goals",
        "observation": (
            f"{top_scorer['player_name']} ({top_scorer['team']}, {top_scorer['position']}) leads the filtered cohort "
            f"with {int(top_scorer['goals'])} goals in {int(top_scorer['minutes_played']):,} minutes "
            f"({top_scorer['goals_p90']:.2f} goals/90, {top_scorer['xg']:.1f} xG)."
        ),
        "sample_context": f"Computed across {len(agg_p)} filtered players.",
    })

    # 2. Top Assist Provider
    top_assist = agg_p.sort_values(["assists", "assists_p90", "minutes_played"], ascending=False).iloc[0]
    insights.append({
        "id": "top-assister",
        "category": "Creativity",
        "severity": "highlight",
        "title": f"Top Assist Provider: {top_assist['player_name']}",
        "metric": f"{int(top_assist['assists'])} assists",
        "observation": (
            f"{top_assist['player_name']} ({top_assist['team']}, {top_assist['position']}) recorded "
            f"{int(top_assist['assists'])} assists ({top_assist['assists_p90']:.2f}/90) alongside "
            f"{int(top_assist['key_passes'])} key passes and {top_assist['xa']:.1f} xA."
        ),
        "sample_context": f"Computed across {len(agg_p)} filtered players.",
    })

    # 3. Best Goal Contributions / 90 among eligible players
    best_gc90 = eligible.sort_values(["goal_contributions_p90", "goal_contributions"], ascending=False).iloc[0]
    insights.append({
        "id": "best-gc-p90",
        "category": "Rate Efficiency",
        "severity": "positive",
        "title": f"Highest Goal Contributions/90: {best_gc90['player_name']}",
        "metric": f"{best_gc90['goal_contributions_p90']:.2f} G+A/90",
        "observation": (
            f"Among eligible players{fallback_note}, {best_gc90['player_name']} ({best_gc90['team']}, "
            f"{best_gc90['position']}) averages {best_gc90['goal_contributions_p90']:.2f} goal contributions per 90 "
            f"({int(best_gc90['goals'])}G + {int(best_gc90['assists'])}A in {int(best_gc90['minutes_played']):,} mins)."
        ),
        "sample_context": f"Eligibility threshold: ≥ {min_minutes} mins (n = {len(eligible)}).",
    })

    # 4. Most Efficient Shooter (min 15 shots & min_minutes)
    shooters = eligible[eligible["shots"] >= 15]
    if not shooters.empty:
        best_conv = shooters.sort_values(["shot_conversion", "goals"], ascending=False).iloc[0]
        insights.append({
            "id": "efficient-shooter",
            "category": "Finishing",
            "severity": "positive",
            "title": f"Most Clinical Shot Conversion: {best_conv['player_name']}",
            "metric": f"{best_conv['shot_conversion']:.1f}%",
            "observation": (
                f"{best_conv['player_name']} ({best_conv['team']}) converted {int(best_conv['goals'])} of "
                f"{int(best_conv['shots'])} shots ({best_conv['shot_conversion']:.1f}% conversion, "
                f"{best_conv['shooting_accuracy']:.1f}% on target)."
            ),
            "sample_context": f"Qualified shooters with ≥ {min_minutes} mins and ≥ 15 shots (n = {len(shooters)}).",
        })

    # 5. Finishing Overperformance & Underperformance vs xG
    outfield_el = eligible[eligible["position"] != "GK"]
    if not outfield_el.empty:
        over_xg = outfield_el.sort_values("goals_minus_xg", ascending=False).iloc[0]
        under_xg = outfield_el.sort_values("goals_minus_xg", ascending=True).iloc[0]
        insights.append({
            "id": "xg-overperformer",
            "category": "Expected Goals (xG)",
            "severity": "positive",
            "title": f"Highest xG Overperformance: {over_xg['player_name']}",
            "metric": f"+{over_xg['goals_minus_xg']:.2f} G-xG",
            "observation": (
                f"{over_xg['player_name']} ({over_xg['team']}) scored {int(over_xg['goals'])} goals from "
                f"{over_xg['xg']:.2f} xG (+{over_xg['goals_minus_xg']:.2f}). High positive variance can reflect "
                f"elite finishing skill or short-run shooting variance."
            ),
            "sample_context": f"Outfield players ≥ {min_minutes} mins (n = {len(outfield_el)}).",
        })
        if under_xg["goals_minus_xg"] < -0.5:
            insights.append({
                "id": "xg-underperformer",
                "category": "Expected Goals (xG)",
                "severity": "warning",
                "title": f"Largest xG Deficit: {under_xg['player_name']}",
                "metric": f"{under_xg['goals_minus_xg']:.2f} G-xG",
                "observation": (
                    f"{under_xg['player_name']} ({under_xg['team']}) generated {under_xg['xg']:.2f} xG from "
                    f"{int(under_xg['shots'])} shots but scored {int(under_xg['goals'])} goals ({under_xg['goals_minus_xg']:.2f}). "
                    f"Persistent high xG with low conversion often indicates volume chance-getting paired with finishing variance."
                ),
                "sample_context": f"Outfield players ≥ {min_minutes} mins (n = {len(outfield_el)}).",
            })

    # 6. Defensive Anchor
    if not outfield_el.empty:
        top_def = outfield_el.sort_values("defensive_actions_p90", ascending=False).iloc[0]
        insights.append({
            "id": "defensive-anchor",
            "category": "Defensive Impact",
            "severity": "info",
            "title": f"Highest Defensive Activity/90: {top_def['player_name']}",
            "metric": f"{top_def['defensive_actions_p90']:.2f} /90",
            "observation": (
                f"{top_def['player_name']} ({top_def['team']}, {top_def['position']}) leads eligible outfield players "
                f"with {top_def['defensive_actions_p90']:.2f} defensive actions per 90 "
                f"({int(top_def['tackles'])} tackles, {int(top_def['interceptions'])} interceptions, "
                f"{int(top_def['clearances'])} clearances, {int(top_def['blocks'])} blocks)."
            ),
            "sample_context": f"Outfield players ≥ {min_minutes} mins (n = {len(outfield_el)}).",
        })

    # 7. Team Attacking Output, Strongest Defense, and Squad Dependency
    t_agg = aggregate_teams(players_df, teams_df) if not teams_df.empty else pd.DataFrame()
    if not t_agg.empty:
        best_atk = t_agg.sort_values(["goals_per_match", "goals_scored"], ascending=False).iloc[0]
        best_def = t_agg.sort_values(["goals_conceded_per_match", "goals_conceded"], ascending=True).iloc[0]
        insights.append({
            "id": "team-attack",
            "category": "Team Profile",
            "severity": "highlight",
            "title": f"Highest Attacking Output: {best_atk['team']}",
            "metric": f"{best_atk['goals_per_match']:.2f} G/match",
            "observation": (
                f"{best_atk['team']} averaged {best_atk['goals_per_match']:.2f} goals per match "
                f"({int(best_atk['goals_scored'])} goals in {int(best_atk['matches_played'])} matches; "
                f"xG for: {best_atk['xg_for']:.1f}, attack efficiency: {best_atk['attack_efficiency']:.2f}x)."
            ),
            "sample_context": f"Evaluated across {len(t_agg)} filtered clubs.",
        })
        insights.append({
            "id": "team-defense",
            "category": "Team Profile",
            "severity": "info",
            "title": f"Tightest Defensive Record: {best_def['team']}",
            "metric": f"{best_def['goals_conceded_per_match']:.2f} GA/match",
            "observation": (
                f"{best_def['team']} conceded {best_def['goals_conceded_per_match']:.2f} goals per match "
                f"({int(best_def['goals_conceded'])} total conceded, {int(best_def['clean_sheets'])} clean sheets, "
                f"{best_def['xg_against']:.1f} xGA)."
            ),
            "sample_context": f"Evaluated across {len(t_agg)} filtered clubs.",
        })

        # Squad Goal Dependency (Top-2 player share of team goals)
        team_shares = []
        for team_name, grp in agg_p.groupby("team"):
            team_total_g = int(grp["goals"].sum())
            if team_total_g >= 8:
                top2_g = int(grp.nlargest(2, "goals")["goals"].sum())
                share = safe_div(top2_g, team_total_g, scale=100.0)
                top2_names = " & ".join(grp.nlargest(2, "goals")["player_name"].tolist())
                team_shares.append((team_name, share, top2_g, team_total_g, top2_names))
        if team_shares:
            dep_team, dep_share, top2_g, tot_g, names = max(team_shares, key=lambda x: x[1])
            insights.append({
                "id": "squad-dependency",
                "category": "Squad Concentration",
                "severity": "warning",
                "title": f"Highest Goal Concentration: {dep_team}",
                "metric": f"{dep_share:.1f}% from top 2",
                "observation": (
                    f"{names} account for {top2_g} of {dep_team}'s {tot_g} squad goals ({dep_share:.1f}%), "
                    f"indicating elevated reliance on two finishers compared with peers."
                ),
                "sample_context": f"Measured among clubs with ≥ 8 total goals (n = {len(team_shares)}).",
            })

    # 8. Position with Highest Goal Contribution
    pos_contrib = agg_p.groupby("position", as_index=False)["goal_contributions"].sum()
    if not pos_contrib.empty:
        top_pos = pos_contrib.sort_values("goal_contributions", ascending=False).iloc[0]
        total_gc = int(pos_contrib["goal_contributions"].sum())
        pos_pct = safe_div(float(top_pos["goal_contributions"]), float(total_gc), scale=100.0)
        insights.append({
            "id": "position-contribution",
            "category": "Positional Output",
            "severity": "info",
            "title": f"Top Contributing Position: {top_pos['position']}",
            "metric": f"{pos_pct:.1f}% of G+A",
            "observation": (
                f"{top_pos['position']} players generated {int(top_pos['goal_contributions'])} combined goal "
                f"contributions ({pos_pct:.1f}% of the {total_gc} total in the current selection)."
            ),
            "sample_context": f"Aggregated across {len(agg_p)} players.",
        })

    # 9. Statistical Association: xG/90 vs Goals/90
    if len(outfield_el) >= 10:
        reg = linear_regression_summary(outfield_el, "xg_p90", "goals_p90")
        insights.append({
            "id": "stat-association",
            "category": "Statistical Association",
            "severity": "info",
            "title": "Chance Quality vs Scoring Rate Association",
            "metric": f"r = {reg['r']:.2f} (R² = {reg['r2']:.2f})",
            "observation": (
                f"Among {reg['n']} eligible outfield players, xG/90 shows a statistical association with "
                f"Goals/90 (Pearson r = {reg['r']:.2f}, R² = {reg['r2']:.2f}). This is an observational association "
                f"and does not by itself isolate causal tactical effects."
            ),
            "sample_context": f"OLS regression across outfield players ≥ {min_minutes} mins (n = {reg['n']}).",
        })

    return {
        "min_minutes": min_minutes,
        "sample_size": int(len(agg_p)),
        "eligible_count": int(len(eligible)),
        "insights": insights,
    }
