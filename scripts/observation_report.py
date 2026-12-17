"""Publish paired score jumps directly from the registered observation and its field profiles."""
from statistics import mean


def phase_means(data, fields):
    groups = sorted({s['group'] for s in fields.values()})
    def value(group, kind, i):
        return mean(mean(axis[kind][i] for axis in data['profiles'][f].values())
                    for f,s in fields.items() if s['group']==group)
    return {kind:[mean(value(g,kind,i) for g in groups) for i in range(len(data['grid']['phases']))]
            for kind in ('parent','overlap','clean')}


def chart(data, series):
    phases, stride = data['grid']['phases'],data['grid']['stride']
    width, gap, left = 1100, 976/len(phases), 90
    colors = dict(parent='#356097',overlap='#087862',clean='#788491')
    text,muted,rule = '#14283C','#4D6174','#D8E1E8'
    parts = [
        f'<svg viewBox="0 0 {width} 640" width="{width}" height="640" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="name desc">',
        '<title id="name">Do jumps coincide with the tile joins?</title>',
        '<desc id="desc">Mean absolute jumps across adjacent pixels at each token-aligned line. The two score profiles use the same scale. The clean image uses grayscale units.</desc>',
        '<rect width="100%" height="100%" rx="14" fill="white"/>',
        '<g font-family="Segoe UI, Helvetica, Arial, sans-serif">']
    def label(x,y,message,size=15,weight=400,color=text,align='start'):
        parts.append(f'<text x="{x:.1f}" y="{y}" fill="{color}" text-anchor="{align}" font-size="{size}" font-weight="{weight}">{message}</text>')
    def rect(x,y,w,h,color):
        parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}"/>')
    label(32,43,'Where the score jumps',28,650)
    label(32,71,'Mean absolute difference between adjacent pixels at each position within a core',17,400,muted)
    for x,k,name in [(743,'parent','Original grid'),(904,'overlap','Overlap')]:
        rect(x,31,16,16,colors[k])
        label(x+23,45,name,16,600)
    for index,(keys,top,height,name) in enumerate([(('parent','overlap'),156,218,'Score jump  ·  logits'),
                                                  (('clean',),458,85,'Clean image  ·  grayscale levels')]):
        label(32,top-42,name,17,650)
        limit = max(max(series[k]) for k in keys)
        scale = height/(limit*1.06)
        for i,p in enumerate(phases):
            x = left+i*gap
            if p in (0,stride):
                rect(x,top-7,gap,height+7,'#EDF3F7')
                if not index:
                    label(x+gap/2,top-13,'Original join' if p==0 else 'Added join',14,600,muted,'middle')
        for i in range(3):
            y = top+height-i*height/2
            rect(left,y,976,1,rule)
            label(left-14,y+5,f'{i*height/2/scale:.2f}',13,400,muted,'end')
        for i,p in enumerate(phases):
            x = left+(i+.5)*gap
            w = .64*gap/len(keys)
            for j,k in enumerate(keys):
                h = series[k][i]*scale
                x0 = x+(j-len(keys)/2)*w
                parts.append(f'<g><title>{k}, {p} px, {series[k][i]:.6f}</title>')
                rect(x0+1,top+height-h,w-2,h,colors[k])
                parts.append('</g>')
            if index:
                label(x,569,p,14,650 if p in (0,stride) else 400,muted,'middle')
    label(578,608,'Distance from original core edge in pixels',17,600,text,'middle')
    return parts+['</g>','</svg>']


def report(topic, plan, table):
    data, fields = topic['measurement'],plan['inputs']['fields']
    series = phase_means(data,fields)
    main = data['mean']
    a,b,clean = (main[k] for k in ('parent','overlap','clean'))
    def pair(row, key):
        return f"{row['parent'][key]:.3f} → {row['overlap'][key]:.3f}"
    def percent(x):
        return f'{x:.2%}' if x is not None else 'Unavailable'
    def row(name,r):
        return [name,pair(r,'old'),pair(r,'added'),pair(r,'total'),percent(r['removed']),r['decision']]
    columns = ['Unit','Original join','Added join','Sum of excesses','Reduction','Interpretation']
    lines = ['# '+topic['title'],'','[Research thread](../../threads/'+topic['id']+'.md) · '+
             '[Protocol](protocol.md) · [Registered inputs](registration.json) · [Results](results.json)','',
             topic['decision'],'',
             f"{plan['inputs']['search']} excluded · {len(data['regions'])} development regions · {len(fields)} matched fields · "+
             f"draw offset {plan['design']['seed_offset']}. No additional fitting, prediction or drawing access.",'',
             '![Score and grayscale jumps at each token phase](phases.svg)','',
             'The chart shows the raw differences. The tables below subtract each map’s mean jump at the other token phases. '+
             'Each axis is weighted equally within a field, fields equally within a region, and regions equally overall.','',
             '## Original and added joins','',
             *table(columns,[row(g,r) for g,r in data['regions'].items()]+[row('Mean',main)]),
             '## Fields and axes','',
             *table(columns,[row(f,r) for f,r in data['fields'].items()]+[row(k+' axis',r) for k,r in data['axes'].items()]),
             '## Controls','',
             f"The clean image has excesses of {clean['old']:+.3f} and {clean['added']:+.3f} against a mean jump of {clean['reference']:.3f} grayscale levels. "+
             'These values are in different units from the logits.','',
             f"**Exploratory comparison after registration** · The reference jump fell from {a['reference']:.3f} to {b['reference']:.3f} logits "+
             f"({percent(1-b['reference']/a['reference'])}). The sum of both excesses fell {percent(main['removed'])}. "+
             'A general reduction in score variation is also compatible with these observations. This comparison cannot tell which tile supplied the more accurate prediction.','',
             '## Existing segmentation evidence','',
             'These are the original first-draw changes in percentage points. The earlier seam bands span more pixels than the adjacent pairs used here.','']
    def change(value):
        return f'{value*100:+.2f}' if value is not None else 'Unavailable'
    lines += table(['Area','Dice','Precision','Recall','Route preference'],
                   [[k.title(),*[change(data['performance'][k][m]) for m in ('dice','precision','recall','P')]]
                    for k in ('whole','seam','interior')])
    lines += ['## Mean absolute jumps by position','',
              *table(['Position (px)','Original logits','Overlap logits','Grayscale levels'],
                     [[pos,*[f'{series[k][i]:.6f}' for k in ('parent','overlap','clean')]]
                      for i,pos in enumerate(data['grid']['phases'])]),
              '## What remains unresolved','',topic['next'],'',
              f"Registration `{data['registration']}`",'',f"Measurement `{data['result_digest']}`"]
    return lines,chart(data,series)
