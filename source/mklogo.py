import json,sys
L=json.load(open(sys.argv[1]))
def logo(gear,badge_top,badge_bot,lm,ident='g'):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{L['vb']}" width="256" height="256">
<defs><linearGradient id="{ident}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{badge_top}"/><stop offset="1" stop-color="{badge_bot}"/></linearGradient></defs>
<g transform="{L['G1']}"><g transform="{L['G2']}">
<path d="{L['gear']}" fill="{gear}" fill-rule="evenodd"/>
<path d="{L['badge']}" fill="url(#{ident})" fill-rule="evenodd"/>
<path d="{L['lm']}" fill="{lm}" fill-rule="evenodd"/></g></g></svg>
'''
out=sys.argv[2]
open(out+'/logo-light.svg','w').write(logo('#31363b','#3fd08c','#24a065','#ffffff'))   # for light panels
open(out+'/logo-dark.svg','w').write(logo('#fcfcfc','#3fd08c','#24a065','#ffffff'))    # for dark panels
