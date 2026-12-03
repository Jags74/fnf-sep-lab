import base64, json, pathlib
R = pathlib.Path(__file__).parent
def b64(p): return base64.b64encode((R / p).read_bytes()).decode()
fonts = ''
for fam, w, p in [('Oswald', 500, 'node_modules/@fontsource/oswald/files/oswald-latin-500-normal.woff2'),
                  ('Oswald', 600, 'node_modules/@fontsource/oswald/files/oswald-latin-600-normal.woff2'),
                  ('Oswald', 700, 'node_modules/@fontsource/oswald/files/oswald-latin-700-normal.woff2'),
                  ('JetBrains Mono', 500, 'node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-500-normal.woff2'),
                  ('JetBrains Mono', 700, 'node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-700-normal.woff2')]:
    fonts += '@font-face{font-family:"%s";font-weight:%d;font-style:normal;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (fam, w, b64(p))
mux = '/* mp4-muxer 5.2.1 · MIT · (c) 2023 Vanilagy */\n' + (R / 'lib/mp4-muxer.min.js').read_text()
import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else 'page.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'index.html'
html = (R / 'src' / SRC).read_text()
sample = json.dumps((R / 'src/sample.txt').read_text(), ensure_ascii=False).replace('<', '\\u003c')
parts = {'/*FONTS*/': fonts, '/*MUXER*/': mux.replace('</script', '<\\/script'), '/*SAMPLE*/': sample,
         '/*PARSER*/': (R / 'src/parser.js').read_text(), '/*ENGINE*/': (R / 'src/engine.js').read_text(), '/*UI*/': (R / 'src/ui.js').read_text()}
for k, v in parts.items():
    if k not in html: continue
    html = html.replace(k, v, 1)
(R / 'dist').mkdir(exist_ok=True)
(R / 'dist' / OUT).write_text(html)
print('dist/' + OUT, len(html.encode()) // 1024, 'KB')
