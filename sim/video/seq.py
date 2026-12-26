import sys; from PIL import Image; O,out=sys.argv[1:3]
down=list(range(72,85)); press=down+[84]*3+down[-2::-1]+[71]*4
seq=[0]*10+list(range(1,72))+[71]*10+press*3+[71]*8+list(range(69,0,-2))
open(f'{O}/../list.txt','w').write(''.join(f"file '{O}/f{i:03d}.png'\nduration 0.04\n" for i in seq))
F=[];D=[]                                        # merge repeats and use 12.5 frames per second for the README version
for i in seq[::2]:
    if F and F[-1]==i: D[-1]+=80
    else: F.append(i); D.append(80)
im=[Image.open(f'{O}/f{i:03d}.png').convert('RGB') for i in F]
im[0].save(out,save_all=True,append_images=im[1:],duration=D,loop=0,quality=80,method=4); print(len(seq)/25,'s',len(F),'frames in webp')
