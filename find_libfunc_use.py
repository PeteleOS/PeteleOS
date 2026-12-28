import os, subprocess
files=subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.splitlines()
# functions defined in sys/src/cmd/auth/lib files
libdir='sys/src/cmd/auth/lib'
funcs=set()
for f in files:
    if not f.startswith(libdir): continue
    try: t=open(f,errors='ignore').read()
    except: continue
    # very rough: look for lines like "char* name(" or "void name("
    import re
    for m in re.finditer(r'^(?:char|void|int)\s+(\w+)\(', t, re.M):
        funcs.add(m.group(1))
# now search factotum and other kept files for calls to these funcs
for f in files:
    if not (f.startswith('sys/src/cmd/auth/factotum') or f.startswith('sys/src/cmd/auth/mkfile')): continue
    try: t=open(f,errors='ignore').read()
    except: continue
    for fn in funcs:
        if fn+'(' in t:
            print(f, fn)
