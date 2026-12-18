"""Inspect real research records in one visible browser tab on desktop and phone widths."""
import argparse
import json
from pathlib import Path
import re
import sys

from playwright.sync_api import Error as BrowserError, sync_playwright


def inspect(url, output):
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as api:
        browser = api.chromium.launch(channel='msedge' if sys.platform=='win32' else None, headless=False)
        page = browser.new_page(viewport=dict(width=1440, height=1000))
        errors = []
        def observe_navigation(frame):
            if frame==page.main_frame:
                print('Opened',frame.url,flush=True)
        page.on('framenavigated',observe_navigation)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('response', lambda r: errors.append(f'{r.status} {r.url}')
                if r.status >= 400 and '/api/' in r.url else None)
        page.set_default_timeout(12000)

        def research_page(destination):
            # A publication requires a complete reconstruction of historical
            # scores. Check the data response and the DOM separately.
            with page.expect_response(url+'/api/research',timeout=60000) as received:
                if isinstance(destination,str):
                    page.goto(url+destination)
                else:
                    destination.click()
            response = received.value
            assert response.ok,(response.status,response.text())
            assert response.finished() is None
            page.wait_for_function("""() => !document.querySelector('#alert').hidden ||
                document.querySelector('#workspace')?.childElementCount>0""")
            assert page.locator('#alert').is_hidden(),page.locator('#alert').inner_text()

        def verified_images():
            # Publishing a new paper or trial invalidates both indexes. The
            # live desk can already be visible during the independent replay.
            page.wait_for_function("""() => !!workspace?.revision && verified?.revision===workspace.revision
                && imageData?.revision===workspace.revision""",timeout=60000)
            page.wait_for_selector('#imagePreviews img')

        def snapshot(name):
            text = page.locator('body').inner_text()
            if re.search(r' \? |\ufffd|\u00c3|\u00c2|\u00e2\u20ac', text):
                raise AssertionError('Broken text in ' + name)
            page.screenshot(path=output/(name+'.png'))
            page.set_viewport_size(dict(width=390,height=850))
            width = page.evaluate('document.documentElement.scrollWidth')
            if width > 390:
                page.screenshot(path=output/(name+'-overflow.png'))
                errors.append(f'{name} mobile width {width}')
            page.set_viewport_size(dict(width=1440,height=1000))
            print(name, page.title(), flush=True)

        try:
            # Hold the real journal request while the live ledger and agent
            # channels render. Continue the same request, without mocking data.
            pending = []
            def hold(request):
                pending.append(request)
            page.route('**/api/overview',hold)
            with page.expect_request('**/api/overview'):
                page.goto(url+'/')
            page.wait_for_selector('#workLanes')
            page.wait_for_selector('#verification')
            page.wait_for_function('() => !!activity')
            assert page.evaluate("""() => workspace && !verified &&
                work.filter(row=>activeStates.has(row.state)).length===Number(document.querySelector('#activeCount').textContent)
                && work.filter(row=>row.state==='queued').length===workspace.trial_queue.length
                && !document.querySelector('#currentWork .superseded')""")
            snapshot('live-before-journal')
            outputs = page.locator('#workFilters [data-view="outputs"]')
            before = outputs.bounding_box()
            outputs.click()
            assert page.url==url+'/' and outputs.get_attribute('aria-pressed')=='true',page.url
            assert len(pending)==1
            pending[0].continue_()
            page.unroute('**/api/overview',hold)
            verified_images()
            assert page.evaluate('() => verified.revision===workspace.revision && imageData.revision===workspace.revision')
            assert page.evaluate("""() => verified.waiting_studies.every(study=>
                work.some(row=>row.state==='planned'&&row.href.endsWith('#plan-'+study.id)
                  && !activeStates.has(row.state)) && !workspace.trial_queue.some(t=>t.id===study.id))""")
            assert outputs.get_attribute('aria-pressed')=='true'
            after = outputs.bounding_box()
            for axis,size in [('x','width'),('y','height')]:
                centre = before[axis]+before[size]/2
                assert after[axis]<=centre<=after[axis]+after[size], (before,after)
            page.get_by_role('link', name='Masks and differences for Fixed W+E overlap comparison').wait_for()
            page.locator('#workFilters [data-view="recent"]').click()
            page.wait_for_function("""Array.from(document.querySelectorAll('#imagePreviews img'))
                .every(image=>image.complete && image.naturalWidth>0)""")
            assert not page.locator('#currentWork .unconfirmed, #currentWork .superseded').count()
            assert page.locator('#currentBreakdown').inner_text()
            assert page.get_by_role('link',name='Microscopy').get_attribute('href')=='/microscopy'
            assert page.locator('.brand').inner_text()=='INTERPLANE'
            scores=page.request.get(url+'/api/image-overview').json()
            comparison=scores.get('strongest_readout_control')
            if comparison and scores['best_fixed'] and comparison['scores']['dice']>scores['best_fixed']['candidate']['dice']:
                link=page.locator('#fixedSummary .readout-control a')
                assert comparison['trial'] in link.get_attribute('href')
                assert f"{comparison['scores']['dice']:.2%}" in link.inner_text()
            snapshot('dashboard-links')
            page.locator('.site-nav').get_by_role('link',name='Method',exact=True).click()
            page.wait_for_selector('#brief math')
            document=page.request.get(url+'/api/method').json()
            original=(Path(__file__).resolve().parents[1]/'docs/INTERPLANE.md').read_text(encoding='utf-8')
            assert document['markdown']==original
            assert page.locator('#brief h2').count()==len(re.findall('^## ',original,re.M))
            assert page.locator('#brief .equation math').count()==original.count('$$')//2
            assert page.locator('#brief math').count()==original.replace('$$','$').count('$')//2
            snapshot('method')
            page.locator('#documents').get_by_role('link',name='Evidence map',exact=True).click()
            evidence=page.request.get(url+'/api/method/evidence').json()['markdown']
            diagrams=len(re.findall(r'^```mermaid\s*$',evidence,re.M))
            assert diagrams>0
            page.wait_for_function("n=>document.querySelectorAll('#brief .diagram svg').length===n",arg=diagrams)
            for i,chart in enumerate(page.locator('#brief .diagram').all()):
                chart.scroll_into_view_if_needed()
                assert chart.locator('svg').is_visible()
                assert chart.locator('svg .node').count()>0
                snapshot('method-evidence'+('-'+str(i+1) if i else ''))
            page.locator('#documents').get_by_role('link',name='Literature',exact=True).click()
            page.wait_for_selector('#brief table')
            for link in page.locator('#brief a[href^="#"]').all():
                assert page.evaluate('id=>!!document.getElementById(id)',link.get_attribute('href')[1:])
            snapshot('method-literature')
            page.get_by_role('link',name='Challenge',exact=True).click()
            page.wait_for_selector('#brief h1')
            source=page.request.get(url+'/api/challenge').json()
            sections=[s[3:] for s in source['markdown'].splitlines() if s.startswith('## ')]
            assert page.locator('#brief h2').all_inner_texts()==sections
            assert page.locator('#brief table').count()==source['markdown'].count('|---|---|---|')
            page.wait_for_function("document.querySelector('#brief figure img')?.naturalWidth>0")
            snapshot('challenge')
            page.get_by_role('link',name='Study inputs',exact=True).click()
            page.wait_for_selector('#calibrations a')
            assert page.locator('#calibrations a').count()==sum(f['marked'] for f in source['study']['fields'])
            snapshot('challenge-inputs')
            field=next(f['field'] for f in source['study']['fields'] if f['marked'])
            page.locator('#calibrations').get_by_text(field,exact=True).click()
            verified_images()
            assert page.locator('#imageField').input_value()==field
            page.wait_for_selector('#workLanes')
            page.locator('#work-heading').evaluate("(header)=>header.scrollIntoView({block:'start'})")
            assert page.evaluate("""() => {
                const queued=work.filter(row=>row.state==='queued');
                const waiting=document.querySelectorAll('#currentWork .queued');
                const active=work.filter(row=>activeStates.has(row.state));
                return waiting.length===queued.length&&Number(document.getElementById('activeCount').textContent)===active.length
                    &&queued.every(row=>row.href&&row.plan&&!row.agent&&!row.numeric);
            }""")
            snapshot('overview')
            page.locator('#workFilters [data-view="active"]').click()
            assert not page.locator('#workRows .queued, #workRows .blocked, #workRows .superseded, #workRows .unconfirmed').count()
            page.locator('#workFilters [data-view="attention"]').click()
            assert not page.locator('#workRows .superseded, #workRows .unconfirmed').count()
            page.locator('#workFilters [data-view="history"]').click()
            retired = page.locator('#workRows .work-row:has(.superseded)')
            for item in retired.all():
                assert item.locator('.work-output a').get_attribute('href').startswith('/research?')
            snapshot('activity-history')
            runs=page.request.get(url+'/api/overview').json()['runs']
            studies=[r for r in runs if r.get('adaptive_study')]
            if studies:
                run=studies[-1]
                page.get_by_role('link',name='Adaptive study · '+run['id'],exact=True).click()
                page.wait_for_selector('#adaptiveProgress')
                assert page.locator('#title').inner_text()==run['id']
                assert page.locator('#adaptiveRegions button').count()==len(run['adaptive_study']['regions'])
                assert 'predictions' in page.locator('#adaptiveUsage').inner_text()
                snapshot('adaptive-study')
                last=page.locator('#adaptiveRegions button').last
                region=last.get_attribute('data-region')
                last.click()
                assert page.locator('#search').input_value()==region
                page.goto(url+'/')
                page.wait_for_selector('#workLanes')
            page.locator('#workFilters [data-view="outputs"]').click()
            page.get_by_role('link', name='Masks and differences for Fixed W+E overlap comparison').wait_for()
            research_page(page.get_by_role('link', name='Research map', exact=True))
            page.wait_for_selector('.reading .resultCard')
            snapshot('context')
            questions=page.evaluate("""() => Object.values(topics).filter(t=>t.trigger)
                .map(t=>[t.id,t.area,t.trigger.branch])""")
            for name,area,branch in questions:
                research_page('/research?area='+area+'&thread='+name+'#scoredQuestion')
                page.wait_for_selector('#scoredQuestion')
                assert page.evaluate("""() => {
                    const q=thread.trigger;
                    const row=document.querySelector('#scoredQuestion .metricRow');
                    if(!row.innerText.includes(pct(q.current.dice)))return false;
                    for (const arm of thread.arm_scores||[]){
                        const line=document.querySelector('#readouts tr[data-arm="'+arm.arm+'"]');
                        if(!line||!line.innerText.includes(pct(arm.scores.dice))||!line.innerText.includes(arm.role))return false;
                    }
                    const bars=document.querySelectorAll('#scoredQuestion .regionSignal div');
                    if(q.signal && bars.length!==Object.keys(q.signal.contrasts.centerline.regions).length)return false;
                    const live=data.trials.find(t=>t.id===thread.trial);
                    if(!live||live.status!=='running'||!live.stages.length)return true;
                    const current=live.stages.find(s=>s.phase===live.current?.phase)||live.stages.at(-1);
                    const p=document.querySelector('#scoredQuestion progress');
                    return !!p&&p.value===current.done&&p.max===current.total;
                }""")
                snapshot('question-'+branch)
            transfers=page.evaluate("""() => Object.values(topics)
                .filter(t=>t.registration?.design?.operator==='serial-transfer').map(t=>[t.id,t.area])""")
            for name,area in transfers:
                research_page('/research?area='+area+'&thread='+name+'#serialQuestion')
                page.wait_for_selector('#serialQuestion')
                assert page.evaluate("""() => {
                    const d=thread.registration.design;
                    const panel=document.querySelector('#serialQuestion');
                    if(!panel.innerText.includes(d.held)||!panel.innerText.includes(pct(d.serial_baseline.dice)))return false;
                    if(thread.outcome)return panel.innerText.includes(pct(thread.outcome.results.scores[d.primary].dice))
                        &&!!document.querySelector('#outcomes table');
                    const record=data.trials.find(t=>t.id===thread.trial);
                    if(record?.status!=='running'||!record.current)return true;
                    const stage=record.stages.find(s=>s.phase===record.current.phase);
                    const p=panel.querySelector('progress');
                    return p?.value===stage.done&&p.max===stage.total&&panel.innerText.includes('Serial face '+record.current.fold);
                }""")
                snapshot('recognition-'+name)
                transfer=page.evaluate("""() => ({
                  visible:!!thread.outcome&&!!data.images,
                  held:thread.registration.design.held,
                  arm:thread.registration.design.primary,
                  planes:Object.keys(thread.outcome?.results.predictions||{})
                })""")
                if transfer['visible']:
                    panel=page.locator('#serialEvidence')
                    held=transfer['held']
                    canvas=panel.locator('canvas[data-face="'+held+'"]')
                    canvas.wait_for(timeout=30000)
                    assert canvas.get_attribute('data-arm')==transfer['arm']
                    assert canvas.get_attribute('data-show')=='difference'
                    assert panel.evaluate("""p=>{const r=thread.outcome.results;
                      return p.querySelector('.metricRow').textContent.includes(
                        r.predictions[r.held].coverage[r.candidate].selected.toLocaleString())}""")
                    assert canvas.evaluate('n=>n.width>0&&n.height>0')
                    panel.get_by_label('Show',exact=True).select_option('difference')
                    assert canvas.get_attribute('data-show')=='difference'
                    panel.scroll_into_view_if_needed()
                    snapshot('serial-marked-'+name)
                    clean=next(k for k in transfer['planes'] if k!=held)
                    panel.get_by_label('Serial face',exact=True).select_option(clean)
                    panel.locator('canvas[data-face="'+clean+'"]').wait_for(timeout=30000)
                    assert panel.get_by_label('Show',exact=True).input_value()=='mask'
                    assert panel.locator('option[value="difference"]').is_disabled()
                    assert 'no drawing' in panel.inner_text()
                    panel.get_by_label('Show',exact=True).select_option('votes')
                    snapshot('serial-votes-'+name)
                elif not transfer['planes']:
                    assert not page.locator('#serialEvidence').count()
                    response=page.request.get(url+'/api/serial-face',params={
                        'trial':name,'plane':transfer['held'],'arm':transfer['arm']})
                    assert response.status==403
            evidence=page.evaluate("""() => Object.values(topics).filter(t=>t.criterion)
                .map(t=>[t.id,t.area])""")
            for name,area in evidence:
                research_page('/research?area='+area+'&thread='+name+'#evidenceQuestion')
                page.wait_for_selector('#evidenceQuestion')
                assert page.evaluate("""() => {
                    const panel=document.querySelector('#evidenceQuestion');
                    if(!thread.criterion.every(line=>panel.textContent.includes(line)))return false;
                    if(thread.status==='Queued'&&!panel.querySelector('.trialProgress')?.innerText.includes('supervisor'))
                        return false;
                    if(thread.outcome){
                        const rows=thread.observations.rows.length;
                        return panel.innerText.includes(thread.decision)&&
                            [...document.querySelectorAll('.resultCard table')].some(t=>t.rows.length===rows+1);
                    }
                    const record=data.trials.find(t=>t.id===thread.trial);
                    if(record?.status!=='running'||!record.current)return true;
                    const step=record.stages.find(s=>s.phase===record.current.phase);
                    const bar=panel.querySelector('progress');
                    return bar?.value===step.done&&bar.max===step.total&&panel.innerText.includes(record.current.fold);
                }""")
                snapshot('evidence-'+name)
                if page.evaluate("thread.registration?.design?.operator==='axis-budget'"):
                    panel=page.locator('#allocationEvidence')
                    if not page.evaluate('!!thread.outcome'):
                        assert panel.get_attribute('data-state')=='locked'
                        assert not panel.locator('select,img').count()
                    else:
                        assert panel.get_attribute('data-state')=='released'
                        assert panel.locator('#allocationDecision').is_visible()
                        for field,grid,budget in [('T38','overlap','1.0'),('T46','original','0.8')]:
                            for key,value in [('Field',field),('Grid',grid),('Budget',budget)]:
                                panel.locator('#allocation'+key).select_option(value)
                            page.wait_for_function("""([f,g,b])=>{
                                const p=document.querySelector('#allocationEvidence');
                                const r=thread.outcome.results, d=thread.registration.design;
                                const item=r.evaluations[f][g].budgets[b];
                                if(p.dataset.state!=='released'||
                                   !p.querySelector('#allocationStatus').textContent.includes(item.k.toLocaleString('en-US'))||
                                   !p.querySelector('#allocationTies')||!p.querySelector('#allocationRegions'))return false;
                                if(!data.images)return true;
                                const images=p.querySelectorAll('#allocationImages img');
                                return images.length===d.arms.length&&d.arms.every((a,i)=>{
                                  const img=images[i],label=g+'-'+a+'-'+Math.round(Number(b)*100);
                                  const url=new URL(img.src).searchParams;
                                  return img.complete&&img.naturalWidth===512&&img.dataset.arm===label&&
                                    url.get('arm')===label&&url.get('field')===f&&url.get('policy')==='deployed'&&
                                    img.closest('figure').innerText.includes(pct(item.arms[a].whole.recall));
                                });
                            }""",arg=[field,grid,budget])
                            panel.scroll_into_view_if_needed()
                            snapshot('allocation-'+grid)
                        page.reload()
                        page.wait_for_selector('#allocationEvidence[data-state=released]')
                        assert [panel.locator('#allocation'+k).input_value() for k in ('Field','Grid','Budget')]==[field,grid,budget]
                if page.evaluate("thread.registration?.design?.operator==='depth-pairing'"):
                    panel=page.locator('#pairingEvidence')
                    if not page.evaluate('!!thread.outcome'):
                        assert 'Locked until publication' in panel.inner_text()
                        assert not panel.locator('select,img').count()
                    else:
                        for policy in ('deployed','matched'):
                            panel.locator('#pairingPolicy').select_option(policy)
                            page.wait_for_function("""policy=>{
                                const p=document.querySelector('#pairingEvidence');
                                const {pair,field,grid,control,candidate}=p.dataset;
                                const arms=thread.outcome.results.observations[pair][field][grid].arms;
                                if(p.dataset.policy!==policy)return false;
                                return [control,candidate].every((a,i)=>{
                                  const point=policy==='matched'?arms[a].matched:arms[a];
                                  if(!p.querySelector('#pairingScores').textContent.includes(pct(point.whole.dice)))return false;
                                  if(!data.images)return true;
                                  const img=p.querySelectorAll('#pairingImages img')[i],label=pair+'-'+grid+'-'+a;
                                  return img?.complete&&img.naturalWidth===512&&img.dataset.arm===label&&
                                    img.dataset.policy===policy&&new URL(img.src).searchParams.get('field')===field;
                                });
                            }""",arg=policy)
                            panel.scroll_into_view_if_needed()
                            snapshot('pairing-'+policy)
                if page.evaluate("thread.registration?.design?.operator==='flank-alignment'"):
                    panel=page.locator('#flankEvidence')
                    panel.locator('#flankStatus').wait_for()
                    if page.evaluate('!!thread.superseded_by'):
                        assert 'Stopped' in panel.inner_text() and not panel.locator('select,svg').count()
                        if page.evaluate('!!topics[thread.superseded_by]'):
                            assert page.evaluate('thread.superseded_by') in panel.locator('a').get_attribute('href')
                    elif not page.evaluate('!!thread.outcome'):
                        assert not panel.locator('select,svg').count() and 'Locked' in panel.inner_text()
                    else:
                        field,undrawn=page.evaluate("""() => {
                          const r=thread.outcome.results;
                          return [Object.keys(r.evaluations).sort().sort((a,b)=>
                            Math.abs(r.summary.fields[b].delta.value)-Math.abs(r.summary.fields[a].delta.value))[0],
                            Object.keys(r.predictions).find(f=>!r.evaluations[f])];
                        }""")
                        assert panel.locator('#flankField').input_value()==field
                        panel.locator('#flankField').select_option(field)
                        for select in ('#flankOffset','#flankWindow'):
                            element=panel.locator(select)
                            element.select_option(index=element.locator('option').count()-1)
                        assert panel.evaluate("""p=>{
                          const r=thread.outcome.results,f=p.dataset.field;
                          const v=r.predictions[f],s=r.summary.fields[f].shifted_hits;
                          const last=r.evaluations[f].shifts.at(-1);
                          const params=new URL(location.href).searchParams;
                          return p.dataset.scored==='true' && p.dataset.offset===String(last.offset)
                            && p.dataset.window===v.aligned.order.at(-1)
                            && ['field','offset','window'].every(k=>params.get(k)===p.dataset[k])
                            && p.querySelectorAll('#flankSlots button').length===3*v.geometry.slots
                            && p.querySelectorAll('#flankProfiles svg').length===2
                            && p.querySelector('#flankMean').title===s.numerator+' / '+s.denominator+' hits'
                            && p.querySelector('#flankPaired').innerText.includes('Retained · '+last.retained_count+'.');
                        }""")
                        panel.scroll_into_view_if_needed()
                        snapshot('flank-aligned')
                        panel.locator('#flankField').select_option(undrawn)
                        assert panel.get_attribute('data-scored')=='false' and not panel.locator('#flankMean').count()
                        assert 'No drawing for '+undrawn in panel.inner_text()
                        assert panel.locator('#flankProfiles svg').count()==2
                        snapshot('flank-unscored')
                if page.evaluate("['spatial-head','field-centering'].includes(thread.registration?.design?.operator)"):
                    panel=page.locator('#readoutEvidence')
                    panel.wait_for()
                    design=page.evaluate('thread.registration.design')
                    spatial=design['operator']=='spatial-head'
                    if not page.evaluate('!!thread.outcome'):
                        assert 'after all nine fields' in panel.inner_text() and not panel.locator('select,img').count()
                        response=page.request.get(url+'/api/trial-image',params={
                            'trial':name,'field':'T28','arm':'overlap-'+design['primary']})
                        assert response.status==403
                    else:
                        for field,grid in zip(('T28','T38'),design['grids'],strict=True):
                            panel.get_by_label('Field',exact=True).select_option(field)
                            panel.get_by_label('Grid',exact=True).select_option(grid)
                            for control in design['controls']:
                                panel.get_by_label('Compare with',exact=True).select_option(control)
                                for policy in (('deployed','matched') if spatial else ('deployed',)):
                                    if spatial:
                                        panel.get_by_label('Cutoff',exact=True).select_option(policy)
                                    page.wait_for_function("""([f,g,c,p])=>{
                                      const panel=document.getElementById('readoutEvidence');
                                      const d=thread.registration.design,row=thread.outcome.results.fields[f];
                                      if(panel.querySelectorAll('table tr').length!==1+d.arms.length)return false;
                                      return !data.images || [c,d.primary].every((a,i)=>{
                                        const img=panel.querySelectorAll('.profile-images img')[i],label=g+'-'+a;
                                        if(!img?.complete||img.naturalWidth!==512||img.dataset.arm!==label)return false;
                                        const params=new URL(img.src).searchParams;
                                        const value=p==='matched'?row.matched[g][a]:row.metrics[label];
                                        return params.get('field')===f && params.get('arm')===label &&
                                          params.get('policy')===p && img.closest('figure').innerText.includes(
                                          pct(value.whole.dice));
                                      });
                                    }""",arg=[field,grid,control,policy])
                            panel.scroll_into_view_if_needed()
                            snapshot(design['operator']+'-'+grid)
                if page.evaluate("thread.registration?.design?.operator==='censored-ranking' && data.images"):
                    panel=page.locator('#selectionEvidence')
                    panel.wait_for()
                    if not page.evaluate('!!thread.outcome'):
                        assert not panel.locator('canvas').count() and 'sealed' in panel.inner_text()
                        field=page.evaluate('Object.keys(data.comparison.fields)[0]')
                        response=page.request.get(url+'/api/ranking-windows',params={'trial':name,'field':field})
                        assert response.status==403
                    else:
                        panel.locator('#selectionDetail canvas').wait_for(timeout=30000)
                        panel.scroll_into_view_if_needed()
                        gallery=panel.locator('#selectionGallery button')
                        assert gallery.count()==16
                        for arm in page.evaluate('thread.registration.design.arms'):
                            page.select_option('#selectionArm',arm)
                            assert panel.evaluate("""p=>{
                              const {field,arm}=p.dataset;
                              const k=thread.outcome.results.predictions[field].rankings[arm];
                              return Array.from(p.querySelectorAll('#selectionGallery button'))
                                .every((b,i)=>b.dataset.window===k.order[i]);
                            }""")
                        gallery.last.click()
                        page.select_option('#selectionLayer','drawing')
                        assert panel.evaluate("""p=>{
                          const {field,window:id}=p.dataset;
                          const s=thread.outcome.results.samples[field][id];
                          return p.querySelector('#selectionDetail h3').textContent.includes(
                            s.marked+' of '+s.pixels+' target pixels painted') &&
                            p.querySelector('#selectionGallery [aria-pressed=true]').dataset.window===id &&
                            new URL(location.href).searchParams.get('window')===id;
                        }""")
                        panel.locator('#selectionDetail').scroll_into_view_if_needed()
                        snapshot('ranking-drawing')
                        unscored=page.evaluate("""() => {
                          const r=thread.outcome.results;
                          return Object.keys(r.predictions).find(f=>!r.samples[f]);
                        }""")
                        page.select_option('#selectionField',unscored)
                        panel.locator('#selectionDetail canvas').wait_for(timeout=30000)
                        assert panel.get_attribute('data-field')==unscored
                        assert panel.locator('#selectionLayer option[value=drawing]').is_disabled()
                        assert 'Unscored' in panel.inner_text()
                        panel.scroll_into_view_if_needed()
                        snapshot('ranking-unscored')
                if page.evaluate("thread.registration?.design?.operator==='route-census' && data.images"):
                    panel=page.locator('#routeEvidence')
                    panel.wait_for()
                    if not page.evaluate('!!thread.outcome'):
                        assert not panel.locator('canvas').count() and 'sealed' in panel.inner_text()
                        response=page.request.get(url+'/api/route-choices',params={
                            'trial':name,'field':'T28','grid':'overlap'})
                        assert response.status==403
                    else:
                        for grid in page.evaluate('thread.registration.design.grids'):
                            page.select_option('#routeGrid',grid)
                            page.select_option('#routeField','T28')
                            page.wait_for_function("""g=>{
                              const p=document.querySelector('#routeEvidence');
                              return p.dataset.field==='T28'&&p.dataset.grid===g;
                            }""",arg=grid,timeout=30000)
                            options=page.evaluate("g=>thread.outcome.results.evaluations.T28[g].competing",grid)
                            if options:
                                assert panel.locator('#routeChoice option').count()==options
                                panel.locator('#routeChoice').select_option(str(options-1))
                                page.wait_for_function("""id=>document.querySelector(
                                  '#routeEvidence').dataset.choice===id""",arg=str(options-1),timeout=30000)
                                assert panel.locator('#routeNext').is_disabled()
                                assert panel.evaluate("""p=>['A','B'].every(k=>{
                                    const canvas=p.querySelector('#route'+k);
                                    return canvas.width>0&&canvas.height>0;
                                })""")
                                panel.locator('#routeDrawing').check()
                                panel.locator('#routeInternal').uncheck()
                            else:
                                assert not panel.locator('canvas').count()
                            panel.scroll_into_view_if_needed()
                            snapshot('route-contest-'+grid)
                if page.evaluate("thread.registration?.design?.operator==='axis-exchange' && data.images"):
                    panel=page.locator('#orientationEvidence')
                    if not page.evaluate('!!thread.outcome'):
                        assert not panel.count()
                        response=page.request.get(url+'/api/trial-image',params={
                            'trial':name,'field':'T28','arm':'overlap-mean','policy':'shared'})
                        assert response.status==403
                    else:
                        panel.scroll_into_view_if_needed()
                        panel.get_by_label('Field',exact=True).select_option('T28')
                        design=page.evaluate('thread.registration.design')
                        for grid in design['grids']:
                            panel.get_by_label('Grid',exact=True).select_option(grid)
                            for control in design['controls']:
                                panel.get_by_label('Compare with',exact=True).select_option(control)
                                for policy in ('deployed','shared'):
                                    panel.get_by_label('Cutoff',exact=True).select_option(policy)
                                    page.wait_for_function("""([g,c,p])=>{
                                      const panel=document.getElementById('orientationEvidence');
                                      const r=thread.outcome.results.fields.T28;
                                      const rows=Array.from(panel.querySelectorAll('tr')).slice(1);
                                      const count=rows.reduce((v,tr)=>v+Number(tr.querySelector('td')
                                        .innerText.replaceAll(',','')),0);
                                      const expected=Object.values(r.membership[g][p].patterns)
                                        .reduce((v,x)=>v+x.pixels,0);
                                      return count===expected&&[c,thread.registration.design.primary].every((a,i)=>{
                                        const img=panel.querySelectorAll('img')[i],label=g+'-'+a;
                                        if(!img?.complete||img.naturalWidth!==512)return false;
                                        const params=new URL(img.src).searchParams;
                                        const value=p==='shared'?r.shared[g][a]:r.metrics[label];
                                        return params.get('field')==='T28' && params.get('arm')===label &&
                                          params.get('policy')===p && img.closest('figure').innerText.includes(
                                          pct(value.whole.dice));
                                      });
                                    }""",arg=[grid,control,policy])
                            snapshot('orientation-'+grid)
                if page.evaluate("thread.registration?.design?.operator==='directional-gaps' && !!thread.outcome"):
                    panel=page.locator('#gapEvidence')
                    panel.scroll_into_view_if_needed()
                    design=page.evaluate('thread.registration.design')
                    assert panel.get_by_label('Field',exact=True).input_value()==design['target']
                    assert panel.locator('table tr').count()==8
                    if page.evaluate('data.images'):
                        for grid in design['grids']:
                            panel.get_by_label('Grid',exact=True).select_option(grid)
                            for rival in design['controls']:
                                panel.get_by_label('Compare with',exact=True).select_option(rival)
                                expected=[grid+'-'+k for k in [rival,design['primary']]]
                                page.wait_for_function("""arms => arms.every((arm,i)=>{
                                  const img=document.querySelectorAll('#gapEvidence img')[i];
                                  if(!img||img.dataset.arm!==arm||!img.complete||!img.naturalWidth)return false;
                                  const args=new URL(img.src).searchParams;
                                  const f=args.get('field'),g=args.get('arm').split('-')[0];
                                  const score=thread.outcome.results.evaluations[f][g].scores[arm].whole;
                                  return f===thread.registration.design.target && args.get('arm')===arm &&
                                    img.closest('figure').innerText.includes(pct(score.dice));
                                })""",arg=expected)
                            snapshot('gap-comparison-'+grid)
                        recovered=page.evaluate("""() => {
                          const {primary,controls}=thread.registration.design;
                          const key=primary+'-minus-'+controls[0];
                          return Object.entries(thread.outcome.results.evaluations).flatMap(([field,grids])=>
                            Object.entries(grids).map(([grid,row])=>[field,grid,row.sites.deployed[key].all.gained]))
                            .sort((a,b)=>b[2]-a[2])[0];
                        }""")
                        field,grid,count=recovered
                        panel.get_by_label('Grid',exact=True).select_option(grid)
                        panel.get_by_label('Compare with',exact=True).select_option(design['controls'][0])
                        panel.get_by_label('Field',exact=True).select_option(field)
                        page.wait_for_function("""field => {
                            const images=document.querySelectorAll('#gapEvidence img');
                            return images.length===2 && Array.from(images).every(img=>img.complete &&
                              img.naturalWidth===512 && new URL(img.src).searchParams.get('field')===field);
                        }""",arg=field)
                        total=panel.locator('table tr').last.locator('td').nth(1)
                        assert int(total.inner_text().replace(',',''))==count
                        snapshot('gap-comparison-recovery')
                if page.locator('#nativeProfiles').count():
                    panel=page.locator('#nativeProfiles')
                    panel.scroll_into_view_if_needed()
                    panel.locator('canvas').wait_for()
                    assert panel.locator('svg polyline').count()==4
                    snapshot('measured-profile')
                    panel.get_by_text('Prediction record and sampled values',exact=True).click()
                    download=panel.get_by_role('link',name='Download station data')
                    assert download.is_visible() and download.get_attribute('download').endswith('.json')
                    site=page.evaluate("""() => Object.values(thread.outcome.results.outcomes)
                        .flatMap(f=>Object.values(f.sites)).find(s=>!s.arms.gradient.available).id""")
                    panel.get_by_label('Station').select_option(site)
                    panel.get_by_label('Estimator').select_option('gradient')
                    panel.locator('.rejection').wait_for()
                    assert panel.locator('svg polyline').count()==3
                    assert page.evaluate("""() => {
                        const p=document.querySelector('#nativeProfiles [data-site]');
                        const s=Object.values(thread.outcome.results.outcomes)
                            .flatMap(f=>Object.values(f.sites)).find(s=>s.id===p.dataset.site);
                        return p.innerText.includes(s.arms.gradient.reason);
                    }""")
                    snapshot('profile-abstention')
                if page.locator('#trainingReferences').count():
                    panel=page.locator('#trainingReferences')
                    panel.scroll_into_view_if_needed()
                    panel.locator('canvas[data-source]').wait_for(timeout=30000)
                    point=panel.locator('[data-pixel]').get_attribute('data-pixel')
                    panel.locator('.traceTarget img').click(position={'x':24,'y':30})
                    page.wait_for_function("""p=>document.querySelector('#trainingReferences [data-pixel]')&&
                        document.querySelector('#trainingReferences [data-pixel]').dataset.pixel!==p""",arg=point,timeout=30000)
                    panel.get_by_label('Samples',exact=True).select_option('unmarked')
                    panel.locator('canvas[data-source]').wait_for(timeout=30000)
                    assert panel.locator('table tr').count()==panel.get_by_label('Reference field').locator('option').count()+1
                    snapshot('reference-trace')
                routes=page.locator('#evidenceQuestion a[href^="/method/"]').evaluate_all(
                    "links=>links.map(a=>a.getAttribute('href'))")
                assert len(routes)==2
                review=page.evaluate("""() => thread.registration?.design?.operator==='route-census'
                    ? thread.registration.design.source_trial : null""")
                for route in routes:
                    doc=page.request.get(url+'/api'+route).json()
                    assert doc['pages'][route]==doc['source']
                    page.goto(url+route)
                    page.wait_for_function("document.querySelector('#connection').textContent==='Repository copy'")
                    assert page.locator('#alert').is_hidden()
                    assert page.locator('#brief h1').inner_text()==doc['markdown'].splitlines()[0].removeprefix('# ')
                    diagrams=len(re.findall(r'^```mermaid\s*$',doc['markdown'],re.M))
                    if 'figures' in doc:
                        figures=doc['figures']
                        assert figures['source']==doc['source'].removesuffix('protocol.md')+'figures.md'
                        count=len(re.findall(r'^```mermaid\s*$',figures['markdown'],re.M))
                        assert count>0 and page.locator('#brief .studyFigures .diagram svg').count()==count
                        assert page.get_by_role('link',name='Figure source').get_attribute('href').endswith('/'+figures['source'])
                        diagrams+=count
                    assert page.locator('#brief .diagram svg').count()==diagrams
                    if route.startswith('/method/studies/'):
                        assert diagrams>0 and page.locator('#brief .diagram svg .node').count()>0
                        snapshot('protocol-'+name)
                    else:
                        assert page.locator('#brief table').count()>0
                        if doc.get('reviews'):
                            expected=[(p['id'],p['url']) for r in doc['reviews'] for p in r['papers']]
                            anchors=page.locator('#brief .reviewedSources a[data-paper]')
                            assert anchors.count()==len(expected)
                            for index,(paper,href) in enumerate(expected):
                                assert anchors.nth(index).get_attribute('data-paper')==paper
                                assert anchors.nth(index).get_attribute('href')==href
                        if review:
                            base=Path(__file__).resolve().parents[1]/'docs/progress'
                            spec=json.loads((base/'experiments'/review/'design.json').read_text(encoding='utf-8'))
                            source=base/'cycles'/spec['cycle']/spec['branch']/'followup/review.json'
                            papers=json.loads(source.read_text(encoding='utf-8'))['review']['sources']
                            assert papers and all(page.locator('#brief a[href*="/'+p+'/"]').count()
                                                  for p in papers)
                        else:
                            assert 'Valency' in page.locator('#brief').inner_text()
                        snapshot('literature-'+name)
            research_page('/research?area=context&thread=overlap#fields')
            page.wait_for_selector('.field-matrix tbody tr')
            page.get_by_label('Field', exact=True).select_option('T17')
            assert page.locator('.field-matrix tbody tr').count() == 2
            assert page.locator('.field-matrix tbody tr').first.get_attribute('data-field') == 'T17'
            images = page.locator('.field-matrix img')
            if images.count():
                images.last.scroll_into_view_if_needed()
                page.wait_for_function("""Array.from(document.querySelectorAll('.field-matrix img'))
                    .every(image=>image.complete && image.naturalWidth>0)""")
                assert page.locator('a[download]').first.get_attribute('href').endswith('layer=mask')
            snapshot('masks')
            profiles = page.evaluate("""() => Object.values(topics)
                .filter(t=>t.registration?.design?.operator==='directional-continuity' &&
                    t.outcome && Object.keys(data.native_images?.[t.trial]||{}).length)
                .map(t=>[t.id,t.area])""")
            if profiles:
                page.goto(url+'/')
                page.locator('#imageField').select_option('T26')
                research_page(page.locator('#openProfiles'))
                assert 'field=T26' in page.url
                assert any('thread='+name+'&' in page.url for name,_ in profiles),page.url
            for name,area in sorted(profiles,key=lambda item:'thread='+item[0]+'&' not in page.url):
                if 'thread='+name+'&' not in page.url:
                    research_page('/research?area='+area+'&thread='+name+'#profiles')
                page.wait_for_selector('#profiles img, #alert:not([hidden]), #profiles .image-missing')
                assert page.locator('#profiles img').count()==2,(page.url,errors,page.locator('#alert').inner_text())
                page.get_by_label('Training draw').select_option(index=1)
                page.get_by_label('Compare with',exact=True).select_option('shuffled')
                page.get_by_label('Field',exact=True).select_option('T46')
                page.wait_for_function("""() => {
                    const images=Array.from(document.querySelectorAll('#profiles img'));
                    return images.length===2&&images.every(i=>i.complete&&i.naturalWidth===512);
                }""")
                assert page.evaluate("""() => {
                    const cards=data.native_images[thread.id].T46.arms;
                    const source=thread.registration.design.draws[1].trial;
                    return Array.from(document.querySelectorAll('#profiles img')).every((image,i)=>{
                        const key=new URL(image.src).searchParams.get('arm');
                        return cards[key].source_trial===source && cards[key].method===['shuffled','aligned'][i]
                          && image.closest('a').href===image.src.split('&preview=')[0];
                    });
                }""")
                page.locator('#profiles').evaluate("(card)=>card.scrollIntoView({block:'start'})")
                snapshot('profile-comparison')
            research_page('/research?area=robustness&thread=interaction')
            page.wait_for_selector('.factorCard')
            assert page.locator('.factorLine').count() == 4
            page.locator('.factorCard').first.scroll_into_view_if_needed()
            snapshot('interaction')
            research_page('/research?area=prompting&thread=cofi')
            page.wait_for_selector('.reading .resultCard')
            assert page.locator('.reading').get_by_text(re.compile('CoFi',re.IGNORECASE)).count()
            snapshot('cofi')
            research_page('/research?area=prompting&view=papers')
            page.wait_for_selector('.paper')
            snapshot('prompting-papers')
            for area in ('context', 'robustness', 'morphology'):
                research_page('/research?area='+area+'&view=papers')
                page.wait_for_selector('.paper')
                page.get_by_label('Screening decision').select_option('excluded')
                assert page.locator('.paper').count()
                page.get_by_label('Screening decision').select_option('included')
                snapshot(area+'-papers')
                research_page(page.locator('#tabs').get_by_text('Proposals'))
                page.wait_for_selector('.paper-links a, .empty-proposals, .pending-plan')
                assert page.evaluate("""() => data.waiting_studies.filter(p=>p.area===area.id).every(p=>{
                    const panel=document.getElementById('plan-'+p.id);
                    return panel&&panel.querySelectorAll('li').length===p.needs.length &&
                       p.needs.every(n=>panel.innerText.includes(n.title)&&
                           panel.innerText.includes(topics[n.thread]?.status||n.status));
                })""")
                snapshot(area+'-ideas')
                if page.locator('.paper-links a').count():
                    research_page(page.locator('.paper-links a').first)
                    page.wait_for_function('document.getElementById(location.hash.slice(1))!==null')
            research_page(page.locator('#loopLink'))
            page.wait_for_selector('.flow .resultCard')
            snapshot('loop')
            page.goto(url+'/journal')
            page.wait_for_selector('#worklogIndex button')
            snapshot('journal')
            page.locator('#worklogIndex button').first.click()
            if page.locator('#expand').inner_text() == 'Expand all':
                page.locator('#expand').click()
            assert page.locator('#entries details[open]:visible').count()
            page.locator('#clear').click()
            page.locator('#filter').fill('T17')
            assert page.locator('details:visible').count()
            snapshot('thread')
            desk=page.request.get(url+'/microscopy',max_redirects=0)
            if desk.status==303:
                page.get_by_role('link',name='Microscopy').click()
                page.wait_for_url(desk.headers['location'])
                page.wait_for_selector('#collections',state='attached')
                print('microscopy',page.title(),flush=True)
            else:
                assert desk.status in (200,503)
            assert not errors,errors
        except Exception as failure:
            print('Failure at',page.url,errors,failure,flush=True)
            if not page.is_closed():
                try:
                    page.screenshot(path=str(output/'failure.png'))
                except BrowserError as capture:
                    print('Browser could not save the failure view',capture,flush=True)
            raise
        finally:
            browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--url',default='http://127.0.0.1:8765')
    parser.add_argument('--output',type=Path,default=Path('.nomad/desk/ui'))
    args = parser.parse_args()
    inspect(args.url, args.output)
