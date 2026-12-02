# Render the canvas Main.dc.html into a standalone index.html
import re, json, html, subprocess, sys
src=sys.argv[1]; out=sys.argv[2]
s=open(src).read()
js=re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S).group(1)
open('/tmp/rv.js','w').write('class DCLogic{constructor(){this.props={};this.state={}}}\n'+js+'\nconsole.log(JSON.stringify(new Component().renderVals()))')
V=json.loads(subprocess.check_output(['node','/tmp/rv.js']))
body=re.search(r'<x-dc>(.*)</x-dc>', s, re.S).group(1)
helmet=re.search(r'<helmet>(.*?)</helmet>', body, re.S).group(1)
body=re.sub(r'<helmet>.*?</helmet>','',body,flags=re.S)
def esc(v): return html.escape(str(v), quote=True)
def subst(t, scope):
    def f(m):
        v=scope
        for k in m.group(1).strip().split('.'): v=v[k]
        return esc(v)
    return re.sub(r'\{\{\s*([\w.$]+)\s*\}\}', f, t)
pat=re.compile(r'<sc-for list="\{\{(\w+)\}\}" as="(\w+)"[^>]*>(.*?)</sc-for>', re.S)
body=pat.sub(lambda m: ''.join(subst(m.group(3), {**V, m.group(2):it}) for it in V[m.group(1)]), body)
body=subst(body,V)
def crop(m):
    url=m.group(1); emb=url.replace('open.spotify.com/album/','open.spotify.com/embed/album/')+'?utm_source=generator&theme=0'
    return ('<div class="art-crop" style="position: relative; aspect-ratio: 1 / 1; margin-bottom: 12px; overflow: hidden; background: #1A1A18">'
            '<iframe title="Album art via Spotify" src="'+emb+'" width="300" height="152" frameborder="0" loading="lazy" '
            'allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" '
            'style="position: absolute; left: 0; top: 0; border: 0; transform-origin: 0 0"></iframe></div>')
body=re.sub(r'<div class="cover"[^>]*data-embed="([^"]+)"[^>]*>Cover art</div>', crop, body)
body=re.sub(r'<a class="badge" data-badge="([^"]+)" href="([^"]+)" target="_blank" rel="noopener" style="[^"]*">([^<]+)</a>',
  lambda m: '<a href="'+m.group(2)+'" target="_blank" rel="noopener" style="display: inline-flex; line-height: 0"><img src="icons/'+m.group(1)+'?v=3" alt="Listen on '+m.group(3)+'" style="display: block; height: 40px; width: auto"></a>', body)
assert '{{' not in body and '<sc-' not in body
page=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mountain Mosh — Marshall, NC</title>
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#0B0B0A">
{subst(helmet,V).strip()}
<style>html{{scroll-behavior:smooth}}</style>
<script>
/* Scale each Spotify embed so only its 81px artwork (at 12,12 in a 300x152 player) fills the square. */
function fitArt(){{document.querySelectorAll('.art-crop').forEach(function(box){{var k=box.clientWidth/81;var f=box.querySelector('iframe');f.style.transform='scale('+k+') translate(-12px,-12px)';}});}}
window.addEventListener('load',fitArt);window.addEventListener('resize',fitArt);
</script>
</head>
<body>
{body.strip()}
</body>
</html>
'''
open(out,'w').write(page)
print('rendered', len(page))
