"""Draw the past year of GitHub contributions as a grayscale grid."""
import json
import os
import pathlib
import subprocess

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { weeks { contributionDays { weekday contributionLevel } } } } } }"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
THEMES = {
    "light": ["#ebedf0", "#c8ccd1", "#8c959f", "#57606a", "#24292f"],
    "dark": ["#161b22", "#30363d", "#6e7681", "#b1bac4", "#f0f6fc"],
}
CELL, STEP = 12, 16

login = os.environ.get("GITHUB_REPOSITORY_OWNER", "quanuw")
result = subprocess.run(
    ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={login}"],
    check=True, capture_output=True, text=True,
)
calendar = json.loads(result.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
width, height = len(weeks) * STEP - (STEP - CELL), 7 * STEP - (STEP - CELL)

out = pathlib.Path(os.environ.get("OUT_DIR", "assets"))
out.mkdir(parents=True, exist_ok=True)
for theme, colors in THEMES.items():
    cells = "\n".join(
        f'<rect x="{x * STEP}" y="{day["weekday"] * STEP}" width="{CELL}" height="{CELL}" rx="2" '
        f'fill="{colors[LEVELS.index(day["contributionLevel"])]}"/>'
        for x, week in enumerate(weeks) for day in week["contributionDays"]
    )
    (out / f"activity-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">\n{cells}\n</svg>\n'
    )
