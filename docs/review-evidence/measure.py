import re,json,subprocess,statistics,sys
data=[]
def ms(x):
 v,unit=re.match(r'([0-9.]+)(.*)',x).groups()
 return float(v)*{'s':1000,'ms':1,'µs':0.001,'ns':0.000001}[unit]
for i in range(6):
 for side in (['before','after'] if i%2==0 else ['after','before']):
  p=subprocess.run(['/usr/bin/time','-l','../'+side+'-bin','temporary_perf','--ignored','--test-threads=1','--nocapture'],stderr=subprocess.STDOUT,stdout=subprocess.PIPE,text=True,check=True)
  out=p.stdout
  print(i,side,out[:250],flush=True)
  w=[ms(x) for x in re.findall(r'WRITE ([^,]+)',out)][1:]
  a=[ms(x) for x in re.findall(r'SNAPSHOT (\S+)',out)][1:]
  b=[ms(x) for x in re.findall(r'PARSE (\S+)',out)][1:]
  assert len(w)==len(a)==len(b)==3
  rss=int(re.search(r'(\d+)\s+maximum resident set size',out)[1])/1048576
  cpu=float(re.search(r'([.\d]+) user',out)[1])+float(re.search(r'([.\d]+) sys',out)[1])
  data.append(dict(side=side,run=i,write=w,snapshot=a,parse=b,rss=rss,cpu=cpu))
  json.dump(data,open('../bench-results.json','w'))
