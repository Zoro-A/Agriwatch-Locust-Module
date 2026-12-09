import sys, os, zipfile
src, out = sys.argv[1], sys.argv[2]
if os.path.exists(out): os.remove(out)
files=[]
for root,_,fs in os.walk(src):
    for f in fs:
        full=os.path.join(root,f); files.append((os.path.relpath(full,src).replace(os.sep,'/'),full))
files.sort(key=lambda t:(t[0]!='[Content_Types].xml',t[0]))
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for arc,full in files: z.write(full,arc)
