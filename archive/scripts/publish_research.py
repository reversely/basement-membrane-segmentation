"""Publish the same evidence map in Git and the live dashboard, without running an experiment."""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from nomad_harness.research_map import DOCS, REPORTS, research, source_link
from observation_report import report as observation_report


def percent(value):
    return 'Unavailable' if value is None else f'{value:.2%}'


def change(value, suffix=' pp'):
    if value is None:
        return 'Unavailable'
    places = 3 if 0 < abs(value) < .001 else 2
    return f'{100*value:+.{places}f}{suffix}'


def table(columns, rows):
    def line(items):
        return '| ' + ' | '.join(str(x).replace('|',r'\|') for x in items) + ' |'
    return [line(columns), line(['---']*len(columns)), *[line(row) for row in rows], '']


def anchor(item):
    raw = item['date'] + ' | ' + item['title']
    return re.sub('[^a-z0-9 -]', '', raw.lower()).replace(' ', '-')


def proposals(literature):
    return [*literature['completed'],*literature['registered'],*literature['proposals']]


def thread_page(data, area, topic, topics):
    tid = topic['id']
    lines = ['# '+topic['title'], '', '[Research map](../research-map.md) · '+area['title']+
             ' · [Open in the dashboard](http://127.0.0.1:8765/research?area='+area['id']+'&thread='+tid+')',
             '', '**'+topic['status']+'** · '+topic['decision'], '',
             '## What would distinguish the explanations?', '', topic['prediction'], '', topic['control'], '']
    if 'criterion' in topic:
        lines += ['## Why this comparison was opened','',*['- '+s for s in topic['criterion']],'',
                  f"[Evidence and literature](../maps/{topic['evidence_map']}) · "+
                  f"[Study protocol](../cycles/{topic['cycle']}/protocol.md)",'']
    for match in topic.get('contrasts',[]):
        lines += ['## How much does the second change add?', '',
                  f"{match['search']} excluded · seed offset {match['offset']} · "+
                  f"{len(match['record']['coordinates'])} matched folds. The last column is the brightness effect on W+E minus the effect on W.",'']
        rows = []
        for arm in match['record']['interactions']:
            a,b = arm['first_only'],arm['over_second']
            rows.append([arm['first'],percent(a['parent']['dice']),percent(a['candidate']['dice']),
                         change(a['delta']['dice']),percent(b['parent']['dice']),percent(b['candidate']['dice']),
                         change(b['delta']['dice']),change(arm['interaction'])])
        lines += table(['Channel','W','W + channel','Native gain','W+E','W+E + channel','Joint gain','Interaction'],rows)
        lines += ['The global channel is a negative control. Only a complete set of matched arms can enter this table. The underlying coordinates are identified in the [inner receipts](../../../artifacts/reports/'+data['studies']['development']+'/inner-receipts.json).','']
    if topic['effects']:
        rows = topic['effects']
        lines += ['## Paired results', '',
                  'Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.', '']
        lines += table(['Comparison','Scope','Parent Dice','New Dice','Change','Relative','Precision Δ','Recall Δ','Wins'],
                       [[r['name'],r['scope'],percent(r['parent']['dice']),percent(r['candidate']['dice']),
                         change(r['delta']['dice']),change(r['relative'],'%'),change(r['delta']['precision']),
                         change(r['delta']['recall']),str(r['wins'])+'/'+str(len(r['regions']))] for r in rows])
        if any('diagnostic' in row for row in rows):
            lines += ['### Did the same change help review?', '']
            lines += table(['Comparison','Scope','Recovery Δ','Faint reach Δ','Route preference Δ','Ten-slot retrieval Δ'],
                           [[r['name'],r['scope'],*[change(r['diagnostic'].get(k)) for k in ('R','F','P','Q10')]]
                            for r in rows if 'diagnostic' in r])
        sources = list(dict.fromkeys((r['run'], r['evidence']) for r in rows if not r.get('trial')))
        if sources:
            lines += [' · '.join(f'[{run} / {file}](../../../artifacts/reports/{run}/{file})' for run,file in sources),'']
    if 'trial' in topic:
        folder = '../experiments/'+topic['trial']
        links = [f'[Trial protocol]({folder}/protocol.md)',f'[Matched inputs]({folder}/registration.json)']
        if 'outcome' in topic:
            links.append(f'[Measurements]({folder}/results.json)')
        lines += [' · '.join(links),'']
    if topic.get('screening'):
        lines += ['[Score-triggered screening and next intervention](../'+topic['screening']+')','']
    if topic.get('outcome',{}).get('results',{}).get('intervention')=='threshold':
        r = topic['outcome']['results']
        m = r['objective']
        lines += ['## Achieved training '+m,'',
                  'The common target is the refit at its original training cutoff. '
                  'Only the cutoffs of the two other arms are eligible to change.','']
        lines += table(['Held out','Arm','Target','Achieved','Difference','Previous cutoff','Matched cutoff'],
                       [[g,a,percent(x['target']),percent(x['actual'][m]),f"{x['residual']*100:+.6f} pp",
                         f"{x['original']:.7g}",f"{x['threshold']:.7g}"]
                        for g,arms in r['training'].items() for a,x in arms.items()])
        pair = r['comparisons'][r['control']]['estimate']
        lines += ['## Validation against the matched control','',
                  'A training match does not guarantee a match on the held-out field.','']
        lines += table(['Region','Control '+m,'Candidate '+m,'Difference','Dice change','Omission change (nm)'],
                       [[g,percent(x['parent'][m]),percent(x['candidate'][m]),change(x['delta'][m]),
                         change(x['delta']['dice']),f"{r['omissions_nm'][r['control']][g]:+.1f}"]
                        for g,x in pair['regions'].items()])
    if 'observations' in topic:
        obs = topic['observations']
        path = '../'+obs['source'] if 'source' in obs else f"../../../artifacts/reports/{obs['run']}/{obs['evidence']}"
        lines += ['## Observed outcomes','',obs['note'],'',*table(obs['columns'],obs['rows']),
                  f"[Source records]({path})",'']
    if 'measurement' in topic:
        folder = '../experiments/'+topic['experiment']
        lines += [f'[All fields and controls]({folder}/README.md) · [Protocol]({folder}/protocol.md) · '+
                  f'[Registration]({folder}/registration.json) · [Measurements]({folder}/results.json)','',
                  f'![Mean jumps by position in each core]({folder}/phases.svg)','']
    lines += ['## Next decision','',topic['next'],'']
    if area['literature']:
        screening = area['literature'].get('screening_path','literature/'+area['id']+'/screening.json')
        lines += [f"[Screened literature and proposals](../literature/{area['id']}/README.md) · "+
                  f"[Screening decisions](../{screening})",'']
        for p in proposals(area['literature']):
            if p['id'] in topic['proposals']:
                lines += [f"**{p['stage_label']}** · [{p['title']}](../literature/agenda.md#{p['id']})",
                          '',p.get('outcome',p['requires']),'']
    lines += ['## Worklog','']
    for entry in data['entries']:
        if tid in entry['threads']:
            location = ('../cycles/journal.md#'+entry['slug'] if entry.get('timestamp')
                        else '../research-journal.md#'+anchor(entry))
            lines += [f"### {entry['title']}",'',entry['date']+' · '+entry['stage']+
                      ' · [Full entry]('+location+')','',entry['blocks'][0],'']
    lines += ['## Related questions','',
              *[f"- [{topics[t]['title']}]({t}.md)" for t in topic['related']]]
    return lines


def overview(data):
    result = data['comparison']
    v = result['estimate']
    lines = ['# Basement membrane research map','',
             'The common question is how well a predicted lung basal lamina mask follows the supplied drawing. Every segmentation is evaluated by whole-field Dice, precision and recall. Measurements on the same stretches help explain the errors.','',
             f"**{percent(v['parent']['dice'])} → {percent(v['candidate']['dice'])} Dice** "+
             f"({change(v['delta']['dice'])}, {change(v['relative'],'%')} relative) in the "+
             f"[five-region overlap comparison](../../artifacts/reports/{result['run']}/report.md). "+
             'These fields already informed the design. The adaptive procedure has no released score.','',
             lead(data)+' [Five-region comparison table](five-region.md)','',
             '[All area diagrams](maps/README.md) · [Controller journal](cycles/journal.md) · '+
             '[Open the map](http://127.0.0.1:8765/research) · [Chronological journal](research-journal.md) · '+
             '[Experiment proposals](literature/agenda.md) · [Papers by area](literature/papers.md) · [Research API](../RESEARCH_API.md)','',
             '## How the investigation moves','',
             '```mermaid','flowchart TD',
             '    observation["Paired observation and error stage"] --> review["Check existing threads and prior evidence"]',
             '    review --> area["Area worker screens Valency records"]',
             '    area --> idea["Prediction, alternative and matched control"]',
             '    idea --> decision{"New information and eligible under the protocol?"}',
             '    decision -->|No| hold["Close or defer with the reason"]',
             '    decision -->|New scientific family| proposal["Investigator proposal for a future protocol"]',
             '    decision -->|Yes| plan["Reserve every arm and fold, then freeze the design"]',
             '    plan --> work["Fit, calibrate and seal clean-field predictions"]',
             '    work --> gate{"All matched results complete?"}',
             '    gate -->|No| fix["Recover a failed job or document a block"]',
             '    fix -->|Within allowance| work',
             '    gate -->|Yes| result["Evaluate, report gains and losses, update thread"]',
             '    result -->|New failure| observation',
             '    result -->|Two supported changes| cross["Require parent, A, B and A+B on matched splits"]',
             '    cross --> decision',
             '    result -->|Search closes| close["Confirm once, lock all five decisions, release together"]',
             '```','',
             'This is the intended loop. The current implementation and the outstanding transitions are separated below.','']
    for area in data['areas']:
        lines += ['## '+area['title'],'',area['question'],'',
                  f"[Diagram and decision tree](maps/{area['id']}.md)",'']
        rows = []
        for topic in area['threads']:
            rows.append([f"[{topic['title']}](threads/{topic['id']}.md)",topic['status'],topic['decision']])
        lines += table(['Thread','Decision','Evidence'],rows)
        lit = area['literature']
        if lit:
            lines += [f"[Area review](literature/{area['id']}/README.md) · {len(lit['searches'])} searches · "+
                      f"{lit['records']} distinct IDs · {lit['counts'].get('included',0)} retained abstracts · "+
                      f"[{len(lit['proposals'])} open proposals](literature/agenda.md#{area['id']})",'']
    lines += ['## What runs today','',*table(['Step','Owner','Output','Status'],
              [[s['title'],s['owner'],s['output'],s['state']] for s in data['loop']])]
    lines += ['## Decision rules','']
    for branch in data['branches']:
        lines += ['### '+branch['case'],'',branch['action'],'']
    lines += ['## Maintenance','',
              'Edit [thread definitions](research-areas.json), the [journal](research-journal.md) and the corresponding evidence files. Run `python scripts/publish_research.py` to refresh this map and the thread pages. The dashboard reads the same sources.']
    return lines


def author(paper):
    return paper.get('first_author','Unlisted author')+(' et al.' if paper.get('author_count',0)>1 else '')


def paper_id(area, key):
    return area+'-'+re.sub('[^a-z0-9]+','-',key.lower()).strip('-')


def bibliography(data):
    index = data['review']
    lines = ['# Reviewed papers by area','',
             f"{index['queries']} Valency searches returned {index['hits']} records and {index['distinct']} distinct source IDs. "+
             f"The workers retained {index['included']} distinct IDs for {index['readings']} readings across areas. "+
             'These counts use source IDs, so two versions of a study need separate screening.','',
             'Dates refer to the first availability reported by Valency. Month and year precision are preserved. These readings cover the abstracts. Follow the linked titles for the primary sources.','',
             '[Experiment proposals](agenda.md) · [Screening protocol](README.md) · [Research map](../research-map.md)','']
    for a in data['areas']:
        lit, key = a['literature'],a['id']
        if not lit:
            continue
        queries = '../'+lit['query_path'] if 'query_path' in lit else key+'/queries.json'
        screening = '../'+lit['screening_path'] if 'screening_path' in lit else key+'/screening.json'
        lines += ['## '+a['title'],'',lit['question'],'',lit['limitations'],'',
                  f"[Review]({key}/README.md) · [Queries]({queries}) · [All screening decisions]({screening})",'']
        for p in lit['papers']:
            if p['status']!='included':
                continue
            date = p.get('first_available',{})
            when = date.get('value','Undated')+' · '+date.get('basis','date basis unavailable').replace('_',' ')
            lines += [f'<a id="{paper_id(key,p["id"])}"></a>','',
                      f"### {author(p)} · {when}",'',f"[{p['title']}]({p['url']})",'',
                      p['method']+' '+p['finding'],'','**Transfer limit** · '+p['limits'],'']
            root = key+('/rounds/'+p['round'] if p['round'] else '')
            where = '../'+p['receipt'] if p.get('receipt') else f"{root}/searches/{p['query']}.json"
            links = [f"[{p['source']} {p['id']}]({where})"]
            links += [f"[{idea['title']}](agenda.md#{idea['id']})" for idea in proposals(lit) if p['id'] in idea['sources']]
            links += [f"[Also reviewed in {other}](#{paper_id(other,p['id'])})" for other in p['also_included']]
            lines += [' · '.join(links),'']
    return lines


def agenda(data):
    lines = ['# Which question does each experiment answer?', '',
             'Each question follows a measured problem and a screened area review. The decision describes the evidence or what is missing. Only completed observations have results. Literature review cannot authorize training.','',
             '[Research map](../research-map.md) · [Reviewed papers](papers.md) · [Search procedures](README.md)','']
    topics = {t['id']:t['title'] for a in data['areas'] for t in a['threads']}
    ideas = {p['id']:p for a in data['areas'] if a['literature'] for p in proposals(a['literature'])}
    lines += table(['Question','Decision','Why'],[[f"[{p['title']}](#{key})",p['stage_label'],p.get('outcome',p['reason'])] for key,p in ideas.items()])
    for a in data['areas']:
        key,lit = a['id'],a['literature']
        if not lit:
            continue
        papers = {p['id']:p for p in lit['papers']}
        lines += [f'<a id="{key}"></a>','','## '+a['title'],'',lit['conclusion'],'']
        for p in proposals(lit):
            lines += [f'<a id="{p["id"]}"></a>','','### '+p['title'],'',
                      ' · '.join(f'[{topics[k]}](../threads/{k}.md)' for k in p['threads']),'',
                      '**'+p['stage_label']+'** · '+p.get('outcome',p['requires']),'']
            if p.get('result_thread'):
                lines += [f"[Measured comparison](../threads/{p['result_thread']}.md)",'']
            if p['depends_on']:
                lines += ['First resolve '+' and '.join(f"[{ideas[d]['title']}](#{d})" for d in p['depends_on'])+'.','']
            for k,name in [('prediction','Prediction'),('control','Matched comparison'),('measure','Measurement'),
                           ('reject','When to reject'),('cost','Cost and data')]:
                lines += ['**'+name+'** · '+p[k],'']
            lines += [' · '.join(f'[{author(papers[k])}](papers.md#{paper_id(key,k)})' for k in p['sources']),'']
    return lines


def experiment(report):
    def row(name, record):
        a, b, d = record['parent'],record['changed'],record['delta']
        return [name,percent(a['dice']),percent(b['dice']),change(d['dice']),
                change(d['dice']/a['dice'],'%') if a['dice'] else 'Unavailable',
                change(d['precision']),change(d['recall'])]
    e = report['estimate']
    columns = ['Region','Original Dice','Overlap Dice','Change','Relative','Precision Δ','Recall Δ']
    lines = ['# Overlapping tiles on the fixed W+E comparison','',
             f"**{percent(e['candidate']['dice'])} equal-region Dice** across the same nine marked images. "+
             f"The change was {change(e['delta']['dice'])} or {change(e['relative'],'%')} relative. "+
             'The comparison is exploratory. This collection has been studied already.','',
             '## What changed','',
             'Each original W+E head retained its coefficients. Frozen 224-pixel cores were evaluated every 112 pixels. Coincident predictions were averaged and the cutoff was recalibrated on the four training regions in each fold. All five folds were registered before inference. All changed predictions were saved before evaluation.','',
             '## Regions','']
    rows = [row(g, dict(v,changed=v['candidate'])) for g,v in e['regions'].items()]
    rows.append(row('Equal-region mean',dict(e,changed=e['candidate'])))
    lines += table(columns,rows)
    lines += ['## Images','',*table(['Image',*columns[1:]], [row(f,v) for f,v in report['fields'].items()]),
              '## Where predictions changed','',
              'These are pixel counts. An unmarked pixel may contain genuine tissue. These totals do not have the same weighting as the primary endpoint.','']
    keys = ('recovered','lost','new_unmarked','removed_unmarked')
    counts = [[f,*[f'{v[k]:,}' for k in keys]] for f,v in report['fields'].items()]
    counts.append(['Total',*[f"{sum(v[k] for v in report['fields'].values()):,}" for k in keys]])
    lines += table(['Image','Recovered marked','Lost marked','Added unmarked','Removed unmarked'],counts)
    lines += ['[Source data and fold identities](comparison.json) · '+
              '[Image layers and masks](http://127.0.0.1:8765/research?area=context&thread=overlap#fields) · '+
              '[Hypothesis and earlier draws](../../../docs/progress/threads/overlap.md)']
    return lines


def lead(data):
    r = data['best_fixed']
    if not r:
        return 'No subsequent candidate has beaten every required control.'
    a,d = r['candidate'],r['delta']
    return (f"**{percent(a['dice'])} Dice** for [{r['arm']}](threads/{r['trial']}.md), "
            f"{change(d['dice'])} ({change(r['relative'],'%')} relative) over archived overlap. "
            f"Precision changed by {change(d['precision'])}, recall by {change(d['recall'])}. "
            f"{r['wins']} of {len(r['regions'])} regions improved.")


def five_region(data,topics):
    from nomad_harness.data import MARKED
    baseline = data['comparison']
    rows = data['fixed_results']
    def label(row):
        design = topics[row['trial']]['registration']['design']
        if design['operator']=='fixed-loss':
            return design['objective'].replace('-',' ').capitalize()+' · '+row['arm']
        if design['operator']=='prompt-transfer':
            return 'CoFi · '+row['arm']
        return row['arm']
    lines = ['# Five regions, nine marked lung images','',lead(data),'',
             '[Research map](research-map.md) · [Controller journal](cycles/journal.md) · '
             f"[Original and overlap reference](../../artifacts/reports/{baseline['run']}/report.md)",'',
             'Hold out one acquisition region and rotate through all five. Average fields within each '
             'region, then weight the five regions equally. Feature readouts train on the other four regions '
             'with training-only cutoffs. CoFi draws three support images outside the held-out region and '
             'uses the published decoder threshold. The unit of '
             'comparison is an acquisition region. These images already informed model design. There is no '
             'external ranking or independent thickness assessment here.','',
             '## Registered candidates','',
             'The leading candidate must improve on archived overlap and every registered matched control. '
             'Rank supported candidates by unrounded Dice, breaking ties by study and arm name. Keep all '
             'measured losses. Percentage points (pp) are absolute differences. Relative gains divide the '
             'difference by the reference score.','']
    lines += table(['Candidate','Dice','vs archive','Relative','Precision','Recall','Regions improved','All controls beaten'],
                   [[f"[{label(r)}](threads/{r['trial']}.md)",percent(r['candidate']['dice']),change(r['delta']['dice']),
                     change(r['relative'],'%'),percent(r['candidate']['precision']),percent(r['candidate']['recall']),
                     f"{r['wins']}/{len(r['regions'])}",'Yes' if r['supported'] else 'No'] for r in rows])
    comparisons = [t for t in topics.values() if t.get('arm_scores')]
    if comparisons:
        lines += ['## Readout comparisons','',
                  'All arms use the same region weights. Each change is measured against the parent of that study. '
                  'Controls and diagnostics cannot replace the primary after measurement.','']
        lines += table(['Study','Readout','Role','Dice','Change','Relative','Precision','Recall','Wins'],
                       [[f"[{t['id']}](threads/{t['id']}.md)",a['title'],a['role'],percent(a['scores']['dice']),
                         change(a['delta']['dice']),change(a['relative'],'%'),percent(a['scores']['precision']),
                         percent(a['scores']['recall']),str(a['wins'])]
                        for t in comparisons for a in t['arm_scores']])
    lines += ['## Where gains came from','',
              'Changes below use archived overlap on the same fields. Recovery measures coverage along the '
              'drawing. Faint reach concerns weak sites, route preference compares marked and competing routes, '
              'and ten-slot retrieval counts targets reached within the review budget. None is a Dice score.','']
    lines += table(['Arm','Recovery','Faint reach','Route preference','Ten-slot retrieval','Placement error (nm)'],
                   [[label(r),*[change(r['diagnostics'][k]) for k in ('R','F','P','Q10')],
                     f"{r['diagnostics']['displacement_nm']:+.2f}" if r['diagnostics']['displacement_nm'] is not None
                     else 'Unavailable'] for r in rows])
    for x in sorted(rows,key=lambda item:(item['completed'],item['arm'])):
        name,arm = x['trial'],x['arm']
        topic = topics[name]
        result = topic['outcome']['results']
        case = result['cases'][arm] if 'cases' in result else result
        ref = case['reference']
        lines += ['## '+label(x),'',x['completed'][:19].replace('T',' ')+' UTC · '+
                  ('Primary candidate' if x['primary'] else 'Additional registered candidate')+
                  f" · [Protocol](experiments/{name}/protocol.md) · [All scores](experiments/{name}/results.json)",'',
                  topic['prediction'],'']
        lines += table(['Control','Control Dice','Dice gain','Relative','Precision change','Recall change','Wins'],
                       [[k,percent(s['parent']['dice']),change(s['delta']['dice']),change(s['relative'],'%'),
                         change(s['delta']['precision']),change(s['delta']['recall']),s['wins']]
                        for k in x['controls'] for s in [case['comparisons'][k]['estimate']]])
        lines += table(['Region','Archive','Candidate','Dice change','Precision change','Recall change'],
                       [[g,percent(s['parent']['dice']),percent(s['candidate']['dice']),
                         *[change(s['delta'][k]) for k in ('dice','precision','recall')]] for g,s in x['regions'].items()])
        fields = []
        for f,s in sorted(result['fields'].items()):
            a,b = [s['metrics'][k]['whole'] for k in (ref,arm)]
            fields.append([f,MARKED[f]['group'],percent(a['dice']),percent(b['dice']),
                           change(b['dice']-a['dice']),percent(b['precision']),percent(b['recall']),
                           f"{s['extra'][arm]-s['extra'][ref]:+.1f}"])
        lines += table(['Field','Region','Archive','Candidate','Dice change','Precision','Recall','Longest omission change (nm)'],fields)
        lines += ['Positive omission changes mean longer missed stretches along the drawing. '
                  'The microscope scale converts lengths to nanometres. These values do not measure membrane thickness.','',
                  '**Next question** · '+topic['next'],'']
    return lines


def cycle_journal(data):
    lines = ['# Controller journal','',
             '[Earlier entries](../research-journal.md) · [Threads](../research-map.md) · [Research areas](../maps/README.md)','',
             'Entries follow the completion time in UTC. Each decision links to the recorded output, the matched measurements and the corresponding research thread. '
             'Field aliases in an investigator packet are scoped to its development search. The evidence pointers in the linked decision identify the original measurements.','']
    for item in data['entries']:
        if 'timestamp' not in item:
            continue
        links = [f"[{k}](../threads/{k}.md)" for k in item['threads']]
        lines += [f'<a id="{item["slug"]}"></a>','',f"## {item['date']} | {item['title']}",'',
                  ' · '.join([item['stage'],*links,f"[Source](../{item['source']})"]),'']
        for paragraph in item['blocks']:
            lines.extend([paragraph,''])
    return lines


def matrix_report(item,topic):
    group,review = item['matrix'],item['review']['findings']
    h = item['authority']
    cells = group['cells']
    lines = ['# Which interventions work together?','',
             '[Control policy](authority.json) · [Trial inputs](registration.json) · '
             '[Investigator proposal](protocol.md) · [Decision thread](../../threads/'+item['id']+'.md)','',
             topic['decision'],'',h['authority'],'',*h['limitations'],'','## Complete design','',
             'The arrows connect cells differing by one factor. Each comparison uses the same omitted region, '
             'sampled training pixels and original inference grid.','', '```mermaid','flowchart TD']
    ids = {name:'m'+str(i) for i,name in enumerate(cells)}
    for name,parts in cells.items():
        label = ' + '.join(parts) or 'W+E'
        lines.append(f'    {ids[name]}["{label}"]')
    for name,parts in cells.items():
        for part in parts:
            prior = '-'.join(sorted(set(parts)-{part})) or 'parent'
            lines.append(f'    {ids[prior]} --> {ids[name]}')
    lines += ['    classDef measured fill:#e1f5ef,stroke:#196a57,color:#1d4b42',
              '    class '+','.join(ids[k] for k,v in cells.items() if len(v)<2)+' measured',
              '```','','The green cells reuse the original verified maps and training cutoffs. '
              'Every other cell requires fresh fits.','']
    if 'outcome' in topic:
        r = topic['outcome']['results']
        regions = sorted(r['effects'][r['candidate']]['best']['regions'])
        lines += ['## Measured effects','',
                  *table(['Cell','Dice','vs parent','vs strongest single','Relative to strongest','Interaction'],
                         [[name,percent(x['parent']['candidate']['dice']),change(x['parent']['delta']['dice']),
                           change(x['best']['delta']['dice']),change(x['best']['relative'],'%'),
                           change(r['interactions'][name]) if name in r['interactions'] else 'Single']
                           for name,x in r['effects'].items()]),
                  '## Regional differences from the strongest single','',
                  'The final column requires a positive average difference from the best single and every '
                  'immediate subset. A qualifying combination can still decline in individual regions.','',
                  *table(['Cell',*regions,'Smallest gain','Qualifies'],
                         [[name,*[change(x['best']['regions'][g]['delta']['dice']) for g in regions],
                           change(min(v['delta']['dice'] for v in (x['best'],*x['additions'].values()))),
                           'Yes' if name in r['accepted'] else 'No']
                          for name,x in r['effects'].items() if len(x['additions'])>1]),
                  '## Conditional interactions','',
                  'Each row measures the extra benefit of the first change when the second is enabled. '
                  'The remaining enabled changes stay fixed. A negative interaction can coexist with a '
                  'positive total effect.','',
                  *table(['First','Second','Also enabled','Interaction'],
                         [[v['first'],v['second'],v['condition'],change(v['interaction'])] for v in r['conditional']]),
                  '[Full release and field-level outcomes](results.json)','']
        if item.get('report'):
            v = item['report']['review']
            lines += ['## Investigator interpretation','',v['conclusion'],'',v['interactions'],'',v['counterexample'],'',
                      '## What happens next','',
                      f"{len(r['accepted'])} combinations qualified. The [transfer rule]"
                      f"(../../cycles/{topic['registration']['design']['cycle']}/transfer.md) "
                      'advances all of them. Investigator preferences cannot remove any.','']
    lines += ['## Valency review','',review['finding'],'',review['limits'],'',review['prediction'],'']
    papers = {p['id']:p for q in item['searches'] for p in q['papers']}
    for q in item['searches']:
        lines += ['- '+q['query']['arguments']['query']]
    lines += ['']
    def citation(k):
        p = papers[k]
        url = source_link(p)
        return f"[{p['title']}]({url})" if url else p['title']
    lines += table(['Work','Decision','Reason'],[[citation(s['id']),s['status'],s['reason']]
                   for s in review['screening']])
    return lines


def publish(check=False):
    data = research()
    report = data['comparison']
    pages = {DOCS/'research-map.md':overview(data), REPORTS/report['run']/'report.md':experiment(report)}
    pages[DOCS/'literature'/'papers.md'] = bibliography(data)
    pages[DOCS/'literature'/'agenda.md'] = agenda(data)
    pages[DOCS/'cycles'/'journal.md'] = cycle_journal(data)
    topics = {t['id']:t for a in data['areas'] for t in a['threads']}
    pages[DOCS/'five-region.md'] = five_region(data,topics)
    for program in data['cycles']:
        for record in program['matrices']:
            path = DOCS/'experiments'/record['id']/'README.md'
            pages[path] = matrix_report(record,topics[record['id']])
    for area in data['areas']:
        for topic in area['threads']:
            pages[DOCS/'threads'/(topic['id']+'.md')] = thread_page(data,area,topic,topics)
            if 'measurement' in topic:
                path = DOCS/'experiments'/topic['experiment']
                plan = json.loads((path/'registration.json').read_text(encoding='utf-8'))
                pages[path/'README.md'],pages[path/'phases.svg'] = observation_report(topic,plan,table)
    for path, lines in pages.items():
        content = '\n'.join(lines).rstrip()+'\n'
        if check:
            if not path.is_file() or path.read_text(encoding='utf-8') != content:
                raise ValueError('Republish changed evidence at '+str(path))
        elif not path.is_file() or path.read_text(encoding='utf-8')!=content:
            path.parent.mkdir(exist_ok=True, parents=True)
            from tempfile import NamedTemporaryFile
            with NamedTemporaryFile('w',dir=path.parent,delete=False,encoding='utf-8',newline='\n') as output:
                output.write(content)
            Path(output.name).replace(path)
    print('Checked' if check else 'Published',len(topics),'threads from',len(data['entries']),'journal entries.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    publish(parser.parse_args().check)
