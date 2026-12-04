import re,glob,os,sys,json
def tf():
    return glob.glob('chapters/*.md')+glob.glob('*.md')+glob.glob('analysis/*.md')+glob.glob('figures/scripts/*.py')+glob.glob('analysis/*.py')
def renum(maps):
    for ch,m in maps.items():
        for old,new in m.items():
            for d,ext in (('figures/scripts','.py'),('figures/out','.png')):
                for p in glob.glob(f'{d}/fig_P2_{ch}_{old}_*{ext}'):
                    os.rename(p,p.replace(f'fig_P2_{ch}_{old}_',f'TMPFIG_{ch}_{new}_'))
        for f in tf():
            t=open(f).read(); o=t
            for old,new in m.items():
                t=t.replace(f'fig_P2_{ch}_{old}_',f'TMPFIG_{ch}_{new}_')
                if f.startswith('chapters/'):
                    t=re.sub(rf'(Figures? |!\[Figure |\*\*Figure ){ch}\.{old}(?![0-9])',rf'\g<1>TMPN{ch}.{new}',t)
                    t=re.sub(rf'(Figures [0-9.]+(?:,| and) ){ch}\.{old}(?![0-9])',rf'\g<1>TMPN{ch}.{new}',t)
            if t!=o: open(f,'w').write(t)
    for d in ('figures/scripts','figures/out'):
        for p in glob.glob(f'{d}/TMPFIG_*'): os.rename(p,p.replace('TMPFIG_','fig_P2_'))
    for f in tf():
        t=open(f).read(); o=t
        t=t.replace('TMPFIG_','fig_P2_').replace('TMPN','')
        if t!=o: open(f,'w').write(t)
if __name__=='__main__':
    maps={int(k):{int(a):b for a,b in v.items()} for k,v in json.loads(sys.argv[1]).items()}
    renum(maps)
