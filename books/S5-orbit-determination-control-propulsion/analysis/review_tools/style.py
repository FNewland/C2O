import re,glob,os,sys
os.chdir(str(__import__('pathlib').Path(__file__).resolve().parents[2]/'chapters'))
stock=r"\b(crucial|vital|pivotal|robust\w*|seamless\w*|leverag\w*|landscape|realm|foster\w*|underscor\w*|holistic|nuanced|myriad|paramount|genuine\w*|truly|quietly|silently)\b"
pats={'notbut':r"\bnot\b[^.;:]{1,60}?\bbut\b",'isnot_itis':r"\bis not\b[^.]{0,80}[;—–-] ?it is\b",
 'comma_not':r",\s+not\s+",'labelcolon':r"(?:^|\. )(?:The )?(?:lesson|key insight|insight|takeaway|bottom line|point|upshot|catch|answer|result is|moral|rule)\s*:",
 'closer':r"\b(That is why|This is why|That is what|This is what|That is how|This is how)\b",
 'count':r"\b(Two|Three|Four|Five|Six|Seven) (things|rules|reasons|lessons|points|questions|ideas|steps|ways|factors|features)\b",
 'think':r"Think about it",'stock':stock,'americ':r"\b\w+(?:iz(?:e|es|ed|ing|ation|ations)|yz(?:e|ed|es|ing))\b|\b(?:color|behavior|modeling|modeled|center|centered|meter|liter|defense|fiber|favor|analog)\b"}
tot={}
mode=sys.argv[1] if len(sys.argv)>1 else 'sum'
for f in sorted(glob.glob('*.md')):
    lines=open(f).read().split('\n')
    body=[l for l in lines if not l.startswith('#') and not l.startswith('**Figure') and not l.startswith('**Table') and not l.startswith('|') and not l.startswith('*[Source') and not l.startswith('![')]
    text='\n'.join(body)
    words=len(re.findall(r"\w+",text)); dashes=text.count('—')
    cnt={}
    for k,p in pats.items():
        for i,l in enumerate(lines):
            if l.startswith('#') or l.startswith('![') : continue
            for m in re.finditer(p,l,re.I if k not in('closer','count') else 0):
                if k=='americ' and re.search(r'(size|organiz)',m.group(0)) is None and False: pass
                cnt[k]=cnt.get(k,0)+1
                if mode=='detail' and (len(sys.argv)<3 or k in sys.argv[2].split(',')):
                    print(f"{f}:{i+1}:{k}: …{l[max(0,m.start()-70):m.end()+50]}…")
    print(f, words, 'words', dashes,'em-dashes', round(dashes/words*1000,2),'/1000', cnt) if mode=='sum' else None
