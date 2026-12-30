import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
import os;S=os.path.join(os.environ['LAVORO'],'ren','')
L=lambda n:1-np.asarray(Image.open(S+n+'.png').convert('L'),float)/255
bl=lambda a,r:np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),float)/255
for side in 'FB':
    cu=L(side+'.Cu');mk=L(side+'.Mask');sk=L('F.SilkS')*(1-mk) if side=='F' else np.zeros_like(cu)
    c=np.empty(cu.shape+(3,))
    for i,(lo,hi,pad,fr,si) in enumerate([(4,9,196,150,236),(52,84,197,128,237),(28,44,200,72,230)]):
        v=lo*(1-cu)+hi*cu; v=v*(1-mk)+(pad*(cu>.5)+fr*(cu<=.5))*mk; c[...,i]=v*(1-sk)+si*sk
    Image.fromarray(c.astype('uint8')).save(S+side+'_col.png')
    me=mk*(cu>.5); ro=.27*(1-mk)*(1-sk)+.62*sk+(.24*(cu>.5)+.7*(cu<=.5))*mk
    Image.fromarray((np.dstack([me,ro,np.zeros_like(me)])*255).astype('uint8')).save(S+side+'_mr.png')
    h=.55*bl(cu,2)*(1-.45*bl(mk,2))+.25*bl(sk,1.2)
    Image.fromarray((h*255).astype('uint8')).save(S+side+'_h.png')
# guaina dei condensatori: striscia del negativo e valore
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for n,t,u in(('cap100','100µF','50V'),('cap220','220µF','16V')):
    im=Image.new('RGB',(2048,900),(16,24,52));d=ImageDraw.Draw(im);d.rectangle((0,0,330,900),fill=(176,182,190))
    f=ImageFont.truetype(F,150);g=ImageFont.truetype(F,70)
    for y in(90,390,690): d.rectangle((110,y+40,220,y+75),fill=(16,24,52))
    for x in(560,1330): d.text((x,190),t,font=f,fill=(205,210,218));d.text((x,370),u,font=f,fill=(205,210,218));d.text((x,580),'105°C',font=g,fill=(205,210,218))
    im.save(S+n+'.png')
