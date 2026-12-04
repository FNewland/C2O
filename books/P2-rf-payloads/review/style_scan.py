import re,glob,os,sys
V=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
stock=r'\b(crucial|vital|pivotal|robust|robustly|seamless\w*|leverag\w*|landscape|realm|foster\w*|underscor\w*|holistic\w*|nuanced|myriad|paramount|genuine\w*|truly|quietly|silently|delve\w*|tapestry)\b'
pats={
 'reversal_not_but':r'\bnot\b[^.;:]{1,60}?\bbut\b',
 'reversal_is_not_it_is':r'\bis not\b[^.]{0,60}[;,—–-]\s*it is\b',
 'reversal_comma_not':r', not (?:a|an|the|by|in|on|at|for|to|as|from|with|its|their|one|two|\w+ly)?\s?\w+[,.]',
 'label_colon':r'(?:^|\. )(?:The (?:lesson|point|key|result|answer|catch|upshot|takeaway|insight|trick|message|bottom line)|Key (?:insight|point|lesson)|Bottom line|In short|Put simply|The short answer)\s*:',
 'think_about_it':r'Think about it',
 'announced_count':r'\b(?:Two|Three|Four|Five|Six|Seven) (?:things|rules|reasons|lessons|points|features|ideas|questions|steps|effects|facts|properties|principles|factors|choices|decisions|ingredients)\b',
 'summary_closer':r'\b(?:That is why|This is why|That is what|This is what|That is how|This is how|Which is why)\b',
 'stock':stock,
 'us_spelling':r'\b(?:\w+iz(?:e|es|ed|ing|ation|ations)|color\w*|behavior\w*|modeling|modeled|center(?:ed|s)?|analyz\w*|catalog\b|fiber|meter(?:s)?\b|favor\w*|labor\b|gray|defense|license[ds]?\b(?= to)|program(?:me)?s? (?:is|was))\b',
}
allow_us={'size','sizes','sized','sizing','prize','seize','capsize','resize','resized','oversize','oversized','undersized','downsize','maximize'}
tot={k:0 for k in pats}; words_all=0; dash_all=0
hits=[]
for f in sorted(glob.glob(V+'/chapters/*.md')):
    b=os.path.basename(f); t=open(f).read()
    lines=t.split('\n'); w=0; d=0
    for i,l in enumerate(lines):
        body=not(l.startswith('#') or l.startswith('**Figure') or l.startswith('**Table') or l.startswith('![') or l.startswith('|') or l.startswith('*[Source'))
        lc=re.sub(r'\$[^$]*\$','',l); lc=re.sub(r'`[^`]*`','',lc)
        if body:
            w+=len(lc.split()); d+=lc.count('—')
        for k,p in pats.items():
            for m in re.finditer(p,lc,flags=0 if k!='stock' else re.I):
                s=m.group(0)
                if k=='us_spelling':
                    wd=s.lower()
                    if wd in allow_us or wd.endswith('size') or wd.endswith('sized') or wd.endswith('sizes') or wd.endswith('sizing') or wd in('meter','meters') and 'power meter' in lc.lower(): continue
                    if re.match(r'(citizen|horizon|realiz)',wd) and not wd.startswith('realiz'): continue
                    if wd.startswith('horiz') or wd.startswith('citiz') or wd.startswith('denizen') : continue
                if k=='stock' and s.lower()=='robust' and re.search(r'robust (?:to|against|estimat|statistic)',lc,re.I): continue
                tot[k]+=1; hits.append((b,i+1,k,s,lc[max(0,m.start()-60):m.end()+40]))
    words_all+=w; dash_all+=d
    print(f'{b:45s} words {w:6d} em-dashes {d:3d} ({1000*d/max(w,1):.2f}/1000)')
print('TOTAL words',words_all,'dashes',dash_all,f'{1000*dash_all/words_all:.2f}/1000')
print(tot)
if '-v' in sys.argv:
    for h in hits: print(h[0][:2],h[1],h[2],'|',h[3],'|',h[4])
