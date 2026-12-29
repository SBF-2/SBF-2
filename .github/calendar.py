"""Render the GitHub contribution calendar supplied as GraphQL JSON on stdin."""
import json
import sys
from pathlib import Path
from datetime import date

calendar = json.load(sys.stdin)['data']['user']['contributionsCollection']['contributionCalendar']
weeks = calendar['weeks']
colors = dict(zip(['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE'],
                  ['#e4dece','#e5b392','#ce7950','#a34627','#612917']))
end = date.fromisoformat(weeks[-1]['contributionDays'][-1]['date'])
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 180" width="840" height="180" font-family="monospace" font-size="13" fill="#544836">',
       '<rect width="840" height="180" fill="#f5efdf"/>',
       f'<text x="22" y="23">{calendar["totalContributions"]} CONTRIBUTIONS</text>',
       f'<text x="816" y="23" text-anchor="end">THROUGH {end}</text>']
for i, week in enumerate(weeks):
    x = 22 + i * 15
    for row, day in enumerate(week['contributionDays']):
        d = date.fromisoformat(day['date'])
        if d.day == 1 and x < 804:
            svg.append(f'<text x="{x}" y="47">{d:%b}</text>')
        color = colors[day['contributionLevel']]
        svg.append(f'<rect x="{x}" y="{57+row*15}" width="12" height="12" rx="2" fill="{color}"><title>{d} · {int(day["contributionCount"])}</title></rect>')
svg.append('</svg>')
Path('activity.svg').write_text(chr(10).join(svg) + chr(10))
