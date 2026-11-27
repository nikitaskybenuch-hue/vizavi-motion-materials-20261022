import sys, glob
from PIL import Image
S="/tmp/claude-0/-home-user-vizavi-motion-materials-20261022/f03a555a-7eb4-5e13-b8f4-f121f63cadca/scratchpad/st/"
pat=sys.argv[1]; out=sys.argv[2]
fs=sorted(glob.glob(S+pat))
ims=[Image.open(f) for f in fs]
w,h=ims[0].size
sh=Image.new("RGB",(w*len(ims),h))
for i,im in enumerate(ims): sh.paste(im,(i*w,0))
sh.save(S+out); print(len(ims), sh.size)
