def installed_menu():
    import core_payload as c
    import esp32,json
    while True:
        apps=c.all_apps()
        groups=[[] for _ in c.CAT_GROUPS]
        for n,l in apps: groups[c.installed_group(n,l)].append((n,l))
        k=c.choose('APLICACIONES INSTALADAS',['Todas (%d)'%len(apps)]+[g+' (%d)'%len(groups[i]) for i,g in enumerate(c.CAT_GROUPS)]+['Buscar'])
        if k is None: return
        if k==7:
            q=c.keyboard('Buscar aplicacion',False)
            if not q: continue
            rows=[a for a in apps if q.lower() in a[0].lower()]
        else: rows=apps if k==0 else groups[k-1]
        j=c.choose('INSTALADAS',[('[L] ' if l else '[C] ')+n for n,l in rows])
        if j is None: continue
        n,l=rows[j]
        j=c.choose(n,['Ejecutar / gestionar','Cambiar categoria'])
        if j==0: c.gestionar_app(n,l)
        elif j==1:
            g=c.choose('CATEGORIA',list(c.CAT_GROUPS))
            if g is None: continue
            try:
                nv=esp32.NVS('cat_ui')
                try: nv.get_i32('ready')
                except OSError: d={}
                else:
                    b=bytearray(8192); z=nv.get_blob('prefs',b)
                    d=json.loads(bytes(b[:z]).decode())
                key='local:'+n if l else n
                d[key]=[g,d.get(key,[g,0])[1]]
                b=json.dumps(d).encode()
                if len(b)>8192: raise ValueError('Limite preferencias')
                nv.set_blob('prefs',b); nv.set_i32('ready',1); nv.commit()
            except Exception as e: c.choose('Error guardado',[repr(e)[:43]])
