import re,sys,subprocess,json
src=open(sys.argv[1]).read()
paths=[re.sub(r'\s+',' ',m.group(0)) for m in re.finditer(r'<path\b[^>]*>',src,re.S)]
def attr(t,a):
    m=re.search(r' %s="([^"]*)"'%a,t); return m.group(1) if m else None
gear_d=attr(paths[1],'d'); badge_d=attr(paths[2],'d'); lm_d=attr(paths[4],'d')
G1='translate(-39.024988,-207.93006)'; G2='matrix(5.5459497,0,0,5.5459497,-139.94066,-1043.7121)'
# find bbox with inkscape after composing
def svg(gear,badge,lm,extra='',vb=None):
    vbs=f'viewBox="{vb}"' if vb else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" {vbs}>{extra}<g transform="{G1}"><g transform="{G2}">
<path d="{gear_d}" fill="{gear}" fill-rule="evenodd"/>
<path d="{badge_d}" fill="{badge}" fill-rule="evenodd"/>
<path d="{lm_d}" fill="{lm}" fill-rule="evenodd"/></g></g></svg>'''
open('/tmp/_probe.svg','w').write(svg('#000','#000','#000'))
out=subprocess.run(['inkscape','--query-all','/tmp/_probe.svg'],capture_output=True,text=True).stdout.splitlines()[0].split(',')
x,y,w,h=map(float,out[1:5]); pad=max(w,h)*0.02; side=max(w,h)+2*pad
vb=f'{x-(side-w)/2:.3f} {y-(side-h)/2:.3f} {side:.3f} {side:.3f}'
json.dump({'vb':vb,'gear':gear_d,'badge':badge_d,'lm':lm_d,'G1':G1,'G2':G2},open(sys.argv[2],'w'))
print(vb)
