# Monoline glyphs modelled on the Mint 17.3 3D lettering. Units: cap height 100, y down, baseline y=100.
import sys
S = 13                       # stroke width (the 17.3 lettering is fairly thin)
XH = 24                      # top of the lowercase (x-height = 76% of cap height)
r = 13                       # corner radius of the arches
G = {
 'L': (46, f"M7.5,0 V92.5 H46"),
 'i': (15, f"M7.5,{XH} V100 M7.5,0 V13"),
 'n': (56, f"M7.5,100 V{XH+r+7.5} A{r},{r} 0 0 1 {7.5+r},{XH+7.5} H{48.5-r} A{r},{r} 0 0 1 48.5,{XH+r+7.5} V100"),
 'u': (56, f"M7.5,{XH} V{92.5-r} A{r},{r} 0 0 0 {7.5+r},92.5 H{48.5-r} A{r},{r} 0 0 0 48.5,{92.5-r} V{XH} M48.5,{92.5-r} V100"),
 'X': (64, "M5,0 L59,100 M59,0 L5,100"),
 'M': (90, f"M7.5,100 V{7.5+r} A{r},{r} 0 0 1 {7.5+r},7.5 H{45-r} A{r},{r} 0 0 1 45,{7.5+r} V100 M45,{7.5+r} A{r},{r} 0 0 1 {45+r},7.5 H{82.5-r} A{r},{r} 0 0 1 82.5,{7.5+r} V100"),
 't': (40, f"M7.5,0 V{92.5-r} A{r},{r} 0 0 0 {7.5+r},92.5 H40 M0,{XH+7.5} H40"),
 '2': (58, f"M7.5,{7.5+r+6} A{r+6},{r+6} 0 0 1 {7.5+r+6},7.5 H{50.5-r-6} A{r+6},{r+6} 0 0 1 50.5,{7.5+r+6} V30 A16,16 0 0 1 46,41 L9,92.5 H58"),
 '7': (56, "M3,7.5 H54 L19,100"),
}
def word(text, gap, out):
    x = 0; parts = []
    for ch in text:
        w, d = G[ch]
        parts.append(f'<path transform="translate({x},0)" d="{d}" fill="none" stroke="#000" stroke-width="{S}" stroke-linejoin="miter" stroke-linecap="butt" stroke-miterlimit="10"/>')
        x += w + gap
    W = x - gap
    open(out, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 {W+12} 112" width="{(W+12)*4}" height="448">' + ''.join(parts) + '</svg>')
d = sys.argv[1]
word('LinuX', 3, d + '/linux.svg')
word('Mint', 3, d + '/mint.svg')
word('27', 3, d + '/27.svg')
