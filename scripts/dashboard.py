"""Render public profile activity and language data without private credentials."""
from collections import Counter
from datetime import date
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
import json, re, subprocess
from xml.etree.ElementTree import fromstring

owner = 'Dhyanesh2603'
root = Path(__file__).resolve().parents[1]
query = """query {user(login:"Dhyanesh2603"){
 repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){
 totalCount nodes{name languages(first:100,orderBy:{field:SIZE,direction:DESC}){
 edges{size node{name}}}}}}}"""
data = json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))
repos = data['data']['user']['repositories']
assert repos['totalCount'] == len(repos['nodes'])
langs = Counter()
for repo in repos['nodes']:
    if repo['name'] != owner:
        for edge in repo['languages']['edges']:
            langs[edge['node']['name']] += edge['size']

# Fetch the same anonymous calendar that a visitor can see.
req = Request(f'https://github.com/users/{owner}/contributions',headers={'User-Agent':'ProfileCalendar','Accept-Language':'en-US'})
with urlopen(req,timeout=25) as response:
    html = response.read().decode()
cells = dict(re.findall(r'data-date="([0-9-]+)"[^>]*?id="(contribution-day-component-[0-9-]+)"',html))
tips = dict(re.findall(r'for="(contribution-day-component-[0-9-]+)"[^>]*>(No|[0-9,]+) contribution',html))
days = [(date.fromisoformat(d),int(tips[key].replace(',','') if tips[key]!='No' else 0)) for d,key in sorted(cells.items())]
assert len(days)>350 and (days[-1][0]-days[0][0]).days==len(days)-1
days = days[-182:]
counts = [n for d,n in days]
run=best=0
for n in counts:
    run=run+1 if n else 0
    best=max(best,run)
weekly=[sum(counts[j:j+7]) for j in range(0,len(days),7)]
weekdays=[sum(n for d,n in days if d.weekday()==i) for i in range(7)]
ink='#f2eee5'; cyan='#ffc16a'; coral='#88c9ed'; muted='#9aa8b8'; rule='#39414c'
def text(x,y,s,size=22,color=ink,b=500):
    return f'<text x="{x}" y="{y}" font-family="system-ui,sans-serif" font-weight="{b}" font-size="{size}" fill="{color}">{escape(str(s))}</text>'
def rect(x,y,w,h,c):
    return f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>'
def save(name,h,title,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{h}" viewBox="0 0 1120 {h}"><title>{escape(title)}</title>'+rect(0,0,1120,h,'#13161b')+body+'</svg>'
    fromstring(svg)
    (root/'assets/orbit'/name).write_text(svg+'\n',encoding='utf8')
span='  –  '.join(d.strftime('%d %b %Y') for d in [days[0][0],days[-1][0]])
s=text(32,46,'Activity  /  26 weeks',28,ink,650)+text(757,45,span,21,muted)
s+=rect(32,68,1056,1,rule)
for j,(n,title) in enumerate([(sum(counts),'Contributions'),(sum(bool(n) for n in counts),'Active days'),(best,'Longest streak · days'),(max(weekly),'Peak week · contributions')]):
    x=[32,292,528,811][j]
    s+=text(x,135,n,48,cyan if j==0 else ink,650)+text(x,168,title,19,muted)
s+=text(32,235,'Contributions by week',22)+text(776,235,'By weekday',22)+rect(740,208,1,230,rule)
for y in (265,310,355,400):
    s+=rect(32,y,669,1,rule)
for i,n in enumerate(weekly):
    h=max(2,135*n/max(weekly))
    s+=rect(33+i*26,400-h,17,h,coral if n==max(weekly) else cyan if n else rule)
for i in [0,7,14,21]:
    s+=text(32+26*i,432,days[i*7][0].strftime('%d %b'),18,muted)
for i,n in enumerate(weekdays):
    h=max(2,135*n/max(weekdays))
    s+=rect(778+i*45,400-h,26,h,coral if n==max(weekdays) else '#669bb8')+text(782+45*i,432,'MTWTFSS'[i],18,muted)
save('activity.svg',465,'Public GitHub calendar, '+span,s)
colors=[cyan,coral,'#9caeea','#ecd697','#97b4c7','#d994bd','#617589']
total=sum(langs.values())
s=text(32,47,'Languages by code size',28,ink,650)+text(750,46,'Public, non-fork repositories',21,muted)
x=32
for j,(l,n) in enumerate(langs.most_common(6)+[('Other',sum(n for l,n in langs.most_common()[6:]))]):
    w=1056*n/total
    s+=rect(x,78,max(w-2,0),18,colors[j])
    x+=w
    a=32+265*(j%4); y=146+46*(j//4)
    s+=rect(a,y-15,13,13,colors[j])+text(a+24,y,l,21)+text(a+164,y,f'{n/total:.1%}',20,muted)
save('languages.svg',227,'Language share by bytes, excluding the profile repository',s)
print(span, sum(counts),langs.most_common(6))
