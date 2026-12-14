"""Render the public GitHub dashboard with Python's standard library."""
from collections import Counter
from datetime import date,timedelta
from pathlib import Path
import html
import json
import sys
import xml.etree.ElementTree as ET
from urllib.parse import urlparse, quote
from projects import render_projects

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / 'assets' / 'activity'
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
COLORS = {'Python':'#3776ab','R':'#719cca','HTML':'#d65e3b','Dart':'#10a491',
          'GDScript':'#657797','TypeScript':'#396fc6','Other':'#91757c'}
NAMES = {'danggui-app':'Danggui','journal-cover-letter-tutorial':'Journal Cover Letter',
         'slide-defense-weaver':'Slide Defense Weaver','medical-journal-selector':'Medical Journal Selector',
         'pixel-pathfinder':'Pixel Pathfinder','research-bti':'Research BTI'}
LIGHT = ('#ffffff','#191e24','#505e6a','#d2d9df','#edf1f2','#b7dfd4','#62b39c','#22806f','#095349','#a82b37','#a5700b')
DARK = ('#0d1117','#f1f4f6','#adb9c5','#394551','#212c36','#205348','#317e6b','#4cb596','#84e2bd','#ff8b8f','#ffd286')
FONT = "Arial, 'Microsoft YaHei', 'PingFang SC', sans-serif"
MONO = "Consolas, 'Liberation Mono', monospace"

def text(x,y,s,sz=13,weight=400,color='ink',end='start',font=FONT,track=0):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{sz}" '
            f'font-weight="{weight}" text-anchor="{end}" letter-spacing="{track}" '
            f'class="{color}">{html.escape(str(s))}</text>')

def box(x,y,w,h,cl='paper',r=0,border=False):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" class="{cl}{" edge" if border else ""}"/>'

def line(d,cl='stroke',width=1):
    return f'<path d="{d}" class="{cl}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" fill="none"/>'

def style(colors):
    pal=dict(zip('paper ink dim rule z0 z1 z2 z3 z4 accent gold'.split(),colors))
    return ''.join('.'+k+'{fill:'+v+'}' for k,v in pal.items())+''.join(
        '.'+k+'{stroke:'+pal[v]+'}' for k,v in (('edge','rule'),('stroke','rule'),('mark','z3'),('star','gold'),('repo','dim')))

def statistics(data):
    days=[(date.fromisoformat(k), v) for k,v in sorted(data['days'].items())]
    if (len(days)!=182 or (days[-1][0]-days[0][0]).days!=181 or
        any(type(v)!=int or v<0 for _,v in days)):
        raise ValueError("A complete 26-week date range is required")
    repos=data['repos']
    if not repos or len({r['name'] for r in repos})!=len(repos):
        raise ValueError("Update the project inventory before changing its size")
    total=sum(v for _,v in days)
    active=sum(v>0 for _,v in days)
    best=run=0
    for _,v in days:
        run=run+1 if v else 0
        best=max(best,run)
    langs=Counter(r['language'] or 'Other' for r in repos)
    stars=sum(r['stars'] for r in repos)
    return days,total,active,best,stars,langs

def render(data,zh,small):
    days,total,active,best,stars,langs=statistics(data)
    def tr(en,cn): return cn if zh else en
    def stamp(d): return tr(f'{MONTHS[d.month-1]} {d.day}',f'{d.month}/{d.day}')
    first,last=days[0][0],days[-1][0]
    dates=f'{stamp(first)} – {stamp(last)}, {last.year}' if not zh else f'{first:%Y.%m.%d} – {last:%Y.%m.%d}'
    if not zh and first.year!=last.year:
        dates=f'{first:%b %y} – {last:%b %y}'
    left=380 if small else 493
    right=380 if small else 339
    height=212 if small else 225
    overall=(380,height+197) if small else (846,height)
    b=box(.5,.5,left-1,height-1,'paper',10,True)
    b+=line('M17 24h5l3-8 5 15 3-7h4','mark',1.9)
    b+=text(46,29,tr('GitHub activity','GitHub 活跃度'),16,600)
    b+=text(left-16,28,dates,12 if small else 12.5,400,'dim','end',MONO)
    a=[(total,tr('Contributions','贡献次数')),(active,tr('Active days','活跃天数')),(best,tr('Longest streak','最长连续天数'))]
    for i,(v,label) in enumerate(a):
        x=round(17+(left-26)*i/3)
        b+=text(x,67,f'{v:,}',28,600,'ink','start',FONT,-.7)
        if i==2:
            b+=text(x+len(str(v))*16+5,66,tr('days' if v!=1 else 'day','天'),13,400,'dim')
        b+=text(x,85,label,13,400,'dim')
    start=17
    pitch=(left-start-15)/26
    rowheight=10 if small else 11
    for idx,(d,v) in enumerate(days):
        col,row=divmod(idx,7)
        x=round(start+pitch*col,2)
        level=0 if not v else 1 if v<3 else 2 if v<7 else 3 if v<15 else 4
        b+=f'<g><title>{d} · {v}</title>'+box(x,101+row*rowheight,round(pitch-2.6,2),rowheight-2,'z'+str(level),2)+'</g>'
    b+=text(start,height-17,tr('26 weeks  ·  UTC','过去 26 周  ·  UTC'),12,400,'dim')
    b+=text(left-135,height-17,tr('Less','少'),11.5,400,'dim','end')
    for i in range(5):
        b+=box(left-127+14*i,height-26,11,10,f'z{i}',2)
    b+=text(left-50,height-17,tr('More','多'),11.5,400,'dim')
    rh=187 if small else height
    rx,ry=(0,height+10) if small else (left+14,0)
    b+=f'<g transform="translate({rx} {ry})">'+box(.5,.5,right-1,rh-1,'paper',10,True)
    b+=line('M19 16h14v16H19a2 2 0 0 1-2-2V18a2 2 0 0 1 2-2M17 29h16M21 20v5','repo',1.6)
    b+=text(44,29,tr('Open source','开源项目'),16,600)
    b+=text(18,67,len(data['repos']),28,600,'ink','start',FONT,-.7)
    b+=text(18,85,tr('Public projects','公开项目'),13,400,'dim')
    x=right//2+2
    b+=line(f'M{x-20} 48v36')
    b+=text(x,67,stars,28,600,'ink','start',FONT,-.7)
    b+=line(f'M{x+len(str(stars))*16+13} 51l2.7 5.6 6.2.8-4.5 4.3 1 6-5.4-2.9-5.5 2.9 1.1-6-4.5-4.3 6.2-.8Z','star',1.4)
    b+=text(x,85,tr('Total stars','合计星标'),13,400,'dim')
    y=104 if small else 112
    b+=text(18,y+7,tr('Projects by primary language','按项目主语言统计'),12,500,'dim')
    y+=18
    order=sorted(langs,key=lambda k:(-langs[k],k))
    if len(order)>6:
        primary=[k for k in order if k!='Other'][:5]
        langs['Other']=sum(langs[i] for i in order if i not in primary)
        order=primary+['Other']
    pos=0
    for i,key in enumerate(order):
        colour=COLORS.get(key,'#8e797d')
        units=(right-36)/len(data['repos'])
        b+=f'<rect x="{round(18+pos*units,1)}" y="{y}" width="{round(langs[key]*units-1.5,1)}" height="8" rx="1.5" fill="{colour}"/>'
        pos+=langs[key]
        px=22+(i%3)*((right-30)//3)
        py=y+(29 if small else 34)+(i//3)*(22 if small else 25)
        b+=f'<circle cx="{px}" cy="{py-4}" r="4" fill="{colour}"/>'
        b+=text(px+9,py,key if len(key)<=10 else key[:9]+'…',12.5,400,'ink')+text(px+((right-30)//3)-14,py,langs[key],12.5,500,'dim','end',MONO)
    b+='</g>'
    w,h=overall
    summary=tr(f'{dates}. {total} contributions over {active} days. Longest streak {best} days. {len(data["repos"])} projects, {stars} stars.',
               f'{dates}。{total} 次贡献，{active} 个活跃日，最长连续 {best} 天。{len(data["repos"])} 个项目共 {stars} 个星标。')
    result=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{summary}</title><style>{style(LIGHT)}@media(prefers-color-scheme:dark){{{style(DARK)}}}</style>'
            f'{b}</svg>\n')
    ET.fromstring(result)
    return result,summary

def section(data,zh,summary):
    language='zh' if zh else 'en'
    title='最近发布' if zh else 'Latest releases'
    picture=f'''<picture>
  <source media="(max-width: 965px)" srcset="assets/activity/{language}-small.svg">
  <img src="assets/activity/{language}.svg" width="100%" alt="{html.escape(summary,quote=True)}">
</picture>'''
    releases=sorted((r for r in data['repos'] if r['release']),
                    key=lambda r:r['release']['published'],reverse=True)[:3]
    links=[]
    for item in releases:
        r=item['release']
        name=NAMES.get(item['name'],item['name'])
        if zh and item['name']=='danggui-app': name='当归'
        u=urlparse(r['url'])
        if u.scheme!='https' or u.netloc!='github.com':
            raise ValueError('Invalid release link')
        link=quote(r['url'],safe=":/%._-~+")
        d=date.fromisoformat(r["date"])
        stamp=(f'{d.month}月{d.day}日' if zh else f'{MONTHS[d.month-1]}&nbsp;{d.day}')
        links.append(f'[{name.replace(" ","&nbsp;")}]({link})&nbsp;<sub>{stamp}</sub>')
    if not links:
        return picture
    return picture+'\n\n**'+title+'** &nbsp; '+' &nbsp;·&nbsp; '.join(links)

def build(data):
    pending={}
    for zh in [False,True]:
        code='zh' if zh else 'en'
        for sm in [False,True]:
            asset=OUT/(code+('-small' if sm else '')+'.svg')
            pending[asset],summary=render(data,zh,sm)
        page=BASE/('README.zh-CN.md' if zh else 'README.md')
        src=page.read_text(encoding='utf-8')
        for field,content in [('activity',section(data,zh,summary)),('projects',render_projects(data,zh))]:
            start=f'<!-- {field}:start -->'
            end=f'<!-- {field}:end -->'
            if src.count(start)!=1 or src.count(end)!=1 or src.index(start)>src.index(end):
                raise ValueError(f'Missing {field} anchors')
            src=src.split(start)[0]+start+'\n\n'+content+'\n\n'+end+src.split(end)[1]
        pending[page]=src
    OUT.mkdir(exist_ok=True,parents=True)
    for path,body in pending.items():
        path.write_text(body,encoding='utf-8',newline='\n')

if __name__=='__main__':
    from public_data import get_snapshot
    snapshot=get_snapshot() if len(sys.argv)==1 else json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    build(snapshot)
