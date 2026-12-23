"""Inlines the fonts into the phone page: sources/web.src.html -> web/index.html"""
import base64, os
r = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
b = lambda n: base64.b64encode(open(f'{r}/fonts/Tzir{n}.woff2', 'rb').read()).decode()
t = open(f'{r}/sources/web.src.html', encoding='utf-8').read()
open(f'{r}/web/index.html', 'w', encoding='utf-8').write(t.replace('@@LINE@@', b('Line')).replace('@@SOLID@@', b('Solid')))
