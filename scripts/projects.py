"""Bilingual project list. Match existing editorial selections by repository ID."""
import html
from public_data import OWNER

CURATED={
    1494620389: "Cohort2Model",
    1342678765: "danggui-app",
    1423504743: "EpiStepLab",
    1494233601: "Idea2Stack",
    1320578276: "journal-cover-letter-tutorial",
    1400394784: "medical-journal-selector",
    1445196435: "MGA-Designer",
    1448326379: "MGA-resource",
    1268961256: "pixel-pathfinder",
    1281277507: "research-bti",
    1419463966: "slide-defense-weaver",
}

def render_projects(data, zh):
    def l(en,cn): return cn if zh else en
    gh="https://github.com/"+OWNER
    lang=l("en","zh")
    current={CURATED[r["id"]]:r["name"] for r in data["repos"] if r["id"] in CURATED}
    new=[r for r in data["repos"] if r["id"] not in CURATED]
    out=[]
    cards=[]
    for key,slug,alt in [
        ('model','Cohort2Model',l('Cohort2Model · Clinical prediction in Python or R. The C-index agreed with pairwise calculations in 100 simulations.','Cohort2Model · 临床预测建模。100 组模拟数据的一致性指数均与逐对计算结果吻合。')),
        ('mga','MGA-Designer',l('MGA-Designer · Editable graphical abstracts in Illustrator. The illustration shows a fictional study.','MGA-Designer · 可编辑的医学图文摘要，配图来自虚构教学案例。')),
        ('letter','journal-cover-letter-tutorial',l('Journal Cover Letter · Draft and check a cover letter. A flagged conflict blocks submission-ready status.','Journal Cover Letter · 起草并核查投稿信。已标记的冲突未解决时，不能通过提交前校验。'))]:
        if slug not in current:
            continue
        slug=current[slug]
        cards.append(f'''  <a href="{gh}/{slug}"><picture>
    <source media="(max-width: 965px)" srcset="assets/press/{key}-{lang}-small.svg">
    <img src="assets/press/{key}-{lang}.svg" width="100%" alt="{alt}">
  </picture></a>''')
    if cards:
        out.append('<p>'+'\n'.join(cards)+'</p>')
    evidence=[
        (l('C-index&nbsp;test','一致性检验'),'Cohort2Model/blob/v1.0.0/tests/test_checks.py#L131-L151'),
        (l('Illustrator&nbsp;example','可编辑插图'),'MGA-Designer/blob/main/docs/demo.md'),
        (l('Validator&nbsp;test','冲突校验'),'journal-cover-letter-tutorial/blob/main/development/tests/test_scripts.py#L94-L118')]
    refs=[]
    for label,url in evidence:
        slug,tail=url.split('/',1)
        if slug in current:
            refs.append(f'[{label}]({gh}/{current[slug]}/{tail})')
    if refs:
        out.append(l('**Project files**','**代码与实例**')+' &nbsp; '+' · '.join(refs))
    grps=[(l('Research tools','更多科研工具'),[
        ('EpiStepLab','EpiStepLab',l('Data analysis in R','用 R 逐步分析医学公共数据')),
        ('MGA-resource','MGA-resource',l('Medical illustration library','医学插图与来源索引')),
        ('medical-journal-selector','Medical Journal Selector',l('Journal shortlists','筛选投稿期刊')),
        ('slide-defense-weaver','Slide Defense Weaver',l('Talks and Q&A rehearsal','答辩准备与追问演练'))]),
      (l('Side projects','其他作品'),[
        ('Idea2Stack','Idea2Stack',l('Software selection','软件调研和技术选型')),
        ('danggui-app',l('Danggui · 当归','当归'),l('Local planner and journal','本地计划、提醒与笔记')),
        ('research-bti','Research BTI',l('Lab personality quiz','科研团队趣味测试')),
        ('pixel-pathfinder',l('Pixel Pathfinder','像素探路者'),l('A game I co-developed','参与开发的回合制像素游戏'))])]
    cells=[]
    for title,items in grps:
        lines=[f'<a href="{gh}/{current[slug]}"><strong>{label}</strong></a> &nbsp; {desc}' for slug,label,desc in items if slug in current]
        if not lines:
            continue
        cells.append('<td width="435" valign="top">\n\n### '+title+'\n\n'+'\n\n'.join(lines)+'\n\n</td>')
    if cells:
        out.append('<table>\n<tr>\n'+'\n'.join(cells)+'\n</tr>\n</table>')
    if new:
        entries=[]
        for item in new:
            name=item["name"]
            summary=" ".join(item["description"].split())
            if len(summary)>130:
                summary=summary[:129].rstrip()+"…"
            if not summary and item["language"]!="Other":
                summary=item["language"]
            extra=' &nbsp; '+html.escape(summary) if summary else ''
            entries.append(f'<li><a href="{gh}/{name}"><strong>{name}</strong></a>{extra}</li>')
        out.append(l('### More open-source projects','### 更多开源项目'))
        out.append('<ul>\n'+'\n'.join(entries)+'\n</ul>')
    return '\n\n'.join(out)
