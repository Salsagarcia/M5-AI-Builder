import ast,tokenize,io,keyword,builtins,string,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=(root/'sources/m5_moleculas_core2.py').read_text(encoding='utf-8')
tree=ast.parse(src)
tokens=list(tokenize.generate_tokens(io.StringIO(src).readline))
all_names={t.string for t in tokens if t.type==tokenize.NAME}
# Rename internal symbols only, leaving attribute names and external imports intact.
defs=set()
imports=set()
for node in ast.walk(tree):
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)):defs.add(node.name)
    if isinstance(node,ast.arg):defs.add(node.arg)
    if isinstance(node,ast.Name) and isinstance(node.ctx,ast.Store):defs.add(node.id)
    if isinstance(node,(ast.Import,ast.ImportFrom)):
        imports.update(a.asname or a.name.split('.')[0] for a in node.names)
defs-=imports|set(dir(builtins))|set(keyword.kwlist)|{'ejecutar','HttpError','self'}
counts=collections.Counter()
prev=None
for t in tokens:
    if t.type==tokenize.NAME and not (prev and prev.string=='.'):counts[t.string]+=1
    if t.type not in (tokenize.NL,tokenize.NEWLINE,tokenize.INDENT,tokenize.DEDENT,tokenize.COMMENT):prev=t
pool=[c for c in string.ascii_letters if c not in all_names]
pool += [a+b for a in string.ascii_letters for b in string.ascii_letters if a+b not in all_names and not keyword.iskeyword(a+b) and a+b not in dir(builtins)]
mapping={}
for name in sorted(defs,key=lambda k:(-(len(k)-2)*counts[k],k)):
    if len(name)>2 and len(pool[0])<len(name):mapping[name]=pool.pop(0)
# Pool repeated literal strings as constants, preserving internal keys and UI text.
literal_counts=collections.Counter(t.string for t in tokens if t.type==tokenize.STRING)
literals={}
for literal,count in sorted(literal_counts.items(),key=lambda z:(-(len(z[0])-2)*(z[1]-1),z[0])):
    name=pool[0]
    if count*(len(literal)-len(name))>len(name)+len(literal)+2:
        literals[literal]=pool.pop(0)
keys={}
lines=src.splitlines(keepends=True)
changes=collections.defaultdict(list)
prev=None
for t in tokens:
    r,c=t.start;rr,cc=t.end
    if r==rr:
        rep=None
        if t.type==tokenize.COMMENT:rep=''
        elif t.type==tokenize.NAME and t.string in mapping and not (prev and prev.string=='.'):rep=mapping[t.string]
        elif t.type==tokenize.STRING and t.string in literals:rep=literals[t.string]
        elif t.type==tokenize.STRING and t.string.startswith("'") and t.string.endswith("'") and t.string[1:-1] in keys:rep="'"+keys[t.string[1:-1]]+"'"
        if rep is not None:changes[r-1].append((c,cc,rep))
    if t.type not in (tokenize.NL,tokenize.NEWLINE,tokenize.INDENT,tokenize.DEDENT,tokenize.COMMENT):prev=t
for i,edits in changes.items():
    for a,b,r in sorted(edits,reverse=True):lines[i]=lines[i][:a]+r+lines[i][b:]
s=''.join(lines)
# Remove blank lines and halve two-space indentation.
s='\n'.join(' '*((len(l)-len(l.lstrip()))//2)+l.lstrip().rstrip() for l in s.splitlines() if l.strip())+'\n'
# Compact horizontal gaps where lexer boundaries remain unambiguous.
tokens=list(tokenize.generate_tokens(io.StringIO(s).readline));lines=s.splitlines(keepends=True);changes=collections.defaultdict(list)
prev=None
for t in tokens:
    if prev and prev.end[0]==t.start[0] and prev.end[1]<t.start[1] and prev.type in (tokenize.NAME,tokenize.NUMBER,tokenize.STRING,tokenize.OP) and t.type in (tokenize.NAME,tokenize.NUMBER,tokenize.STRING,tokenize.OP):
        word={tokenize.NAME,tokenize.NUMBER,tokenize.STRING}
        if not (prev.type in word and t.type in word) and not(prev.type==tokenize.NUMBER and t.string=='.'):
            changes[t.start[0]-1].append((prev.end[1],t.start[1],''))
    prev=t
for i,edits in changes.items():
    for a,b,r in sorted(edits,reverse=True):lines[i]=lines[i][:a]+r+lines[i][b:]
s='# Moleculas V0.3 (sources/)\n'+''.join(n+'='+v+'\n' for v,n in literals.items())+''.join(lines)
compile(s,'compact','exec')
(root/'pending/m5_moleculas_core2.py').write_text(s,encoding='utf-8')
print('Before',len(src),'after',len(s),'saving',len(src)-len(s))
