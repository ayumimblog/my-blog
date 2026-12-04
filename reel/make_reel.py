"""スライド型リールを作る。python3 reel/make_reel.py 出力フォルダ"""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; BAND_TOP=960; BAND_PAD=90; SAFE_L,SAFE_R=135,945; TEXT_TOP,TEXT_BOTTOM=1000,1400
FONT="/System/Library/Fonts/ヒラギノ丸ゴ ProN W4.ttc"
BG=(250,244,232); INK=(70,50,35); ACCENT=(200,110,40)
COVER="static/images/onajifuku-danshi-fukuerabi.png"
SLIDES=[  # (小さい見出し, 本文)
 ("", "同じ服しか\n着ない小学生男子、\nいませんか？"),
 ("小6長男", "お気に入り2セットを\n1年以上\n着回していました"),
 ("理由を聞いたら", "ベージュの短パンは\n「上に何を着ても\n合うから」"),
 ("わかったこと", "頑固じゃなくて\n基準に合う服が\nほかになかっただけ"),
 ("", "選び方の3つのコツは\nプロフィールの\nブログへ"),
]
SEC=2.9
def frame(head, body):
    pic=Image.open(COVER).convert("RGB")
    # 背景：同じ絵を全面に敷いてぼかし、薄くする（下の余白対策・2026-11-23 ごま/あゆみ承認）
    s=max(W/pic.width,H/pic.height); bg=pic.resize((int(pic.width*s)+1,int(pic.height*s)+1))
    l=(bg.width-W)//2; bg=bg.crop((l,0,l+W,H)).filter(ImageFilter.GaussianBlur(28))
    im=Image.blend(bg,Image.new("RGB",(W,H),BG),0.55)
    # 前面：絵を拡大して上から約1000pxまで（左右を少し切る。右の人物は残す）
    PH=TEXT_TOP-30; pw=int(pic.width*PH/pic.height); fg=pic.resize((pw,PH))
    cut=pw-W; l=int(cut*0.7); im.paste(fg.crop((l,0,l+W,PH)),(0,0))
    # 文字を透明な層に描き、文字の下端を測る
    txt=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(txt); y=TEXT_TOP
    if head:
        f=ImageFont.truetype(FONT,46); tw=d.textlength(head,font=f)
        d.text(((W-tw)/2,y),head,font=f,fill=ACCENT+(255,)); y+=80
    size=72
    while True:
        f=ImageFont.truetype(FONT,size); lines=body.split("\n")
        if max(d.textlength(l,font=f) for l in lines)<=SAFE_R-SAFE_L and y+len(lines)*size*1.4<=TEXT_BOTTOM: break
        size-=2
    for l in lines:
        tw=d.textlength(l,font=f); d.text(((W-tw)/2,y),l,font=f,fill=INK+(255,)); y+=int(size*1.4)
    text_bottom=txt.getbbox()[3]
    # 帯：上端960で全枚そろえ、下端は文字の下端＋約90px（2026-11-23 ごま/あゆみ決定）
    band=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(band).rounded_rectangle((95,BAND_TOP,W-95,text_bottom+BAND_PAD),radius=40,fill=BG+(235,))
    im=Image.alpha_composite(Image.alpha_composite(im.convert("RGBA"),band),txt).convert("RGB")
    print(f"  {body.splitlines()[0]}: 文字の下端{text_bottom} 帯{BAND_TOP}〜{text_bottom+BAND_PAD}")
    return im
# 使い方: python3 reel/make_reel.py 出力フォルダ [設定.json]
# 設定.json: {"cover": "static/images/xxx.png", "sec": 2.9, "slides": [["見出し","本文\n改行"], ...]}
if len(sys.argv)>2:
    import json; cfg=json.load(open(sys.argv[2]))
    COVER=cfg["cover"]; SLIDES=[tuple(x) for x in cfg["slides"]]; SEC=cfg.get("sec",SEC)
out=sys.argv[1]; os.makedirs(out,exist_ok=True); tmp=os.path.join(out,"_frames"); os.makedirs(tmp,exist_ok=True)
for i,(h,b) in enumerate(SLIDES): frame(h,b).save(f"{tmp}/{i}.png")
frame(*SLIDES[0]).save(f"{out}/cover.jpg",quality=92)
n=len(SLIDES); fd=0.4; inputs=[]
for i in range(n): inputs+=["-loop","1","-t",str(SEC+fd),"-i",f"{tmp}/{i}.png"]
flt="";prev="[0:v]";off=0
for i in range(1,n):
    off+=SEC; o=f"[v{i}]"; flt+=f"{prev}[{i}:v]xfade=transition=fade:duration={fd}:offset={off}{o};"; prev=o
flt=flt.rstrip(";")
subprocess.run(["ffmpeg","-y","-loglevel","error",*inputs,"-filter_complex",flt,"-map",prev,"-r","30","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",f"{out}/reel.mp4"],check=True)
for f in os.listdir(tmp): os.remove(os.path.join(tmp,f))
os.rmdir(tmp)
