"""Scan prose for AI-sounding patterns. Usage: python3 ai_tells_scan.py [files...]  (AITELL=--list to print hits)"""
import re,glob,collections,json
T={
 'A. "is not X — it is Y" reversal': r"\b(?:is|are|was|were)(?:n't| not) [^.;:—]{2,80}(?:;|—|–|\.|,) (?:it|they|this|that) (?:is|are|was|were)\b",
 'B. "not X but Y" / "not X, but Y"': r"\bnot (?:just |only |merely |simply )?[^.;:—]{2,60},? but (?!also)",
 'C. "X, not Y" tail': r",\s+not\s+(?:a |an |the |to |by |in |on |for |as |at |after |before )?[\w-]+[^.;,]{0,30}[.;]",
 'D. Label-colon reveal ("The lesson: …")': r"(?:^|(?<=\. ))(?:The )?(?:lesson|point|rule|result|upshot|catch|answer|moral|takeaway|key|trick|message|bottom line|short version|test)s?:\s",
 'E. Announced count ("Three rules …", "Four principles …")': r"(?:^|(?<=\. ))(?:Two|Three|Four|Five|Six|Seven) (?:rules|principles|conventions|things|questions|habits|lessons|ideas|points|reasons|tests|properties|features) (?:\w+ ){0,4}?(?:matter|follow|shape|make|apply|govern|keep|stand out|explain|decide)\w*\b",
 'F. "What matters is …" / "The real …"': r"\b(?:What matters (?:is|here)|What counts is|The real (?:question|point|work|test|risk|danger|value|lesson)|The hard part is|The trick is)\b",
 'G. "That is (why|the point|what) …" summary closer': r"(?:^|(?<=\. ))(?:That|This) is (?:why|the point|what|exactly|precisely|the whole point|the reason)\b",
 'H. "never … always" absolutes in prose': r"\bnever [^.]{3,60}\balways\b|\balways [^.]{3,60}\bnever\b",
 'I. "In other words / Put simply / In short"': r"\b(?:In other words|Put simply|Simply put|In short|In essence|At its core|Put another way)\b",
 'J. Stock words': r"\b(?:crucial(?:ly)?|vital|pivotal|robust|seamless(?:ly)?|leverag\w+|delve\w*|landscape|realm|foster\w*|underscor\w+|holistic|streamlin\w+|empower\w*|nuanced|myriad|paramount|meticulous\w*|bespoke|genuinely|truly|quietly|silently)\b",
 'K. Paired fragments ("No X. No Y.")': r"(?:^|(?<=\. ))No [a-z][^.]{0,25}\. No [a-z]",
}
def lines(p):
    out=[];inc=False
    for i,l in enumerate(open(p,encoding='utf-8').read().split('\n'),1):
        if '<!--' in l: inc=True
        if inc:
            if '-->' in l: inc=False
            continue
        if re.match(r'(\||!\[|\{\{|\s*\d+\.\s.*https?://|\*\[?Source|> \*\*Recommended)',l): continue
        out.append((i,l))
    return out
res=collections.defaultdict(list); W=0
import sys, os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # books/
FILES=sys.argv[1:] or (glob.glob(ROOT+'/*/chapters/*.md')+glob.glob(ROOT+'/*/chapters/*.tex'))
for book,glb in [('', f) for f in FILES]:
  for p in sorted(glob.glob(glb)):
    for i,l in lines(p):
        W+=len(l.split())
        for k,pat in T.items():
            for m in re.finditer(pat,l,flags=re.I if k[0] in 'J' else 0):
                a=max(0,m.start()-90); b=min(len(l),m.end()+90)
                res[k].append((book, p.split('/')[-1], i, l[a:b].strip()))
json.dump(res,open('/tmp/ai_tells.json','w'))
dashes=0
for _,f in [('',f) for f in FILES]:
    for i,l in lines(f): dashes+=l.count('—')
print('prose words',W,' em dashes per 1000 words',round(dashes/max(W,1)*1e3,2))
for k in T: print(f'{len(res[k]):5d}  {k}')
if '--list' in os.environ.get('AITELL',''):
    for k in T:
        for b,f,i,t in res[k]: print(k[:2],f,i,t[:160])
