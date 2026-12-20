"""Generate original animated mock footage. No downloads, no family photos."""
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory

def render(scene, t):
    sky = ['#10243c','#68406a','#193944','#953e49','#174965'][scene]
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540"><rect width="960" height="540" fill="{sky}"/>'
    def c(x,y,r,col):
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>'
    for i in range(65):
        s += c((i*137)%960,(i*47+t*2)%540,2+i%4,'#f0e7d5')
    s += '<path fill="#e3f5f3" d="M0 420 Q360 320 960 430 V540 H0Z"/>'
    if scene == 1:
        for x in [315,645]:
            for y,r in [(340,106),(198,78)]:
                s += c(x,y,r,'white')
            for dx in [-24,24]:
                s += c(x+dx,185,7,'#112233')
            s += c(x,214,11,'orange')
    elif scene == 3:
        y = 216+abs(18-t)*2
        s += f'<g transform="translate(480 {y})"><path fill="#ffbb55" d="M-115 10L-105 -127L-38 -73H38L105 -127L115 10Z"/>'
        s += c(0,0,113,'#ffbb55')
        for x in [-45,45]:
            s += c(x,-8,13,'#1c2036')+c(x+4,-12,4,'white')+c(x/2,29,24,'#fff1d8')
        s += c(0,16,10,'#672c45')+'</g>'
    else:
        x = [230,0,700,0,480][scene]
        s += f'<path fill="#33bf96" d="M{x} 52l-160 335h320Z"/>'
        for i in range(9):
            s += c(x+(i%3-1)*i*11,155+i*25,12,'#ffdc70' if (t//6+i)%2 else '#ff7755')
    if scene != 1:
        s += '<rect x="330" y="293" width="300" height="164" rx="10" fill="#d83f53"/><rect x="451" y="293" width="58" height="164" fill="#ffdf80"/>'
    return s+'</svg>'

def make(out):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        for i in range(180):
            Path(tmp,f'{i:03}.svg').write_text(render(i//36,i%36))
        for name, filters in [('phone','scale=480:270'),('ref',"select='not(between(n,36,71)+between(n,108,143))',setpts=N/12/TB")]:
            sp.run(['ffmpeg','-v','error','-n','-framerate','12','-i',tmp+'/%03d.svg','-vf',filters,'-pix_fmt','yuv420p','-c:v','libx264','-crf','28' if name=='phone' else '17',out/(name+'.mp4')],check=True)

if __name__=='__main__':
    import sys
    make(Path(sys.argv[1]))
