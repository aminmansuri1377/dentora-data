#!/usr/bin/env python3
"""Build topic-specific references from the canonical Persian lesson corpus.
This is a text-screening and editorial-routing tool, not an automated scientific
certification system. Usage: python build_v2.py /path/to/dentora-data
"""
import collections,csv,hashlib,html,json,pathlib,re,subprocess,sys,zipfile
from chapter_plan import PLAN
from content_rules import RULES,norm,match_rule,allowed
P=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path(sys.argv[1]).resolve()
REG=json.loads((P/'academic-sources.json').read_text())
S={s['id']:s for s in REG['sources']}
REV=json.loads((P/'selected_review.json').read_text())['reviews']
REVIEW_BY=collections.defaultdict(list)
for r in REV:
 for lid in r['lesson_ids']:REVIEW_BY[(r['specialty'],lid)].append(r['id'])
MAX_CH={'cohen':28,'torabinejad':22,'malamed-emergencies':31,'little-falace':30,'white-pharoah':33,'sturdevant':14,'misch-contemporary':42,'misch-complications':19,'misch-prosthetics':34,'mcdonald-avery':31,'proffit':22,'carranza':88,'rosenstiel':31,'shillingburg':29,'malamed-la8':23,'hupp8':32,'phillips13':14,'zarb13':23}
OVERRIDES={
 ('dental-emergencies-systemic-diseases','1991'):['little-falace:1,20','aaos-joints'],
 ('pediatric-dentistry','331'):['mcdonald-avery:21','proffit:3'],
 ('pediatric-dentistry','332'):['mcdonald-avery:17','aapd-behavior','aapd-local'],
 ('pediatric-dentistry','333'):['mcdonald-avery:17','aapd-behavior'],
 ('pediatric-dentistry','334'):['mcdonald-avery:21,22','proffit:2,4'],
 ('pediatric-dentistry','726'):['mcdonald-avery:14','aapd-nonvital'],
}
CONTEXT={'regulation','product_information','official_practice_context'}
def text_of(v):
 if isinstance(v,list):return ' '.join(text_of(x) for x in v)
 if isinstance(v,dict):return ' '.join([v.get('text',''),text_of(v.get('children',[]))])
 return ''
def headings(v):
 if isinstance(v,list):
  for x in v:yield from headings(x)
 elif isinstance(v,dict):
  if v.get('tag') in ('h1','h2','h3'):yield re.sub(r'\s+',' ',text_of(v)).strip()
  else:yield from headings(v.get('children',[]))
def spec_token(tok):
 sid,*ch=tok.split(':');nums=[int(n) for n in ch[0].split(',')] if ch else []
 assert sid in S, sid
 if nums:assert all(0<n<=MAX_CH[sid] for n in nums),(sid,nums)
 return sid,nums
def citation(ref):
 s=S[ref['source_id']];parts=[]
 if s.get('authors_or_editors'):parts.append(s['authors_or_editors'])
 parts.append(s['title'])
 if s.get('reference_edition'):parts.append(str(s['reference_edition'])+'. Auflage')
 year=s.get('reference_publication_year') or s.get('reference_copyright_year')
 if year:parts.append(str(year))
 if s.get('volume_issue_pages'):parts.append(s['volume_issue_pages'])
 if ref.get('chapters'):parts.append('Kapitel '+', '.join(map(str,ref['chapters'])))
 if s.get('register_id'):parts.append('AWMF '+s['register_id'])
 if s.get('doi'):parts.append('doi:'+s['doi'])
 return '. '.join(parts)
def anchor(ref):
 return '<a href="'+html.escape(S[ref['source_id']]['url'],quote=True)+'" target="_blank" rel="noopener noreferrer">'+html.escape(citation(ref))+'</a>'

rows=[];stats=[];chapterrows=[];page_reference_rows=[];allpages=0;allchars=0
for cp in sorted(ROOT.glob('output-*/specialty-*/catalog.json')):
 c=json.loads(cp.read_text());sp=cp.parts[-3].removeprefix('output-');group=[]
 for l in c['lessons']:
  lid=str(l['id']);cid=str(l['chapterId']);p=cp.parent/'lessons'/lid/'lesson.json'
  raw=p.read_bytes() if p.exists() else None;d=json.loads(raw) if raw else None
  pages=[];questiontext=[]
  if d:
   for step in d.get('steps',[]):
    txt=text_of(step.get('content',[]))
    if step.get('kind')=='theory':
     hs=list(headings(step.get('content',[])))
     pages.append({'position':step.get('position'),'headings':hs,'text':txt})
    else:questiontext.append((step.get('prompt') or '')+' '+txt)
  body=' '.join(x['text'] for x in pages)
  if not body:body=' '.join(questiontext)
  title=l['title'];combinedtitle=title+' '+l.get('chapterTitle','')
  allpages+=len(pages);allchars+=sum(len(x['text']) for x in pages)
  expected=OVERRIDES.get((sp,lid),PLAN[sp][cid])
  refs={};suppressed=[]
  if raw:
   for tok in expected:
    sid,chapters=spec_token(tok)
    if not allowed(sid,title,body):suppressed.append({'source_id':sid,'reason':'topic_not_detected_in_this_lesson'});continue
    refs[sid]={'source_id':sid,'chapters':chapters,'selection_basis':'editorial_lesson_override' if (sp,lid) in OVERRIDES else 'editorial_chapter_topic',
     'selection_status':'topic_relevance_not_claim_verification','clinical_claims_verified':False}
   for rule in RULES:
    hit=match_rule(rule,title,body,sp)
    if not hit:continue
    sid=rule['source_id']
    if sid not in refs:refs[sid]={'source_id':sid,'chapters':[],'selection_basis':'automatic_full_text_topic_match','selection_status':'requires_editorial_confirmation','clinical_claims_verified':False}
    # Keep evidence independently of how the main source was selected.
    refs[sid]['content_match']=hit
   assert refs,(sp,lid)
  outrefs=[];contexts=[]
  for sid,ref in refs.items():
   s=S[sid]
   ref.update({'title':s['title'],'url':s['url'],'source_type':s['type'],'edition':s.get('reference_edition'),
    'source_access_review':s['access_review'],'source_scope':s.get('scope'),
    'chapter_locator_status':'publisher_toc_chapter_scope' if ref['chapters'] else 'document_scope_only',
    'exact_pages_or_figures_verified':False})
   ref['citation_de']=citation(ref)
   (contexts if s['type'] in CONTEXT else outrefs).append(ref)
  readingrefs=outrefs
  if not raw:
   # No publication footer for an absent lesson: catalog-title-only suggestions are quarantined.
   candidate=[{'source_id':spec_token(t)[0],'chapters':spec_token(t)[1]} for t in expected]
  else:candidate=[]
  fragment=''
  if raw:
   fragment='<section class="lesson-literature" aria-label="Fachliteratur zum Thema"><h2>Fachliteratur zum Thema</h2><ul>'+''.join('<li>'+anchor(r)+'</li>' for r in readingrefs)+'</ul>'
   if contexts:fragment+='<h3>Fachinformationen und Rahmenbedingungen</h3><ul>'+''.join('<li>'+anchor(r)+'</li>' for r in contexts)+'</ul>'
   fragment+='<p>Die Literaturauswahl ist themenbezogen. Eine vollständige Prüfung aller Aussagen dieses Lerntexts anhand der Originalquellen steht noch aus.</p></section>'
  step_refs=[]
  for pg in pages:
   page_title=' '.join(pg['headings'])
   active={}
   for tok in expected:
    sid,chs=spec_token(tok)
    if allowed(sid,page_title,pg['text']):active[sid]={'source_id':sid,'chapters':chs,'basis':'editorial_course_chapter_scope'}
   for rule in RULES:
    hit=match_rule(rule,page_title,pg['text'],sp)
    if hit:
     sid=rule['source_id']
     active.setdefault(sid,{'source_id':sid,'chapters':[],'basis':'automatic_page_text_candidate'})
     active[sid]['matched_terms']=[e['term'] for e in hit['evidence']]
   pr={'specialty':sp,'specialty_key':c['specialtyKey'],'lesson_id':lid,'step_position':pg['position'],
    'headings_fa':pg['headings'],'academic_references':[a for sid,a in active.items() if S[sid]['type'] not in CONTEXT],
    'official_context_references':[a for sid,a in active.items() if S[sid]['type'] in CONTEXT],
    'claim_support_verified':False,'selection_status':'topic_routing_not_full_scientific_review'}
   page_reference_rows.append(pr);step_refs.append(pg['position'])
  row={'specialty':sp,'specialty_key':c['specialtyKey'],'specialty_title_fa':c['specialtyName'],
   'lesson_id':lid,'lesson_title_fa':title,'chapter_id':cid,'chapter_title_fa':l.get('chapterTitle'),
   'chapter_position':l.get('chapterPosition'),'lesson_position':l.get('position'),
   'content_available':bool(raw),'theory_page_count_scanned':len(pages),
   'theory_text_characters_scanned':sum(len(x['text']) for x in pages),
   'lesson_headings_fa':[h for pg in pages for h in pg['headings']],
   'content_scan_method':'ordered_tree_text_extraction_plus_phrase_rules','theory_step_positions':step_refs,
   'topic_plan_review':'editorially_selected_for_course_chapter; not independent full-text review of every lesson',
   'academic_references':outrefs,'official_context_references':contexts,
   'suppressed_parent_chapter_references':suppressed,'missing_file_candidates':candidate,
   'selected_editorial_review_ids':REVIEW_BY[(sp,lid)],
   'whole_lesson_scientifically_verified':False,
   'review_status':'missing_file' if not raw else ('selected_findings_recorded' if REVIEW_BY[(sp,lid)] else 'topic_mapped_requires_full_review'),
   'source_sha256':hashlib.sha256(raw).hexdigest() if raw else None,
   'repository_path':str(p.relative_to(ROOT)) if raw else None,
   'footer_html_de':fragment}
  rows.append(row);group.append(row)
 (P/'specialties').mkdir(exist_ok=True)
 (P/'specialties'/f'{sp}.json').write_text(json.dumps(group,ensure_ascii=False,indent=2))
 stats.append({'specialty':sp,'catalog_lessons':len(group),'lesson_files_read':sum(r['content_available'] for r in group),
  'theory_pages_text_scanned':sum(r['theory_page_count_scanned'] for r in group),
  'lessons_with_academic_reference_selection':sum(bool(r['academic_references']) for r in group),
  'lessons_with_specific_book_chapters':sum(any(x['chapters'] for x in r['academic_references']) for r in group),
  'lessons_with_content_matched_extra_evidence':sum(any(x.get('content_match') for x in r['academic_references']+r['official_context_references']) for r in group)})
 for cid,tokens in PLAN[sp].items():
  ls=[r for r in group if r['chapter_id']==cid]
  chapterrows.append({'specialty':sp,'chapter_id':cid,'chapter_title_fa':ls[0]['chapter_title_fa'],
   'reference_plan':[{'source_id':spec_token(t)[0],'chapters':spec_token(t)[1]} for t in tokens]})

commit=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
used={r['source_id'] for x in rows for r in x['academic_references']+x['official_context_references']}
coverage={'version':2,'repository':'https://github.com/aminmansuri1377/dentora-data','commit':commit,'checked_at':'2026-11-27',
 'catalog_lessons':len(rows),'canonical_lesson_files_read':sum(r['content_available'] for r in rows),
 'theory_pages_text_extracted_and_screened':allpages,'theory_text_characters_screened':allchars,
 'editorial_course_chapter_reference_plans':len(chapterrows),
 'curated_source_records':len(S),'source_records_used_in_present_lessons':len(used),
 'source_types':dict(collections.Counter(s['type'] for s in S.values())),
 'lessons_with_references':sum(bool(r['academic_references']) for r in rows),
 'lessons_with_precise_book_chapter_numbers':sum(any(x['chapters'] for x in r['academic_references']) for r in rows),
 'selected_claim_review_entries':len(REV),'unique_lessons_with_selected_editorial_checks':sum(bool(v) for v in REVIEW_BY.values()),
 'whole_lessons_scientifically_certified':0,'all_statements_checked_against_original_sources':False,
 'missing_files':[{'specialty':r['specialty'],'lesson_id':r['lesson_id'],'title':r['lesson_title_fa']} for r in rows if not r['content_available']],
 'methods':{'corpus_reading':'All canonical JSON files were read and their ordered text extracted. Phrase-based content screening is automatic; it is not a manual semantic review of every sentence.',
 'source_selection':'Editorial reference plan for every course chapter; selected per-lesson overrides; additional sources triggered by actual lesson text. Automatic additions remain candidates.',
 'textbooks':'Publisher bibliography and chapter scope were checked, not full book bodies or individual figures.',
 'guidelines':'Bibliographic identity and scope were researched; only explicitly recorded claims/sections were substantively compared.',
 'translations':'The source Persian corpus was analyzed; German translation text was not supplied or independently reviewed in this request.'},
 'specialties':stats}
(P/'coverage-report.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2))
(P/'lesson-references-v2.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
(P/'chapter-reference-plan.json').write_text(json.dumps(chapterrows,ensure_ascii=False,indent=2))
(P/'page-references-v2.json').write_text(json.dumps(page_reference_rows,ensure_ascii=False,indent=2))
(P/'reading-footers-v2.json').write_text(json.dumps([{'specialty_key':r['specialty_key'],'lesson_id':r['lesson_id'],'content_available':r['content_available'],'status':r['review_status'],'html':r['footer_html_de']} for r in rows],ensure_ascii=False,indent=2))
with (P/'lesson-reference-index.csv').open('w',encoding='utf-8-sig',newline='') as f:
 fields=['specialty','lesson_id','lesson_title_fa','chapter_title_fa','content_available','theory_pages','academic_references','official_context','review_status']
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for r in rows:w.writerow({**{k:r[k] for k in ('specialty','lesson_id','lesson_title_fa','chapter_title_fa','content_available','review_status')},'theory_pages':r['theory_page_count_scanned'],
 'academic_references':' | '.join(x['citation_de']+' '+x['url'] for x in r['academic_references']),
 'official_context':' | '.join(x['citation_de']+' '+x['url'] for x in r['official_context_references'])})

# Bibliographic interchange: unknown years/authors remain omitted rather than invented.
bib=[]
for s in S.values():
 typ='book' if s['type']=='textbook' else ('article' if s.get('doi') else 'misc')
 vals={'title':s['title'],'url':s['url'],'urldate':'2026-11-27'}
 for old,new in [('authors_or_editors','author'),('isbn','isbn'),('doi','doi'),('journal','journal')]:
  if s.get(old):vals[new]=s[old]
 year=s.get('reference_publication_year') or s.get('reference_copyright_year')
 if year:vals['year']=str(year)
 if s.get('reference_edition'):vals['edition']=str(s['reference_edition'])
 bib.append('@'+typ+'{'+s['id']+',\n'+',\n'.join('  '+k+' = '+('{' if k!='author' else '{{')+v.replace('{','').replace('}','')+('}' if k!='author' else '}}') for k,v in vals.items())+'\n}')
(P/'references.bib').write_text('\n\n'.join(bib)+'\n')

# Standalone document report. Original site URLs are not used as scientific references.
H=['''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dentora — منابع تخصصی، نسخه دوم</title><style>
body{margin:0;background:#f5f3fa;color:#292135;font-family:Tahoma,Arial,sans-serif;line-height:1.85}main{max-width:1120px;margin:auto;padding:24px}header,article,.panel{background:#fff;border:1px solid #e5dff0;border-radius:16px;padding:24px;margin:16px 0}h1,h2,h3{line-height:1.5}h1,a{color:#6337a3}a{overflow-wrap:anywhere}h2{font-size:20px}h3{font-size:16px}input,select{font:inherit;border:1px solid #cabcdd;padding:9px;border-radius:8px;max-width:95%}input{width:420px}.tag{display:inline-block;background:#eee6fa;border-radius:18px;padding:2px 12px;font-size:12px}.muted{color:#70677c;font-size:13px}li{margin:9px 0}summary{cursor:pointer;font-weight:bold}pre{direction:rtl;white-space:pre-wrap;background:#f8f5fc;padding:14px;border-radius:8px}table{border-collapse:collapse;width:100%;font-size:13px}td,th{padding:9px;text-align:right;border-bottom:1px solid #eee}.issue{border-right:4px solid #a66a18;padding-right:14px}.metrics{display:flex;gap:15px;flex-wrap:wrap}.metrics div{padding:12px;background:#f4effa;border-radius:10px}.metrics b{display:block;font-size:24px;color:#6337a3}nav{display:flex;gap:20px;flex-wrap:wrap}.en{direction:ltr;text-align:left}</style><main><header><h1>Dentora — منابع تخصصی، نسخه دوم</h1><p>مرجع موضوعی برای درس‌ها، با فصل کتاب و لینک رسمی راهنماها و مقالات.</p>''']
H.append('<div class="metrics">'+''.join(f'<div><b>{n:,}</b>{t}</div>' for n,t in [(len(rows),'درس در فهرست'),(allpages,'صفحه درسنامه غربال‌شده'),(len(chapterrows),'بخش با طرح منابع'),(len(S),'مدخل مرجع و سند رسمی')])+'</div>')
H.append('<p><strong>دامنه بررسی:</strong> متن همه فایل‌های اصلی استخراج و به‌صورت ماشینی غربال شده؛ انتخاب مراجع برای بخش‌ها و بررسی چند ادعای مشخص، جداگانه ثبت شده است. این کار، تأیید علمی جمله‌به‌جمله تمام درس‌ها نیست. متن کامل کتاب‌های تجاری در دسترس نبود؛ فصل‌ها از فهرست رسمی ناشر تطبیق داده شدند.</p><nav><a href="#findings">یافته‌های بازبینی</a><a href="#bibliography">بانک منابع</a><a href="#lessons">منابع هر درس</a></nav></header>')
H.append('<section class="panel" id="findings"><h2>یافته‌های بررسی منتخب</h2>')
for r in REV:
 H.append('<div class="issue"><h3>'+html.escape(r['id']+' — '+r['topic_fa'])+'</h3><p>درس: '+', '.join(r['lesson_ids'])+'</p><p>'+html.escape(r['finding_fa'])+'</p><ul>')
 for sid in r['source_ids']:H.append('<li>'+anchor({'source_id':sid,'chapters':[]})+'</li>')
 H.append('</ul><p class="muted">محل بررسی: '+html.escape(r['source_locator'])+'</p></div>')
H.append('</section><details class="panel" id="bibliography"><summary>بانک منابع و دامنه دسترسی — '+str(len(S))+' مدخل</summary>')
for s in S.values():
 H.append('<h3>'+html.escape(s['title'])+'</h3><p>'+anchor({'source_id':s['id'],'chapters':[]})+'</p><p class="muted">'+html.escape(s['type']+' / '+s['access_review'])+'</p>')
 if s.get('valid_until'):H.append('<p>اعتبار درج‌شده راهنما تا '+s['valid_until']+'</p>')
 if s.get('scope'):H.append('<p class="en">'+html.escape(s['scope'])+'</p>')
H.append('</details><section class="panel" id="lessons"><h2>پیدا کردن منابع درس</h2><p><input id="q" aria-label="جست‌وجو" placeholder="عنوان، شناسه درس یا نام مرجع"> <select id="sp" aria-label="تخصص"><option value="">همه تخصص‌ها</option>')
for st in stats:H.append('<option>'+st['specialty']+'</option>')
H.append('</select> <label><input type="checkbox" id="issues" style="width:auto"> فقط درس‌های دارای بازبینی منتخب</label></p><p id="count" aria-live="polite"></p></section>')
for r in rows:
 refall=r['academic_references']+r['official_context_references']
 search=norm(' '.join([r['lesson_id'],r['lesson_title_fa'],r['chapter_title_fa']]+[x['title'] for x in refall]))
 H.append('<article data-sp="'+r['specialty']+'" data-reviewed="'+str(bool(r['selected_editorial_review_ids'])).lower()+'" data-search="'+html.escape(search,quote=True)+'"><span class="tag">'+r['specialty']+' / ID '+r['lesson_id']+'</span><h2>'+html.escape(r['lesson_title_fa'])+'</h2><p class="muted">'+html.escape(r['chapter_title_fa'])+'</p>')
 if not r['content_available']:H.append('<p>فایل اصلی این درس موجود نبود؛ منبعی برای انتشار خودکار ساخته نشده است.</p></article>');continue
 H.append('<p>'+str(r['theory_page_count_scanned'])+' صفحه درسنامه غربال‌شده؛ '+str(len(r['academic_references']))+' مرجع مرتبط.</p>')
 H.append('<h3>کتاب‌ها، راهنماها و مقالات مرتبط</h3><ul>')
 for ref in r['academic_references']:
  H.append('<li>'+anchor(ref)+'<div class="muted">'+('فصل مرجع بر اساس طرح موضوعی بخش' if ref['selection_basis']!='automatic_full_text_topic_match' else 'پیشنهاد تکمیلی بر اساس عبارت موجود در متن؛ نیازمند تأیید تحریریه')+'</div></li>')
 H.append('</ul>')
 if r['official_context_references']:
  H.append('<h3>اطلاعات دارو و زمینه مقرراتی/حرفه‌ای</h3><ul>'+''.join('<li>'+anchor(x)+'</li>' for x in r['official_context_references'])+'</ul>')
 if r['selected_editorial_review_ids']:H.append('<p class="issue">یافته بازبینی: '+', '.join(r['selected_editorial_review_ids'])+' — جزئیات در ابتدای گزارش.</p>')
 H.append('<details><summary>چرا این منابع مرتبط‌اند؟</summary><p>عنوان درس و موضوع بخش برای انتخاب فصل کتاب استفاده شده‌اند. عبارات زیر شاهد ارتباط موضوعی‌اند و صحت علمی گزاره را ثابت نمی‌کنند.</p>')
 for ref in refall:
  if ref.get('content_match'):
   H.append('<h3>'+html.escape(ref['title'])+'</h3>')
   for e in ref['content_match']['evidence']:H.append('<pre>'+html.escape(e['excerpt'])+'</pre>')
 H.append('<p class="muted">بررسی کاملِ تمام ادعاهای این درس با متن اصلی منابع انجام نشده است.</p></details></article>')
H.append(r'''<script>const q=document.getElementById('q'),sp=document.getElementById('sp'),issues=document.getElementById('issues'),cs=[...document.querySelectorAll('article')];function n(s){return s.normalize('NFKC').replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/[۰-۹]/g,c=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[\u200c\u200d\u200e\u200f]/g,' ').replace(/\s+/g,' ').trim().toLowerCase()}function f(){let count=0;const v=n(q.value);for(const c of cs){const ok=(!sp.value||c.dataset.sp===sp.value)&&(!v||c.dataset.search.includes(v))&&(!issues.checked||c.dataset.reviewed==='true');c.hidden=!ok;if(ok)count++}document.getElementById('count').textContent=count+' درس نمایش داده می‌شود'}q.addEventListener('input',f);sp.addEventListener('change',f);issues.addEventListener('change',f);f();</script></main></html>''')
(P/'Dentora-Quellen-v2.html').write_text(''.join(H))
print(json.dumps({k:v for k,v in coverage.items() if k not in ('specialties','methods')},ensure_ascii=False,indent=2))
