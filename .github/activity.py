"""Render Riya's public contribution calendar. Run from the repository root."""
import datetime
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

def ship(points, duration, scale):
    result = ''
    for i in range(7, -1, -1):
        shape = f'<circle r="{(8-i)*.65}" fill="#8ff8ff" opacity="{(8-i)/9}"/>' if i else f'''<g transform="scale({scale})">
        <path d="M-9 -5L-22 -13L-17 -2V2L-22 13L-9 5" fill="#ac81ff"/>
        <path d="M-16 -6Q5 -12 21 0Q5 12 -16 6Z" fill="#f4ecff"/>
        <circle cx="5" r="4" fill="#3064af"/><circle cx="6" cy="-1" r="2" fill="#9ff"/></g>'''
        result += f'<g><animateTransform attributeName="transform" type="translate" values="{points}" dur="{duration}s" begin="{-duration+i*.065}s" repeatCount="indefinite"/>{shape}</g>'
    return result

def render(html):
    days = sorted(re.findall(r'data-date="([\d-]+)"[^>]+data-level="(\d)"', html))
    counts = list(map(int, re.findall(r'>(\d+) contributions? on',html)))
    if len(days)<365 or len(counts)!=sum(int(level)>0 for _,level in days):
        raise ValueError('Unexpected GitHub calendar. Keeping previous chart.')
    end = datetime.date.fromisoformat(days[-1][0]).strftime('%d %b %Y')
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="340" viewBox="0 0 900 340" font-family="Arial,sans-serif" text-anchor="middle" fill="#e9e4ff"><rect width="900" height="340" fill="#080818"/>'
    for x,n,t in [(158,sum(counts),'Contributions'),(450,len(counts),'Active days'),(742,max(counts,default=0),'Best day')]:
        s+=f'<text x="{x}" y="55" font-weight="bold" font-size="37" fill="#c9afff">{n}</text><text x="{x}" y="89" font-size="21">{t}</text>'
    points=['4 175']
    stars=[]
    for i,(_,level) in enumerate(days):
        x,y=27+i//7*16,130+i%7*18
        color=['#231c39','#58398a','#8056c4','#a87ef4','#edbcff'][int(level)]
        s+=f'<rect x="{x}" y="{y}" width="13" height="15" rx="3" fill="{color}"/>'
        if int(level):
            points.append(f'{x+6} {y+7}')
            stars.append(f'<path transform="translate({x+6} {y+7})" d="M0 -9L2 -2L8 0L2 2L0 9L-2 2L-8 0L-2 -2Z" fill="white">')
    points.append('910 185')
    duration=max(14,len(points)*.4)
    for i,star in enumerate(stars,1):
        s+=star+f'<animate attributeName="opacity" values="1;.05;.05;1;1" keyTimes="0;.001;.03;.05;1" dur="{duration}s" begin="{-duration+i*duration/(len(points)-1)}s" repeatCount="indefinite"/></path>'
    s+=ship(';'.join(points),duration,.62)
    s+=f'<text x="450" y="307" font-size="19" fill="#c9afff">GitHub contribution calendar · Year ending {end}</text></svg>'
    ET.fromstring(s)
    return s

if __name__=='__main__':
    request=urllib.request.Request('https://github.com/users/riyasaroch25/contributions',headers={'Accept-Language':'en-US','User-Agent':'RiyaProfileCalendar/1.0'})
    with urllib.request.urlopen(request,timeout=30) as response:
        Path('activity.svg').write_text(render(response.read().decode()),encoding='utf-8')
