"""Render Riya's public contribution calendar. Run from the repository root."""
import datetime
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

def render(html):
    days = sorted(re.findall(r'data-date="([\d-]+)"[^>]+data-level="(\d)"', html))
    counts = list(map(int, re.findall(r'>(\d+) contributions? on',html)))
    if len(days)<365 or len(counts)!=sum(int(level)>0 for _,level in days):
        raise ValueError('Unexpected GitHub calendar. Keeping previous chart.')
    end = datetime.date.fromisoformat(days[-1][0]).strftime('%d %b %Y')
    s = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="300" viewBox="0 0 1000 300" font-family="Arial,sans-serif" fill="#0c4146">
    <rect width="1000" height="300" fill="#fffdf4"/>
    <text x="50" y="43" font-family="monospace" font-weight="bold" letter-spacing="2" font-size="14" fill="#a74225">04 / SHIP’S LOG</text>
    <text x="50" y="87" font-weight="bold" font-size="34">My contribution tide</text>
    <text x="50" y="126" font-size="19">{sum(counts)} contributions · {len(counts)} active days · Year ending {end}</text>"""
    for i,(_,level) in enumerate(days):
        x,y=50+i//7*17,149+i%7*17
        color=['#a1e4d8','#1fbdae','#078b8a','#fd9540','#fabc1c'][int(level)]
        s+=f'<rect x="{x}" y="{y}" width="14" height="14" fill="{color}"/>'
    s+="""<g><animateMotion path="M58 210 Q160 131 300 207 T575 210 T820 206 L940 190 L940 208 Q800 295 641 213 T360 212 T58 210Z" dur="32s" repeatCount="indefinite"/>
    <path d="M-36 0 Q0 9 36 0 L24 12 H-22Z" fill="#8d4029"/>
    <path d="M0 3V-49" stroke="#56321d" stroke-width="3"/>
    <path d="M3 -41Q21 -24 25 -4H3Z" fill="#fff9da" stroke="#de8634"/>
    <path d="M3 -32L18 -21L22 -13L3 -23ZM2 -49L16 -45L2 -40Z" fill="#e6562a"/>
    <path d="M-41 13H32M-52 18H-14" stroke="white" stroke-width="3"/></g></svg>"""
    ET.fromstring(s)
    return s

if __name__=='__main__':
    request=urllib.request.Request('https://github.com/users/riyasaroch25/contributions',headers={'Accept-Language':'en-US','User-Agent':'RiyaProfileCalendar/1.0'})
    with urllib.request.urlopen(request,timeout=30) as response:
        Path('activity.svg').write_text(render(response.read().decode()),encoding='utf-8')
