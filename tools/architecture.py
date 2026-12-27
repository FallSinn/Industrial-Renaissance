"""Role-specific steelwork, sight glasses and process equipment. Coordinates measured from floor."""
from collections import Counter
def refit(l,m):
 i,w,h,d=[l[k] for k in ('id','width','height','depth')]
 a,b=w//2,d//2
 l.update(previous=l['shape'],previousMin=l['casings']//2)
 grid={(x,h-1-y,z):c for z,layer in enumerate(l['shape']) for y,row in enumerate(layer) for x,c in enumerate(row) if c!='-'}
 def put(x,y,z,c='F'):
  assert 0<=x<w and 0<=y<h and 0<=z<d
  grid[x,y,z]=c
 def upright(x,z,top):
  for y in range(top+1):put(x,y,z,'S' if y==0 else 'B')
 def beam(x,y,z,end):
  for u in range(x,end+1):put(u,y,z,'B')
 def clear():
  for p in list(grid):
   if p[1]>0 and p[2]>0:del grid[p]
 def gantry(z,top):
  for x in (0,w-1):upright(x,z,top)
  beam(0,top,z,w-1)
 def barrel(x,z,r,height,foot):
  for y in range(foot,height):
   for u in range(-r,r+1):
    for v in range(-r,r+1):
     if u*u+v*v>r*r+1:continue
     rim=max(abs(u),abs(v))==r
     c='F' if rim else 'C' if not u and not v else 'L'
     if y==foot:c='S' if rim else 'C'
     elif rim and y==height-1:c='L'
     elif v==-r and u==0:c='G'
     put(x+u,y,z+v,c)
  for u in (-r,r):
   for y in range(foot):put(x+u,y,z,'B' if y else 'S')
 # Tanks on trestles with a level strip. Optional banks stay above the central axis.
 if i in (1,2,5,8,37,39,49,58,60,83,98):
  clear();r=min(a,b,(d-2)//2)
  barrel(a,b,r,h,2 if h>=7 else 1)
  for x in (0,w-1):
   for z in range(1,b+1):put(x,1,z,'F')
  for y in range(1,h-1):put(0,y,b,'B')
  beam(0,h-2,b,a-1)
  if i==49:gantry(d-1,h-1)
 # Open settling basins and a high overflow weir.
 elif i in (4,13,15,17,18,19,27,30,47,50,75,85):
  clear()
  for z in range(1,d):
   for x in range(w):
    edge=x in (0,w-1) or z in (1,d-1)
    put(x,1,z,'F' if edge else 'C' if x==a else 'L')
    if edge:put(x,2,z,'G' if z%2==0 and x in (0,w-1) else 'F')
   if z==b or z==d-2:
    for x in range(1,w-1):put(x,2,z,'L')
  gantry(d-2,h-1)
  for y in range(2,h-1):put(a,y,d-2,'C')
  for z in range(1,d-1):put(0,3,z,'B' if z!=b else 'S')
 # Derrick structure with an exposed central string.
 elif i in (11,26,51,52,77):
  clear()
  for z in range(1,d):
   for x in range(w):put(x,1,z,'F' if x in (0,w-1) or z in (1,d-1) else 'L')
  for z in (b-1,b+1):
   for x in (a-1,a+1):upright(x,z,h-1)
   beam(a-1,h-1,z,a+1)
  for y in range(1,h):put(a,y,b,'C')
  for z in (b-1,b+1):put(a,h-2,z,'L')
  for y in range(2,min(h-1,5)):put(0,y,d-2,'C')
 # Staggered fractionation columns, a transfer bridge and lower return header.
 elif i in (29,31,32,33,53,54,55,56,57,59,62,65,66,67,76,78,79,84,86,87):
  clear()
  barrel(1,2,1,h,1)
  barrel(w-2,d-2,1,h-2,1)
  beam(1,h-3,2,w-2)
  for z in range(2,d-1):put(w-2,h-3,z,'B')
  for z in range(1,d):put(a,1,z,'F')
  if w>=7 and d>=7:barrel(1,d-2,1,4,1)
 # Rail lines: open side bays, overhead crane and a pair of independent press heads.
 elif i in (10,41,43,44,45,72,73,74,93,94,96,100,101):
  clear()
  for z in range(1,d):
   for x in (a-1,a,a+1):put(x,1,z,'C' if x==a else 'F')
   for x in (a-1,a+1):put(x,2,z,'L')
   put(a,h-1,z,'B')
  for z in sorted({1,b,d-2}):
   gantry(z,h-1)
   for y in range(h//2,h-1):put(a,y,z,'C')
  for z in range(1,b+1):put(w-1,1,z)
 # Arc kilns use ribs passing over a central hearth. Rear flues remain open at the sides.
 heated=i in (9,20,21,28,31,39,40,42,53,54,55,58,60,68,69,70,71,76,78,79,80,81,82,83,91,92,95)
 if heated:
  for z in sorted({b,max(1,d-2)}):
   for x in range(1,w-1):
    put(x,1,z,'H')
    if (x,0,z) not in grid:put(x,0,z,'S')
   for x in (0,w-1):put(x,1,z)
 # Keep windows out of dry crushers, kilns and presses.
 windows=m['mode'] in ('chemical','settling','filter','cooling','pressure','vacuum','atmosphere') or i in (1,2,5,65,66,67)
 for (x,y,z),c in list(grid.items()):
  if c=='F' and y==0 and x in (0,w-1) and z%2==0:put(x,y,z,'S')
  if c=='F' and x in (0,w-1) and y>=2 and z>0:put(x,y,z,'B')
  if windows and c=='L' and y>=2 and x in (1,w-2) and z%2:put(x,y,z,'G')
 # Open service cutouts beneath unoccupied bays.
 if i in (4,11,26,29,31,47,51,52,53,54,65,73,76,77,79,87,94,100,101):
  for z in range(2,d-2):
   for x in (0,1):
    if (x,1,z) not in grid and x!=a:grid.pop((x,0,z),None)
 front=a if l['expandable'] or i%3==0 else (1 if i%3==1 else w-2)
 put(a,1,0);put(front,1,0,'~')
 l.update(front=front)
 # Structural continuity: join suspended islands to a footing with a vertical stanchion.
 while True:
  reached=set();q=[(front,1,0)]
  while q:
   x,y,z=p=q.pop()
   if p in reached or p not in grid:continue
   reached.add(p)
   q.extend(((x-1,y,z),(x+1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z-1),(x,y,z+1)))
  if len(reached)==len(grid):break
  x,y,z=min(set(grid)-reached,key=lambda p:(p[1],p[2],p[0]))
  for v in range(y):put(x,v,z,'B' if v else 'S')
  for u in range(min(x,a),max(x,a)+1):grid.setdefault((u,0,z),'S')
 if 'B' not in grid.values():upright(0,d-1,2)
 for code in 'CL':
  if code not in grid.values():put(1 if code=='C' else w-2,1,d-1,code)
 for x in range(w):
  if sum(v=='F' for v in grid.values())>=18:break
  grid.setdefault((x,1,d-1),'F')
 counts=Counter(grid.values())
 assert counts['F']>=14 and counts['C'] and counts['L'] and counts['~']==1,(i,counts)
 l['shape']=[[''.join(grid.get((x,y,z),'-') for x in range(w))for y in reversed(range(h))] for z in range(d)]
 l.update(casings=counts['F'],cores=counts['C'],linings=counts['L'],frames=counts['B'],glass=counts['G'],coils=counts['H'],gt=counts['S'])

