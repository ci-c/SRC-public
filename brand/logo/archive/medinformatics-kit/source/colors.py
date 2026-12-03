def h2rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lin(c): c=c/255; return c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
def lum(h): r,g,b=[lin(x) for x in h2rgb(h)]; return 0.2126*r+0.7152*g+0.0722*b
def cr(a,b):
    la,lb=lum(a),lum(b)
    if la<lb: la,lb=lb,la
    return (la+0.05)/(lb+0.05)
M={'deut':[[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
   'prot':[[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
   'trit':[[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]]}
def sim(h,k):
    v=[lin(x) for x in h2rgb(h)]; m=M[k]
    o=[max(0,min(1,sum(m[i][j]*v[j] for j in range(3)))) for i in range(3)]
    g=lambda c: 12.92*c if c<=0.0031308 else 1.055*c**(1/2.4)-0.055
    return '#%02X%02X%02X'%tuple(round(255*g(c)) for c in o)
if __name__=='__main__':
    for d in ('#E8431F','#E5401C','#E03E1A'):
        print(d,'white %.2f'%cr(d,'#FFFFFF'),'ink %.2f'%cr(d,'#0F1E36'),'tealink %.2f'%cr(d,'#0A3A3C'),'paper %.2f'%cr(d,'#F4F6FA'),
              'deut/white %.2f'%cr(sim(d,'deut'),'#FFFFFF'),'deut/ink %.2f'%cr(sim(d,'deut'),'#0F1E36'))
    for n,h in [('cobalt','#2F5BFF'),('cobalt-l','#7C9AFF'),('teal','#0E8A74'),('teal2','#12957F'),('teal-l','#4FD1B5'),
                ('ink','#0F1E36'),('tealink','#0A3A3C'),('slate','#556580'),('slate-d','#9AA9C2'),('tslate','#4B6A6B'),('tslate-d','#8FB5B1')]:
        print(n,h,'white %.2f'%cr(h,'#FFFFFF'),'ink %.2f'%cr(h,'#0F1E36'),'tealink %.2f'%cr(h,'#0A3A3C'),'paper %.2f'%cr(h,'#F4F6FA'),
              'deut/white %.2f'%cr(sim(h,'deut'),'#FFFFFF'))
