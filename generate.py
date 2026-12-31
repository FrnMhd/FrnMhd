import json, os, math, random, urllib.request, urllib.parse, html
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
P=Path(__file__).parent
c=json.loads((P/'config.json').read_text()); now=datetime.now(ZoneInfo(c['timezone'])); demo=os.getenv('DEMO')=='1'
def fetch(url, data=None):
    headers={'User-Agent':'Living-Workspace','Accept':'application/json'}
    if urllib.parse.urlparse(url).hostname == 'api.github.com' and os.getenv('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    if data: headers['Content-Type']='application/json'
    with urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(data).encode() if data else None,headers=headers),timeout=25) as r: return json.load(r)
def esc(x): return html.escape(str(x),quote=True)
w={}; commits=[]; days={}; errors=[]
if not demo:
    try: w=fetch('https://api.open-meteo.com/v1/forecast?'+urllib.parse.urlencode({'latitude':c['latitude'],'longitude':c['longitude'],'current':'temperature_2m,weather_code,is_day','timezone':c['timezone']}))['current']
    except Exception as e: errors.append('weather: '+str(e))
    try:
        events=fetch('https://api.github.com/users/'+c['username']+'/events/public?per_page=100')
        for e in events:
            if e['type']=='PushEvent' and e['repo']['name'].lower() != (c['username']+'/'+c['username']).lower():
                for commit in e['payload'].get('commits',[]): commits.append(commit['message'].splitlines()[0])
                if not e['payload'].get('commits') and e['payload'].get('head'):
                    try: commits.append(fetch('https://api.github.com/repos/'+e['repo']['name']+'/commits/'+e['payload']['head'])['commit']['message'].splitlines()[0])
                    except Exception: pass
            if len(commits)>=4: break
    except Exception as e: errors.append('activity: '+str(e))
    try:
        q='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
        r=fetch('https://api.github.com/graphql',{'query':q,'variables':{'login':c['username']}})
        days={d['date']:d['contributionCount'] for week in r['data']['user']['contributionsCollection']['contributionCalendar']['weeks'] for d in week['contributionDays']}
    except Exception as e: errors.append('heatmap: '+str(e))
else:
    w={'temperature_2m':24,'weather_code':int(os.getenv('DEMO_WEATHER','63')),'is_day':int(os.getenv('DEMO_DAY','0'))}; commits=['feat: implement queue worker','fix: validate tenant context','refactor: service boundaries','test: retry policy']; rng=random.Random(9); days={(now.date()-timedelta(days=i)).isoformat():rng.choice([0,0,1,3,7]) for i in range(140)}
for e in errors: print(e)
if errors and not demo: raise SystemExit('Data refresh failed; preserving previous banner.')
code=w.get('weather_code',-1); rain=code in [51,53,55,56,57,61,63,65,66,67,80,81,82,95,96,99]; storm=code in [95,96,99]; day=bool(w.get('is_day',6<=now.hour<18)); weather='Thunderstorm' if storm else 'Rain' if rain else 'Clear' if code==0 else 'Cloudy' if code in [1,2,3] else 'Fog' if code in [45,48] else 'Weather unavailable' if code==-1 else 'Overcast / precipitation'; sky=('#9db8bf','#d7c8a2') if day else ('#101c35','#35495c'); room=('#53504a','#262d30') if day else ('#242b35','#10151e')
import base64
from xml.etree import ElementTree as ET
s=[]
def add(v): s.append(v)
def text(x,y,t,size=19,color='#dce9ef'):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{esc(t)}</text>')
img=base64.b64encode((P/'assets/room.jpg').read_bytes()).decode()
add(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2112" height="704" viewBox="0 0 2112 704" font-family="monospace"><title>Developer workspace</title><defs><clipPath id="window"><path d="M1400 0H2080V450H1400Z"/></clipPath><linearGradient id="screen" x2="0" y2="1"><stop stop-color="#102333"/><stop offset="1" stop-color="#07121b"/></linearGradient><radialGradient id="light"><stop stop-color="#ffe3ad" stop-opacity=".3"/><stop offset="1" stop-color="#ffe3ad" stop-opacity="0"/></radialGradient></defs><image width="2112" height="704" xlink:href="data:image/jpeg;base64,{img}"/>''')
# Replace the exposed window pane with an independent illustrated landscape.
# The photographic room remains unchanged; the new pane is clipped behind the cat and desk.
add('<defs><clipPath id="outdoors"><path d="M1400 0H2080V448H1400Z"/></clipPath><linearGradient id="outsky" x2="0" y2="1"><stop stop-color="'+('#91c9df' if day else '#101c35')+'"/><stop offset="1" stop-color="'+('#e1d9ad' if day else '#38516b')+'"/></linearGradient></defs>')
if not rain:
    add('<g clip-path="url(#outdoors)"><rect x="1400" width="680" height="450" fill="url(#outsky)"/>')
    if code==0: add(f'<circle cx="1900" cy="160" r="34" fill="{ "#fff0b3" if day else "#dbe7ef"}"/>')
    for i in range(4):
        y=275+i*42; col=(["#789b88","#547f66","#35664e","#204a39"] if day else ["#344e55","#29454b","#20383b","#152b30"])[i]
        add(f'<path d="M1400 {y} Q1510 {y-90} 1650 {y-15} T1900 {y-30} T2080 {y} V450H1400Z" fill="{col}"/>')
    for i in range(7):
        x=1430+i*105; y=230+(i*37)%100; col='#234e36' if day else '#102b2a'
        add(f'<g transform="translate({x} {y})"><path d="M-8 220Q15 100 0 0L8 0Q28 100 8 220Z" fill="{col}"/><g><animateTransform attributeName="transform" type="rotate" values="-2;2;-2" dur="{5+i%3}s" repeatCount="indefinite"/>')
        for a in [-75,-45,-15,15,45,75]: add(f'<path transform="rotate({a})" d="M4 0Q45 -65 100 -15Q50 -32 4 0Z" fill="{col}"/>')
        add('</g></g>')
    if code in [1,2,3,45,48]: add('<rect x="1400" width="680" height="450" fill="#b7c7ce" opacity=".23"/>')
    add('</g>')
if day: add('<ellipse cx="1720" cy="220" rx="600" ry="420" fill="url(#light)"/>')
if rain:
    add('<g clip-path="url(#window)">')
    for i in range(65):
        x=1400+i*53%700;y=i*71%460
        add(f'<path d="M{x} {y}l-7 24" stroke="#b8d7e9" opacity=".32"><animateTransform attributeName="transform" type="translate" from="10 -35" to="-10 45" dur="{.6+i%5*.13}s" repeatCount="indefinite"/></path>')
    add('</g>')
if storm: add('<rect x="1400" width="680" height="450" fill="#dcecff" opacity="0"><animate attributeName="opacity" values="0;0;.25;0;0" keyTimes="0;.8;.81;.84;1" dur="13s" repeatCount="indefinite"/></rect>')
# Cover all baked-in display text with opaque screens, preserving bezels.
add('<path d="M437 184L1066 225V485L437 501Z" fill="url(#screen)"/><rect x="1090" y="226" width="298" height="257" rx="6" fill="url(#screen)"/><rect x="1558" y="31" width="516" height="100" rx="17" fill="#142632"/>')
for i,col in enumerate(['#ff605c','#ffbd44','#39c66b']): add(f'<circle cx="{454+i*18}" cy="199" r="6" fill="{col}"/>')
text(480,244,c['username']+' @ github ~',24,'#83e6a6');text(480,273,'> recent public commits',19,'#92aab9')
for i,msg in enumerate(commits[:4] or ['No recent public commits found']):
    text(465,318+i*39,'› '+msg[:40],24)
add('<rect x="480" y="462" width="10" height="15" fill="#83e6a6"><animate attributeName="opacity" values="1;0;1" dur="1.3s" repeatCount="indefinite"/></rect>')
text(1114,266,'Contributions',22)
end=now.date(); start=end-timedelta(days=(end.weekday()+1)%7+14*7)
for i in range(105):
    d=start+timedelta(days=i); n=days.get(d.isoformat(),0); col=['#20313a','#17543b','#23804a','#36a95e','#68d88b'][min(4,n)] if d.isoformat() in days else '#101c24'
    add(f'<rect x="{1115+i//7*17}" y="{288+i%7*17}" width="13" height="13" rx="3" fill="{col}"><title>{d}: {n} contributions</title></rect>')
text(1115,435,f'Today: {days.get(end.isoformat(),0)} contributions',19);text(1115,460,'Last 15 weeks',15,'#91aab8')
text(1580,69,c['city'],25);text(1580,105,f'{weather} · {w.get("temperature_2m","—")}°C',20);text(1870,69,now.strftime('%H:%M IST'),24);text(1870,105,now.strftime('%d %b %Y'),18)
# Small ambient animated steam above the mug.
for i in range(3):
    add(f'<path d="M{1385+i*12} 493q-16 -16 0 -31t0 -30" fill="none" stroke="#e3e5e4" stroke-width="3" opacity="0"><animate attributeName="opacity" values="0;.28;0" dur="{3+i*.7}s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" from="0 8" to="0 -13" dur="{3+i*.7}s" repeatCount="indefinite"/></path>')
if demo: text(30,680,'DEMO DATA',15,'#ffffff')
else: text(30,680,'Updated '+now.strftime('%H:%M IST'),15,'#ffffff')
add('</svg>'); result=''.join(s); ET.fromstring(result); (P/'assets/workspace.svg').write_text(result,encoding='utf-8'); print(f'Generated {len(commits)} commits, {len(days)} calendar days; demo={demo}')
