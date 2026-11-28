import re,sys
src,dst,name=sys.argv[1:4]
MAP={'61,174,233':'48,186,120',   # accent / selection / focus  -> #30BA78
     '29,153,243':'38,170,108',   # hover / active text
     '41,128,185':'30,135,88',    # links
     '163,212,250':'164,226,196', # light tints
     '30,87,116':'22,92,62'}      # dark selection tint
out=[]
for line in open(src):
    if line.startswith('Name='): line=f'Name={name}\n'
    elif line.startswith('Name['): continue
    elif '=' in line and not line.startswith('['):
        k,v=line.split('=',1)
        v=re.sub(r'\b\d{1,3},\d{1,3},\d{1,3}\b',lambda m:MAP.get(m.group(0),m.group(0)),v); line=k+'='+v
    out.append(line)
open(dst,'w').writelines(out)
