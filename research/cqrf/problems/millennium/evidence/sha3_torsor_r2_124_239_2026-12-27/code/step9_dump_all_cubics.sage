load('code/gen_cvec.sage')
import json
rows=[]
for ex in allex:
    rows.append({"class":[int(x) for x in ex],"c":[int(x) for x in cvec(ex)]})
json.dump(rows,open('out/all_243_cubics.json','w'))
print(len(rows))
