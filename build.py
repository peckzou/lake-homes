import base64,subprocess
subprocess.run(['node_modules/.bin/esbuild','main.js','--bundle','--minify','--outfile=bundle.js'],check=True)
import os
if os.path.exists('V2/Plan.png'): subprocess.run(['convert','V2/Plan.png','-resize','720','map.jpg'],check=True)
s=open('shell.html').read().replace('MAPDATA','data:image/jpeg;base64,'+base64.b64encode(open('map.jpg','rb').read()).decode()).replace('CODEHERE',open('bundle.js').read().replace('PAYLOAD',open('data').read()).replace('</script','<\\/script'))
open('docs/index.html','w').write(s+'\n<!--'+open('node_modules/three/LICENSE').read()+'-->')
