import sys
from PIL import Image
n=int(sys.argv[2]);w,h=640,360;c=3;O=Image.new('RGB',(w*c,h*((n+c-1)//c)))
for k in range(n):
    a=Image.open(f'{sys.argv[1]}{k+1}.png').convert('RGB');W,H=a.size;s=W/1952*4
    O.paste(a.resize((w,h),Image.LANCZOS),(k%c*w,k//c*h))
O.save(sys.argv[1]+'f.png')
