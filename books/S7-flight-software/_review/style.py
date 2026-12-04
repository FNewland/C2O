import re,pathlib,sys
V=pathlib.Path(__file__).resolve().parents[1]
STOCK=r'\b(crucial|vital|pivotal|seamless(ly)?|leverag\w*|landscape|realm|foster\w*|underscor\w*|holistic|nuanced|myriad|paramount|genuine(ly)?|truly|quietly|silently|robust(ly|ness)?)\b'
PATS={
 'reversal_not_but': r'\bnot\b[^.;:\n]{1,60}?,? but\b',
 'is_not_it_is': r'\bis not\b[^.\n]{1,60}?[;—–-]\s*it is\b|\bisn\'t\b[^.\n]{1,60}?it\'s\b',
 'comma_not': r'(?<![0-9]), not (?!only|just|all|even|yet|least|necessarily|to\b|a single|one\b|zero|before|after|when|if)\w',
 'label_colon': r'(?:^|\. )(?:The (?:lesson|point|key|takeaway|catch|result|answer|upshot|insight|trick|rule|moral)|Key (?:insight|point|lesson)|Bottom line|In short|Put simply)\s*:',
 'announced_count': r'\b(?:Two|Three|Four|Five|Six|Seven)\s+(?:things|rules|lessons|ideas|reasons|points|questions|steps|properties|facts|principles|features|observations)\b',
 'summary_closer': r'(?:That|This) is (?:why|what|how)\b',
 'think_about_it': r'Think about it',
 'stock': STOCK,
}
tot={}; words=0; dashes=0; hits=[]
for f in sorted((V/'chapters').glob('*.md')):
    lines=f.read_text().splitlines()
    incode=False
    for n,l in enumerate(lines,1):
        if l.startswith('```'): incode=not incode; continue
        if incode or l.startswith('#') or l.startswith('**Figure') or l.startswith('![') or l.startswith('|') or l.startswith('**Table') or l.startswith('> **Table'): 
            continue
        body=re.sub(r'`[^`]*`','',l)
        words+=len(body.split()); dashes+=body.count('—')
        for k,p in PATS.items():
            for m in re.finditer(p,body,re.I if k in('stock',) else 0):
                if k=='stock' and m.group(0).lower().startswith('robust') : pass
                tot[k]=tot.get(k,0)+1; hits.append((f.name,n,k,body[max(0,m.start()-50):m.end()+30]))
print('words',words,'em dashes',dashes,'per 1000',round(1000*dashes/words,2))
print(tot)
if '-v' in sys.argv:
    for h in hits: print(h)
