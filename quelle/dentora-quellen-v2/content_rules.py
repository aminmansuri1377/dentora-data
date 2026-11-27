"""Conservative content routing. Matches establish relevance, never truth."""
import re,unicodedata
def norm(t):
 t=unicodedata.normalize('NFKC',t).translate(str.maketrans('يك۰۱۲۳۴۵۶۷۸۹','یک0123456789'))
 t=re.sub('[\u200c\u200d\u200f\u200e]',' ',t)
 t=re.sub('[\u064b-\u065f\u0670]','',t)
 return re.sub(r'\s+',' ',t).lower()

RULES=[]
def rule(sid,terms,specialties=None,minimum=2,label=None):
 RULES.append({'source_id':sid,'patterns':[norm(t) for t in terms.split('|')],
  'specialties':specialties.split() if specialties else None,'minimum':minimum,'topic':label or sid})

rule('deep-caries-s3','پوسیدگی عمیق|حذف انتخابی|برداشت انتخابی|عاج نرم|پالپوتومی','endodontics restorative dentcast',3,'Deep caries / pulp preservation in permanent teeth')
rule('ese-restoration','اندوکراون|فرول|پست و کور|فایبر پست|دندان اندوشده|دندان درمان ریشه شده','endodontics restorative fixed-prosthodontics dentcast',2,'Post-endodontic restoration')
rule('sr-endocrowns','اندوکراون|endocrown',minimum=2,label='Endocrown clinical outcomes')
rule('sr-ids','immediate dentin sealing|سیل فوری عاج|سیل کردن فوری عاج|IDS','restorative fixed-prosthodontics dentcast',2,'Immediate dentin sealing')
rule('sr-dme','deep margin elevation|DME|بالا آوردن مارجین|بالابردن مارجین','restorative fixed-prosthodontics dentcast',2,'Deep margin elevation')
rule('sr-veneers','لمینیت|لمینت|ونیر پرسلن|ونیر سرامیکی','restorative fixed-prosthodontics dentcast',3,'Ceramic laminate veneers')
rule('de-bruxism','براکسیسم|براکسیزم|bruxism|براکسر','dentcast restorative orthodontics implant-prosthetics',3,'Bruxism')
rule('efp-periimplant','پری ایمپلنتیت|پری ایمپلنت|peri implantitis|peri-implantitis','periodontics implant-surgery implant-prosthetics dentcast',3,'Peri-implant disease')
rule('de-implant-diabetes','دیابت|HbA1c|کنترل گلیسمی','implant-surgery implant-prosthetics',3,'Diabetes in implant care')
rule('de-dvt','CBCT|DVT|توموگرافی مخروطی|ولومتوگرافی','oral-maxillofacial-radiology endodontics implant-surgery oral-maxillofacial-surgery orthodontics',3,'Dental CBCT/DVT indications')
rule('sdcep-anticoagulants','وارفارین|آپیکسابان|ریواروکسابان|دابیگاتران|ضدانعقاد|ضد انعقاد|ضدپلاکت|ضد پلاکت',minimum=3,label='Anticoagulant/antiplatelet medication')
rule('esc-endocarditis','اندوکاردیت|endocarditis',minimum=3,label='Infective endocarditis prevention')
rule('aaos-joints','مفصل مصنوعی|تعویض مفصل|مفصل پروتزی|آرتروپلاستی',minimum=2,label='Hip/knee arthroplasty and dental procedures')
rule('aaoms-mronj','MRONJ|بیس فسفونات|دنوزوماب|استئونکروز فک',minimum=2,label='Medication-related osteonecrosis')
rule('asra-last','LAST|مسمومیت با بی حسی|مسمومیت سیستمیک بی حسی','local-anesthesia dental-emergencies-systemic-diseases oral-maxillofacial-surgery',2,'Local anesthetic systemic toxicity')
rule('articaine-smpc','آرتیکائین|آرتیکاین|articaine','local-anesthesia',4,'Articaine product-specific prescribing information')
rule('aapd-local','کودک|کودکان|بچه','local-anesthesia',5,'Pediatric anesthetic dosing and complications')
rule('aapd-vpt-primary','پالپوتومی|پالپ کپ|پوشش پالپ|حفظ حیات پالپ','pediatric-dentistry',3,'Primary tooth vital pulp therapy')
rule('aapd-nonvital','پالپکتومی|LSTR|پالپ نکروتیک','pediatric-dentistry',3,'Primary tooth nonvital therapy')
rule('aapd-vpt-permanent','دندان دائمی جوان|دندان دائمی نابالغ|اپکس باز','pediatric-dentistry endodontics',2,'Permanent tooth vital pulp treatment')
rule('aapd-sdf','SDF|دی آمین فلوراید|دیامین فلوراید|دیاممین فلوراید','pediatric-dentistry restorative',2,'Silver diammine fluoride')
rule('eapd-fluoride','فلوراید|خمیردندان فلورایددار','pediatric-dentistry',3,'Pediatric fluoride guidance')
rule('aapd-behavior','tell show do|tell-show-do|نشان بده|تقویت مثبت|مدیریت رفتار','pediatric-dentistry',2,'Pediatric behavior guidance')
rule('erc-firstaid','آنافیلاکسی|هیپوگلیسمی|انسداد راه هوایی|حمله آسم','dental-emergencies-systemic-diseases local-anesthesia oral-maxillofacial-surgery',3,'First aid emergencies')
rule('erc-bls','CPR|احیای قلبی|دفیبریلاسیون|AED|ایست قلبی','dental-emergencies-systemic-diseases',2,'Adult CPR/AED')
rule('sr-retention','ریتنشن|ریتینر|ریتینرها|retainer','orthodontics',3,'Orthodontic retention')
rule('eu-amalgam','آمالگام|amalgam','restorative dentcast',5,'EU amalgam regulatory context')
rule('rki-hygiene','کنترل عفونت|استریل|اتوکلاو|ضدعفونی سطح','restorative oral-maxillofacial-surgery isolation-rubber-dam',3,'German hygiene practice context')
rule('de-composite','کامپوزیت کلاس|کامپوزیت خلفی|کامپوزیت قدامی','restorative',3,'Direct composite restorations')
rule('tooth-wear-consensus','سایش دندان|سایش شدید|کانسپت دال|اروژن|BEWE','dentcast restorative',3,'Pathological tooth wear')

def match_rule(rule,title,body,sp):
 if rule['specialties'] and sp not in rule['specialties']:return None
 nt,nb=norm(title),norm(body);matches=[];score=0
 for p in rule['patterns']:
  # Word boundaries for short Latin abbreviations avoid substrings in ordinary words.
  pat=r'(?<![a-z])'+re.escape(p)+r'(?![a-z])' if p.isascii() else re.escape(p)
  titlehits=list(re.finditer(pat,nt));hits=list(re.finditer(pat,nb))
  if titlehits or hits:
   score+=5*len(titlehits)+len(hits)
   if hits:
    m=hits[0];excerpt=nb[max(0,m.start()-60):m.end()+130]
   else:excerpt=nt
   matches.append({'term':p,'occurrences_in_body':len(hits),'title_hit':bool(titlehits),'excerpt':excerpt})
 if score<rule['minimum']:return None
 return {'topic':rule['topic'],'score':score,'evidence':matches[:3]}

# Avoid citing scope-inappropriate guidance simply because its parent chapter is broad.
GATES={
 'aapd-nonvital':['پالپکتومی','نکروز','nonvital','lstr'],
 'aapd-vpt-primary':['پالپوتومی','پالپ کپ','پالپ زنده','حیات پالپ'],
 'aapd-vpt-permanent':['دائمی','permanent','احیایی','اپکس باز'],
 'aaos-joints':['مفصل مصنوعی','تعویض مفصل','آرتروپلاستی','مفصل پروتزی'],
 'esc-endocarditis':['اندوکاردیت','endocarditis'],
 'aaoms-mronj':['mronj','استئونکروز','بیس فسفونات','دنوزوماب','آنتی رزورپتیو'],
 'asra-last':['last','مسمومیت','سمیت سیستمیک'],
 'articaine-smpc':['آرتیکائین','آرتیکاین','articaine'],
 'sr-endocrowns':['اندوکراون','endocrown'],
 'sr-ids':['ids','immediate dentin','سیل فوری','سیل کردن فوری'],
 'sr-dme':['dme','deep margin','بالا آوردن مارجین'],
 'aapd-sdf':['sdf','دیامین','دی آمین','دیاممین'],
 'eapd-fluoride':['فلوراید','fluoride'],
 'de-sealants':['سیلانت','فیشور','sealant'],
 'de-bruxism':['براکسی','bruxism','براکسر','پارافانکشن'],
 'de-caries-prevention':['دائمی','permanent','فلوراید','پیشگیری'],
}
def allowed(sid,title,body):
 if sid not in GATES:return True
 n=norm(title+' '+body)
 return any(norm(p) in n for p in GATES[sid])
