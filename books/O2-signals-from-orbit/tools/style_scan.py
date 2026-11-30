# Series style scan: counts AI-sounding patterns in the prose (em dashes, reversal frames, label-colon reveals,
# announced counts, "That is why" closers, stock words, repeated sentences). Run from the book root before each release.
import re,glob,sys,collections,json
files=sorted(glob.glob('chapters/*.tex'))
def prose(s):
    s=re.sub(r'\\begin\{(codeblock|Verbatim|verbatim|lstlisting|equation\*?|align\*?|gather\*?|tabular\*?|xltabular|tabularx|tikzpicture)\}.*?\\end\{\1\}',' ',s,flags=re.S)
    s=re.sub(r'(?m)^\s*%.*$','',s)
    s=re.sub(r'\$[^$]*\$','X',s)
    s=re.sub(r'\\(label|ref|eqref|cite|includegraphics|hyperref|href|url|code|emph)(\[[^\]]*\])?\{([^{}]*)\}',lambda m: m.group(3) if m.group(1) in('emph','code') else 'X',s)
    s=s.replace('---','—')
    return s
pat={
 'emdash':re.compile(r'—'),
 'not_A_it_is_B':re.compile(r'\b(is|are|was|were)\s+not\s+[^.;—]{1,60}?(?:—|;|,)\s*(?:it|they|this|that)\s+(?:is|are|was|were)\b',re.I),
 'not_A_but_B':re.compile(r'\bnot\s+(?:a |an |the |just |only |merely )?[^.;,—]{1,40}?\s+but\s+',re.I),
 'comma_A_not_B':re.compile(r',\s+not\s+(?:a |an |the )?[a-z][^.;,]{0,40}[.;]',re.I),
 'label_colon':re.compile(r'\b(The lesson|The point|The key|Key insight|Think about it|The catch|The upshot|The takeaway|Bottom line|The result|The rule|The trick|In short)\s*:',re.I),
 'announced_count':re.compile(r'(?:^|[.!?]\s+)(Two|Three|Four|Five|Six|Seven)\s+(?:things|rules|reasons|ideas|steps|points|facts|lessons|principles|effects|questions|habits|checks|numbers|parts|features|properties|ways|sources|limits|choices|mistakes)\b',re.M),
 'summary_closer':re.compile(r'(?:That|This) is (?:why|what|how)\b'),
 'stock':re.compile(r'\b(crucial(?:ly)?|robust(?:ly|ness)?|landscape|leverag\w*|silently|seamless\w*|delve\w*|pivotal|tapestry|underscore\w*|nuanced|holistic|game[- ]changer|unlock\w*|harness\w*|vital|essential(?:ly)?|key to|in essence|ultimately|notably|it\'s worth noting|worth noting)\b',re.I),
}
tot=collections.Counter(); per=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list); words=0; pw={}
sents=collections.Counter(); sloc=collections.defaultdict(list); dbl=[]
for f in files:
    t=prose(open(f).read()); w=len(re.findall(r"[A-Za-z]{2,}",t)); words+=w; pw[f]=w
    for k,p in pat.items():
        for m in p.finditer(t):
            tot[k]+=1; per[f][k]+=1
            if len(ex[k])<400: ex[k].append((f, re.sub(r'\s+',' ',t[max(0,m.start()-90):m.end()+60])))
    for s in re.split(r'(?<=[.!?])\s+',re.sub(r'\s+',' ',t)):
        if s.count('—')>=4 or (s.count('—')>=3): dbl.append((f,s[:220]))
        k=s.strip()
        if 25<len(k)<160 and not k.startswith('\\'): sents[k]+=1; sloc[k].append(f)
print('prose words',words)
for k,v in tot.items(): print(f'{k:16s} {v:5d}  per1000 {1000*v/words:.2f}')
print('sentences with >=3 dashes',len(dbl))
rep=[(k,n,sorted(set(sloc[k]))) for k,n in sents.items() if n>1]
print('repeated sentences',len(rep))
json.dump({'ex':ex,'dbl':dbl,'rep':rep,'per':{f:dict(c) for f,c in per.items()},'pw':pw},open('build/style_scan.json','w'),indent=0)
