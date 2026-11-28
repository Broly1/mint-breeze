#!/usr/bin/env python3
"""Build the "Mint Breeze" icon themes: Breeze with Mint-Y green folders and the Mint KDE menu logo.

usage: python3 -I mkmintbreeze.py BREEZE_SRC LOGO_THEME_DIR OUT_DIR
  BREEZE_SRC      folder holding breeze/ and breeze-dark/ (places/, mimetypes/, index.theme)
  LOGO_THEME_DIR  source/logo-icons (MintBreezeGreen/ and MintBreezeGreen-Dark/ hold the scalable logo icons)
  OUT_DIR         gets MintBreeze/ and MintBreeze-Dark/

Breeze draws folders with `class="ColorScheme-Accent"` inside a stylesheet whose id is
`current-color-scheme`; Plasma rewrites that stylesheet with the user's accent colour at load time.
We set the accent colour to Mint green and rename the id, so the folders stay green whatever
accent the user picks. Everything else is inherited from Breeze.
"""
import configparser, os, re, shutil, sys

MINT_GREEN = '#50c16f'          # main folder colour of Mint-Y (Linux Mint's default green)
src, logo_src, out = sys.argv[1:4]
THEMES = (('breeze', 'MintBreeze', 'Mint Breeze', 'MintBreezeGreen'),
          ('breeze-dark', 'MintBreeze-Dark', 'Mint Breeze Dark', 'MintBreezeGreen-Dark'))
ACCENT = re.compile(r'(\.ColorScheme-Accent\s*\{\s*color\s*:\s*)#[0-9a-fA-F]{3,8}')


def recolor(svg):
    svg = ACCENT.sub(r'\g<1>' + MINT_GREEN, svg)
    return svg.replace('id="current-color-scheme"', 'id="mint-breeze-colors"')


def section(cp, name):
    return dict(cp[name]) if cp.has_section(name) else None


for base, name, title, logo in THEMES:
    bdir, odir = os.path.join(src, base), os.path.join(out, name)
    shutil.rmtree(odir, ignore_errors=True)
    bindex = configparser.ConfigParser(strict=False, interpolation=None)
    bindex.optionxform = str
    bindex.read(os.path.join(bdir, 'index.theme'))
    done, dirs = set(), set()

    # 1. real files that use the accent colour: every folder icon (plus network-workgroup, a folder too)
    for ctx in ('places',):
        for root, _, files in os.walk(os.path.join(bdir, ctx)):
            for f in files:
                p = os.path.join(root, f)
                if os.path.islink(p) or not f.endswith('.svg'):
                    continue
                svg = open(p, encoding='utf-8').read()
                if 'ColorScheme-Accent' not in svg:
                    continue
                rel = os.path.relpath(p, bdir)
                dst = os.path.join(odir, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                open(dst, 'w', encoding='utf-8').write(recolor(svg))
                done.add(os.path.realpath(p))
                dirs.add(os.path.dirname(rel))

    # 2. aliases (folder-blue, inode-directory ...) that end at one of those files
    for ctx in ('places', 'mimetypes'):
        for root, _, files in os.walk(os.path.join(bdir, ctx)):
            for f in files:
                p = os.path.join(root, f)
                if not os.path.islink(p) or os.path.realpath(p) not in done:
                    continue
                rel = os.path.relpath(p, bdir)
                target_rel = os.path.relpath(os.path.realpath(p), bdir)
                dst = os.path.join(odir, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.symlink(os.path.relpath(os.path.join(odir, target_rel), os.path.dirname(dst)), dst)
                dirs.add(os.path.dirname(rel))

    # 2b. HiDPI size folders (places/16@2x -> 16 ...) are directory symlinks in Breeze: mirror them
    for ctx in ('places', 'mimetypes'):
        cdir = os.path.join(bdir, ctx)
        for d in sorted(os.listdir(cdir)) if os.path.isdir(cdir) else ():
            p = os.path.join(cdir, d)
            if os.path.islink(p) and f'{ctx}/{os.readlink(p)}' in dirs:
                os.symlink(os.readlink(p), os.path.join(odir, ctx, d))
                dirs.add(f'{ctx}/{d}')

    # 3. the Mint KDE menu / distributor logo
    for sub in ('scalable/places', 'scalable/apps'):
        s = os.path.join(logo_src, logo, sub)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(odir, sub), symlinks=True)
            dirs.add(sub)

    # 4. index.theme: copy each directory's metadata from Breeze
    def key(d):
        size = re.match(r'[a-z]+/(\d+)', d)
        return (d.split('/')[0], int(size.group(1)) if size else 9999, d)
    ordered = sorted(dirs, key=key)
    lines = ['[Icon Theme]', f'Name={title}',
             'Comment=Breeze with Linux Mint green folders and the Mint KDE menu logo',
             f'Inherits={base},hicolor', 'DisplayDepth=32', 'Example=folder',
             'FollowsColorScheme=true', f'Directories={",".join(ordered)}', '']
    for d in ordered:
        meta = section(bindex, d) or {'Size': '256', 'MinSize': '8', 'MaxSize': '1024', 'Type': 'Scalable',
                                       'Context': 'Places' if 'places' in d else 'Applications'}
        lines += [f'[{d}]'] + [f'{k}={v}' for k, v in meta.items()] + ['']
    open(os.path.join(odir, 'index.theme'), 'w').write('\n'.join(lines))
    n_files = sum(1 for r, _, fs in os.walk(odir) for f in fs if not os.path.islink(os.path.join(r, f)))
    n_links = sum(1 for r, _, fs in os.walk(odir) for f in fs if os.path.islink(os.path.join(r, f)))
    print(f'{name}: {n_files} files, {n_links} links, {len(ordered)} dirs')
