import json, os, math, random, urllib.request, urllib.parse, html
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
P=Path(__file__).parent
c=json.loads((P/'config.json').read_text()); now=datetime.now(ZoneInfo(c['timezone'])); demo=os.getenv('DEMO')=='1'
def fetch(url, data=None):
    headers={'User-Agent':'Living-Workspace','Accept':'application/json'}
    if 'github.com' in url and os.getenv('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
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
            if e['type']=='PushEvent':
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
    w={'temperature_2m':24,'weather_code':63,'is_day':0}; commits=['feat: implement queue worker','fix: validate tenant context','refactor: service boundaries','test: retry policy']; rng=random.Random(9); days={(now.date()-timedelta(days=i)).isoformat():rng.choice([0,0,1,3,7]) for i in range(140)}
for e in errors: print(e)
if errors and not demo: raise SystemExit('Data refresh failed; preserving previous banner.')
code=w.get('weather_code',-1); rain=code in [51,53,55,56,57,61,63,65,66,67,80,81,82,95,96,99]; storm=code in [95,96,99]; day=bool(w.get('is_day',6<=now.hour<18)); weather='Thunderstorm' if storm else 'Rain' if rain else 'Clear' if code==0 else 'Cloudy' if code in [1,2,3] else 'Fog' if code in [45,48] else 'Weather unavailable' if code==-1 else 'Overcast / precipitation'; sky=('#9db8bf','#d7c8a2') if day else ('#101c35','#35495c'); room=('#53504a','#262d30') if day else ('#242b35','#10151e')
s=[]
def add(x):s.append(x)
def text(x,y,t,size=14,color='#d8e6e6',extra=''):add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{esc(t)}</text>')
add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="560" viewBox="0 0 1200 560" font-family="monospace"><title>Farhan's Living Workspace</title><defs>
<linearGradient id="wall" x2="0" y2="1"><stop stop-color="{room[0]}"/><stop offset="1" stop-color="{room[1]}"/></linearGradient><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient><linearGradient id="wood" x2="0" y2="1"><stop stop-color="#916b4c"/><stop offset="1" stop-color="#3c2b26"/></linearGradient><radialGradient id="lamp"><stop stop-color="#ffc177" stop-opacity=".42"/><stop offset="1" stop-color="#ffc177" stop-opacity="0"/></radialGradient><radialGradient id="screen"><stop stop-color="#3c9eaa" stop-opacity=".17"/><stop offset="1" stop-color="#3c9eaa" stop-opacity="0"/></radialGradient><clipPath id="window"><rect x="790" y="48" width="350" height="305" rx="3"/></clipPath></defs><rect width="1200" height="560" fill="url(#wall)"/><rect y="450" width="1200" height="110" fill="#13171b"/><rect x="780" y="38" width="370" height="325" rx="5" fill="#080e14"/><g clip-path="url(#window)"><rect x="790" y="48" width="350" height="305" fill="url(#sky)"/>''')
add(f'<circle cx="1060" cy="100" r="25" fill="{"#ffe4a0" if day else "#d9e4ef"}" opacity="{.3 if rain else .9}"/>')
for i in range(3): add(f'<path d="M760 {230+i*35} Q850 {130+i*40} 960 {240+i*25} T1190 {220+i*35} V360 H760Z" fill="{["#38534f","#29463f","#19372f"][i]}"/>')
for x,y,k in [(820,330,1),(900,355,.8),(1110,350,1.2),(1040,355,.65)]:
    add(f'<g transform="translate({x} {y}) scale({k})" fill="#112d27"><path d="M-6 0 Q-20 -85 0 -145 L7 -145 Q-4 -70 5 0Z"/>')
    for a in [-75,-48,-22,10,42,75,105]:add(f'<path transform="translate(0 -145) rotate({a})" d="M0 0 Q25 -48 72 -13 Q34 -23 0 0Z"/>')
    add('</g>')
if rain:
    for i in range(65):
        x=790+(i*53)%370;y=35+(i*71)%320;add(f'<path d="M{x} {y} l-10 27" stroke="#b5d4e4" opacity=".32"><animateTransform attributeName="transform" type="translate" values="12 -35;-12 45" dur="{.5+i%5*.12}s" repeatCount="indefinite"/></path>')
if storm:add('<rect x="790" y="48" width="350" height="305" fill="white" opacity="0"><animate attributeName="opacity" values="0;0;.35;0;0" keyTimes="0;.8;.81;.83;1" dur="13s" repeatCount="indefinite"/></rect>')
add('</g><path d="M965 48V353 M790 200H1140" stroke="#10171d" stroke-width="8"/><rect x="770" y="353" width="390" height="12" fill="#67584b"/><ellipse cx="160" cy="245" rx="240" ry="220" fill="url(#lamp)"/><ellipse cx="420" cy="260" rx="330" ry="230" fill="url(#screen)"/><path d="M90 395V220L150 170" stroke="#928579" stroke-width="7" fill="none"/><path d="M130 157H180L205 195H105Z" fill="#b38c5b"/><rect x="65" y="397" width="65" height="8" rx="4" fill="#514941"/><path d="M50 408H1150L1180 440H20Z" fill="url(#wood)"/><rect x="20" y="440" width="1160" height="16" fill="#392b25"/><path d="M65 456V560M1135 456V560" stroke="#423630" stroke-width="18"/>')
# monitors
for x,y,ww,hh in [(170,145,390,220),(580,180,180,185)]:
    add(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="8" fill="#090e13" stroke="#626a70" stroke-width="3"/><rect x="{x+10}" y="{y+10}" width="{ww-20}" height="{hh-20}" rx="3" fill="#101d24"/><path d="M{x+ww/2} {y+hh}V400" stroke="#555c60" stroke-width="12"/><path d="M{x+ww/2-38} 400h76" stroke="#555c60" stroke-width="8"/>')
text(195,178,'FRNMHD / GIT ACTIVITY',15,'#77d7ac'); text(195,201,'$ git log --oneline',12,'#829aa8')
for i,msg in enumerate(commits[:4] or ['No recent public commits found']):text(195,230+i*27,'› '+msg[:42],13)
add('<rect x="195" y="335" width="8" height="12" fill="#77d7ac"><animate attributeName="opacity" values="1;0;1" dur="1.3s" repeatCount="indefinite"/></rect>')
text(596,210,'CONTRIBUTIONS',12,'#77d7ac'); end=now.date(); start=end-timedelta(days=(end.weekday()+1)%7+14*7)
for i in range(105):
    d=start+timedelta(days=i); n=days.get(d.isoformat(),0); color=['#23343a','#205a46','#33805b','#55b77c','#8ee5a1'][min(4,n)] if d.isoformat() in days else '#19272e';add(f'<rect x="{596+i//7*9.5}" y="{230+i%7*12}" width="8" height="9" rx="1.5" fill="{color}"><title>{d}: {n} contributions</title></rect>')
text(596,334,f'Today: {days.get(end.isoformat(),0)}',12);text(596,350,'Last 15 weeks',10,'#829aa8')
# keyboard, mug, cat, tower
add('<path d="M235 411H480L500 432H215Z" fill="#18222a" stroke="#68737a"/>')
for i in range(54):add(f'<rect x="{235+i%18*13}" y="{414+i//18*5}" width="10" height="3" rx="1" fill="#69959b" opacity=".65"/>')
add('<rect x="805" y="377" width="42" height="34" rx="5" fill="#c1ad93"/><path d="M847 382Q870 381 862 398H847" fill="none" stroke="#c1ad93" stroke-width="5"/>')
for i in range(3):add(f'<path d="M{815+i*9} 373 q-9 -10 0 -20 t0 -20" stroke="#dce7e8" fill="none" stroke-width="2"><animate attributeName="opacity" values="0;.45;0" dur="{2+i*.6}s" repeatCount="indefinite"/></path>')
add('<g transform="translate(980 398)"><ellipse cx="0" cy="0" rx="65" ry="21" fill="#10151a" opacity=".5"/><ellipse cx="0" cy="-10" rx="49" ry="23" fill="#a57853"><animate attributeName="ry" values="23;25;23" dur="4s" repeatCount="indefinite"/></ellipse><circle cx="-40" cy="-17" r="19" fill="#b78a61"/><path d="M-57 -25l1 -20 14 13 14 -12 5 21" fill="#b78a61"/><path d="M-51 -16q4 4 8 0m6 0q4 4 8 0" fill="none" stroke="#49342b" stroke-width="2"/><path d="M35 -8Q78 -35 65 -1Q48 12 18 6" fill="none" stroke="#926543" stroke-width="12" stroke-linecap="round"/></g>')
add('<rect x="75" y="465" width="110" height="80" rx="5" fill="#202a30"/>')
for i in range(3):add(f'<circle cx="{97+i*32}" cy="490" r="12" fill="none" stroke="#4fae9a" stroke-width="2"/><path d="M{97+i*32} 480v20m-10 -10h20" stroke="#4fae9a"><animateTransform attributeName="transform" type="rotate" from="0 {97+i*32} 490" to="360 {97+i*32} 490" dur="2s" repeatCount="indefinite"/></path>')
text(800,75,c['city'].upper(),15,'#ffffff');text(800,96,f'{weather} · {w.get("temperature_2m","—")}°C',14,'#ffffff');text(800,116,now.strftime('%H:%M IST · %d %b'),12,'#ffffff')
text(600,495,"FARHAN'S LIVING WORKSPACE",25,'#e2e5e4','text-anchor="middle" letter-spacing="3"');text(600,520,'BACKEND ENGINEERING  /  BUILDING SYSTEMS',12,'#8ba5ab','text-anchor="middle" letter-spacing="2"');text(600,542,('DEMO DATA · ' if demo else 'Updated · ')+now.strftime('%Y-%m-%d %H:%M IST'),10,'#8ba5ab','text-anchor="middle"');add('</svg>')
(P/'assets'/'workspace.svg').write_text(''.join(s),encoding='utf-8')
