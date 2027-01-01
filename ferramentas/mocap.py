# Baixa os movimentos da CMU (uso livre) e escolhe os trechos
import os, re, json, urllib.request
D = os.path.expanduser('~/mh/mocap/'); B = 'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/'
pega = lambda u: urllib.request.urlopen(u, timeout=60).read()
for n in ('cmu-mocap-index-text.txt', 'cmu-mocap-index-spreadsheet.csv', 'README.md'):
    try: t = pega(B+n).decode('utf8', 'ignore'); print('INDICE', n, len(t)); open(D+n, 'w').write(t)
    except Exception as e: print('AVISO', n, e)
t = open(D+'cmu-mocap-index-text.txt').read() if os.path.exists(D+'cmu-mocap-index-text.txt') else ''
for l in t.split('\n'):
    if re.search(r'stand|idle|wait|talk|conver|cheer|clap|phone|gestur|argu|excit|lean|cross|look around|celebrat|wave|yell|laugh', l, re.I): print('  ', l[:110])
# clipe: [arquivo, duração mínima, máxima, início, fim]
C = {'anda': ['07_01', .9, 1.4], 'corre': ['35_17', .55, .95], 'parado': ['13_35', 3, 7], 'fala': ['18_08', 4, 8], 'torce': ['13_29', 1, 4]}
for c in C.values():
    a = c[0]; p = D+a+'.bvh'
    if not os.path.exists(p):
        try: open(p, 'wb').write(pega(f"{B}data/{int(a.split('_')[0]):03d}/{a}.bvh")); print('BAIXOU', a)
        except Exception as e: print('AVISO', a, e)
json.dump(C, open(D+'clipes.json', 'w'))
