"""Mouth shapes for a Hindi line: ElevenLabs word times + Devanagari -> [[seconds, vowel], ...] for a shot's say.times.
Each written vowel sign (or the silent a) is one shape, spread evenly over its word; m, b, p and the dots close the lips."""
VS={'ा':'a','ि':'i','ी':'i','ु':'u','ू':'u','े':'e','ै':'e','ो':'o','ौ':'o','ृ':'i','ॉ':'o','ॅ':'e'}
VI={'अ':'a','आ':'a','इ':'i','ई':'i','उ':'u','ऊ':'u','ए':'e','ऐ':'e','ओ':'o','औ':'o','ऋ':'i','ऑ':'o'}
def shapes(w):
    w=[c for c in w if '\u0900'<=c<='\u097f' and c not in '।॥\u093c']; o=[]
    for i,c in enumerate(w):
        nx=w[i+1] if i+1<len(w) else ''
        if c in VI: o.append(VI[c])
        elif c in VS: o.append(VS[c])
        elif '\u0915'<=c<='\u0939' or '\u0958'<=c<='\u095f':
            if c in 'मबपभ': o.append('n')
            if nx not in VS and nx!='्' and i+1<len(w): o.append('a')         # the silent a, not at the end of a word
        elif c in 'ंँ' and i+1==len(w) and len(w)>3: o.append('n')
    return o or ['a']
def times(words):
    out=[]; last=0
    for w in words:
        if w['text'].startswith('['): continue
        if w['start']-last>.12 and out: out.append([round(last,2),'n'])
        s=shapes(w['text']); end=min(w['end'],w['start']+.22*len(s)+.12) if w['text'][-1] in '।?!…,' else w['end']
        for i,v in enumerate(s): out.append([round(w['start']+(end-w['start'])*i/len(s),2),v])
        last=end
    return out+[[round(last,2),'n']]
