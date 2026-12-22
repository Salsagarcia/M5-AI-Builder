import ast,tokenize,io,keyword,builtins,string,collections,symtable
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
external_keywords={kw.arg for call in ast.walk(tree) if isinstance(call,ast.Call) and isinstance(call.func,ast.Attribute) for kw in call.keywords if kw.arg}
defs-=imports|set(dir(builtins))|set(keyword.kwlist)|external_keywords|{'ejecutar','HttpError','self'}
counts=collections.Counter()
prev=None
for t in tokens:
    if t.type==tokenize.NAME and not (prev and prev.string=='.'):counts[t.string]+=1
    if t.type not in (tokenize.NL,tokenize.NEWLINE,tokenize.INDENT,tokenize.DEDENT,tokenize.COMMENT):prev=t
pool=[c for c in string.ascii_letters if c not in all_names]
pool += [a+b for a in string.ascii_letters for b in string.ascii_letters if a+b not in all_names and not keyword.iskeyword(a+b) and a+b not in dir(builtins)]
# Highest-frequency identifiers and literal constants get scarce one-letter names first.
mapping={};literals={}
literal_counts=collections.Counter(t.string for t in tokens if t.type==tokenize.STRING)
candidates=[(counts[k],k,0) for k in defs if len(k)>2]
candidates += [(n-1,v,1) for v,n in literal_counts.items() if n*(len(v)-2)>len(v)+4]
for _,v,kind in sorted(candidates,key=lambda x:(-x[0],x[2],x[1])):
    name=pool[0]
    if kind:
        if literal_counts[v]*(len(v)-len(name))>len(name)+len(v)+2:literals[v]=pool.pop(0)
    elif len(name)<len(v):mapping[v]=pool.pop(0)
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
s=''.join(lines)
# Reuse unused single-letter symbols in each function scope. The parent
# pass renames local bindings and all nested uses together (including nonlocal).
def shrink(s,leaf):
    tree=ast.parse(s);keywords={n.arg for n in ast.walk(tree) if isinstance(n,ast.keyword)}
    scopes={}
    def collect(table):
        if table.get_type()=='function':scopes[table.get_name(),table.get_lineno()]=table
        for child in table.get_children():collect(child)
    collect(symtable.symtable(s,'compact','exec'))
    changes=collections.defaultdict(list);lines=s.splitlines(keepends=True)
    for f in ast.walk(tree):
        if not isinstance(f,ast.FunctionDef):continue
        body=[n for stmt in f.body for n in ast.walk(stmt)]
        nested=any(isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.Lambda)) for n in body)
        if nested==leaf:continue
        if not leaf and any(isinstance(n,ast.FunctionDef) and n is not f and n.lineno<f.lineno<=n.end_lineno for n in ast.walk(tree)):continue
        args=f.args.posonlyargs+f.args.args+f.args.kwonlyargs
        if f.args.vararg:args.append(f.args.vararg)
        if f.args.kwarg:args.append(f.args.kwarg)
        nodes=[n for n in body if isinstance(n,(ast.Name,ast.arg))]+args
        names={n.id if isinstance(n,ast.Name) else n.arg for n in nodes}
        local={sym.get_name() for sym in scopes[f.name,f.lineno].get_symbols() if sym.is_local() and not sym.is_imported()}
        local-=keywords
        for n in body:
            if isinstance(n,ast.Global):local-=set(n.names);names.update(n.names)
            if isinstance(n,ast.Nonlocal):names.update(n.names)
            if isinstance(n,ast.ExceptHandler):local.discard(n.name);names.add(n.name)
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)):local.discard(n.name);names.add(n.name)
            if isinstance(n,(ast.Import,ast.ImportFrom)):
                aliases={a.asname or a.name.split('.')[0] for a in n.names};local-=aliases;names|=aliases
        # A nonlocal at the function's own level isn't a local, and symtable excludes it.
        free=[c for c in string.ascii_letters if c not in names and c not in dir(builtins)]
        freq=collections.Counter(n.id if isinstance(n,ast.Name) else n.arg for n in nodes)
        mini={}
        for name in sorted(local,key=lambda k:(-(len(k)-1)*freq[k],k)):
            if len(name)>1 and free and freq[name]>0:mini[name]=free.pop(0)
        for n in nodes:
            name=n.id if isinstance(n,ast.Name) else n.arg
            if name in mini:
                changes[n.lineno-1].append((n.col_offset,n.col_offset+len(name),mini[name]))
        for n in body:
            if isinstance(n,ast.Nonlocal):
                for t in tokenize.generate_tokens(io.StringIO(lines[n.lineno-1].lstrip()).readline):
                    if t.type==tokenize.NAME and t.string in mini:
                        offset=len(lines[n.lineno-1])-len(lines[n.lineno-1].lstrip())
                        changes[n.lineno-1].append((offset+t.start[1],offset+t.end[1],mini[t.string]))
    for i,edits in changes.items():
        for a,b,r in sorted(edits,reverse=True):lines[i]=lines[i][:a]+r+lines[i][b:]
    return ''.join(lines)
s=shrink(shrink(s,False),True)
lines=s.splitlines(keepends=True)
# Join consecutive simple statements in the same suite, saving indentation
# without changing execution order or crossing block boundaries.
simple=(ast.Assign,ast.AugAssign,ast.AnnAssign,ast.Expr,ast.Return,ast.Raise,ast.Import,ast.ImportFrom,ast.Assert,ast.Pass,ast.Delete,ast.Global,ast.Nonlocal,ast.Break,ast.Continue)
joins=set()
for node in ast.walk(ast.parse(s)):
    for field in ('body','orelse','finalbody'):
        suite=getattr(node,field,None)
        if not isinstance(suite,list):continue
        for a,b in zip(suite,suite[1:]):
            if isinstance(a,simple) and isinstance(b,simple) and a.end_lineno==a.lineno and b.end_lineno==b.lineno and b.lineno==a.lineno+1 and len(lines[b.lineno-1])-len(lines[b.lineno-1].lstrip())==b.col_offset:
                joins.add(a.lineno-1)
for i in sorted(joins,reverse=True):
    lines[i]=lines[i].rstrip()+';'+lines[i+1].lstrip()
    del lines[i+1]
s='# Moleculas V0.4 (sources/)\n'+''.join(n+'='+v+'\n' for v,n in literals.items())+''.join(lines)
compile(s,'compact','exec')
(root/'pending/m5_moleculas_core2.py').write_text(s,encoding='utf-8')
print('Before',len(src),'after',len(s),'saving',len(src)-len(s))
