import os, math, tempfile
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import imageio.v2 as imageio

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024
ALLOWED = {"png", "jpg", "jpeg", "webp"}

def pixel_look(im, size=9):
    w,h=im.size
    sm=im.resize((max(1,w//size),max(1,h//size)),Image.Resampling.BILINEAR)
    out=sm.resize((w,h),Image.Resampling.NEAREST).convert("RGBA")
    grid=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(grid)
    for x in range(0,w,size): d.line((x,0,x,h),fill=(25,12,32,28))
    for y in range(0,h,size): d.line((0,y,w,y),fill=(25,12,32,28))
    return Image.alpha_composite(out,grid)

def heart(cx,cy,s):
    p=[]
    for i in range(80):
        t=2*math.pi*i/79
        x=16*math.sin(t)**3
        y=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        p.append((cx+x*s/18,cy-y*s/18))
    return p

def render_video(src_path,out_path):
    src=Image.open(src_path).convert("RGB"); W,H=480,854
    scale=max(W/src.width,H/src.height)
    src=src.resize((int(src.width*scale),int(src.height*scale)),Image.Resampling.LANCZOS)
    x=(src.width-W)//2; y=(src.height-H)//2
    base=pixel_look(src.crop((x,y,x+W,y+H)))
    fps,seconds=15,5
    writer=imageio.get_writer(out_path,fps=fps,codec="libx264",quality=7,macro_block_size=16,ffmpeg_params=["-pix_fmt","yuv420p"])
    try:
        for i in range(fps*seconds):
            t=i/(fps*seconds-1); zf=1+.055*(.5-.5*math.cos(math.pi*t))
            nw,nh=int(W*zf),int(H*zf); z=base.resize((nw,nh),Image.Resampling.LANCZOS)
            l=(nw-W)//2; top=(nh-H)//2; frame=z.crop((l,top,l+W,top+H))
            glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
            gd.ellipse((280,70,520,360),fill=(255,70,145,30))
            frame=Image.alpha_composite(frame,glow.filter(ImageFilter.GaussianBlur(30)))
            hs=Image.new("RGBA",(W,H),(0,0,0,0)); hd=ImageDraw.Draw(hs)
            for j in range(5):
                phase=(t+j/5)%1; hx=int(350+55*math.sin(j*2+t*2.5)); hy=int(100+phase*660)
                hd.polygon(heart(hx,hy,17),fill=(255,40,85,int(140*(.55+.45*math.sin(math.pi*phase)))))
            frame=Image.alpha_composite(frame,hs)
            writer.append_data(np.asarray(frame.convert("RGB")))
    finally: writer.close()

@app.route("/",methods=["GET","POST"])
def index():
    if request.method=="POST":
        f=request.files.get("photo")
        if not f or not f.filename:
            flash("Pehle photo select karo."); return redirect(url_for("index"))
        ext=f.filename.rsplit(".",1)[-1].lower() if "." in f.filename else ""
        if ext not in ALLOWED:
            flash("PNG, JPG, JPEG ya WEBP photo upload karo."); return redirect(url_for("index"))
        with tempfile.TemporaryDirectory() as td:
            inp=os.path.join(td,secure_filename("photo."+ext)); out=os.path.join(td,"animation.mp4")
            f.save(inp)
            try:
                render_video(inp,out)
                return send_file(out,as_attachment=True,download_name="3d_pixel_animation.mp4",mimetype="video/mp4")
            except Exception:
                app.logger.exception("Video render failed")
                flash("Video nahi ban payi. Doosri ya chhoti photo try karo."); return redirect(url_for("index"))
    return render_template("index.html")

@app.errorhandler(413)
def too_large(e):
    flash("Photo 12 MB se chhoti honi chahiye."); return redirect(url_for("index"))

if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
