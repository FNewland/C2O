import re,glob
maps={2:{4:1,1:2,2:3,3:4},3:{3:2,2:3},4:{2:1,1:2},8:{5:4,4:5},15:{3:2,2:3}}
files=glob.glob('chapters/*.md')+['PLAN.md','NUMBERS.md','EOSAT1_EXTENSIONS.md','SOURCES.md','TOOLS.md']+glob.glob('analysis/NUMBERS_ch*.md')+glob.glob('analysis/EXTENSIONS_ch*.md')+glob.glob('analysis/SOURCES_ch*.md')+glob.glob('analysis/*.py')+glob.glob('figures/scripts/*.py')
n=0
for f in files:
    s=open(f).read(); o=s
    for ch,m in maps.items():
        for a,b in m.items():
            s=re.sub(rf'\bWE{ch}\.{a}(?![0-9])',f'WEX{ch}.{b}',s)
            s=re.sub(rf'((?:Worked [Ee]xamples?|Examples?) ){ch}\.{a}(?![0-9])',rf'\g<1>X{ch}.{b}',s)
            s=re.sub(rf'((?:Worked [Ee]xamples|Examples) [0-9.]+(?:,| and) ){ch}\.{a}(?![0-9])',rf'\g<1>X{ch}.{b}',s)
    s=s.replace('WEX','WE')
    s=re.sub(r'((?:Worked [Ee]xamples?|Examples?) [0-9. ,and]*?)X(\d+\.\d)',r'\1\2',s)
    s=re.sub(r'((?:Worked [Ee]xamples?|Examples?) [0-9. ,and]*?)X(\d+\.\d)',r'\1\2',s)
    if s!=o: open(f,'w').write(s); n+=1
print(n,'files changed')
