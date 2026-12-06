#!/usr/bin/env python3
"""Render sequential marker or box annotations from a verified coordinate manifest."""
import argparse
import json
from pathlib import Path
import sys
def render(source,manifest,output,font_path=None):
    from PIL import Image, ImageDraw, ImageFont
    if source.resolve()==output.resolve(): raise ValueError("output must not overwrite source")
    marks=manifest["markers"]
    try:
        with Image.open(source) as raw:
            image=raw.convert("RGB")
    except Image.DecompressionBombError as exc:
        raise ValueError("image exceeds decompression limit") from exc
    w,h=image.size; draw=ImageDraw.Draw(image)
    size=max(12,min(64,round(min(w,h)*.025)))
    candidates = [str(font_path)] if font_path is not None else [
        "DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
        "DejaVuSans.ttf"]
    for candidate in candidates:
        try:
            font = ImageFont.truetype(candidate, size)
            break
        except OSError:
            continue
    else:
        raise ValueError("cannot load TrueType font; supply --font")
    coords=set()
    for i,mark in enumerate(marks,1):
        if "id" in mark and (type(mark["id"]) is not int or mark["id"]!=i): raise ValueError("nonsequential marker ID")
        x,y=mark["x"],mark["y"]
        if type(x) is not int or type(y) is not int or not (0<=x<w and 0<=y<h) or (x,y) in coords: raise ValueError("invalid or repeated coordinates")
        coords.add((x,y))
        if "box" in mark:
            a,b,c,d=mark["box"]
            if not all(type(v) is int for v in (a,b,c,d)) or not(0<=a<c<=w and 0<=b<d<=h and a<=x<c and b<=y<d): raise ValueError("invalid bounding box")
            draw.rectangle((a,b,c-1,d-1),outline="red",width=max(2,size//8))
        text=str(i); box=draw.textbbox((0,0),text,font=font); tw,th=box[2]-box[0],box[3]-box[1]
        pad=4; left=max(0,min(x-tw//2,w-tw-2*pad));top=max(0,min(y-th//2,h-th-2*pad))
        draw.rectangle((left,top,left+tw+2*pad,top+th+2*pad),fill="black",outline="white")
        draw.text((left+pad-box[0],top+pad-box[1]),text,font=font,fill="white")
    image.save(output)
    return {"total":len(marks),"max_id":len(marks),"verified_sequential":True,"truetype_loaded":True,"object_identity_verified":False}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=Path);p.add_argument("manifest",type=Path);p.add_argument("output",type=Path);p.add_argument("--font",type=Path);a=p.parse_args()
    try: print(json.dumps(render(a.source,json.loads(a.manifest.read_text(encoding="utf-8")),a.output,a.font),sort_keys=True));return 0
    except ImportError: print("BLOCKED: install Pillow",file=sys.stderr);return 2
    except (ValueError,KeyError,TypeError,OSError) as exc: print("INVALID: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__": sys.exit(main())
