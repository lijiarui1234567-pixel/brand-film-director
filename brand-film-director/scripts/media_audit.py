"""Inspect local media and verify unchanged whole tracks or decoded ranges."""
import argparse, json, os, pathlib, subprocess, sys
import cv2
FFMPEG=os.environ.get('FFMPEG','ffmpeg')
FFPROBE=os.environ.get('FFPROBE','ffprobe')
def run(args):
    return subprocess.check_output(args,stderr=subprocess.STDOUT,text=True)
def video(path):
    r=json.loads(run([FFPROBE,'-v','error','-show_entries','stream=codec_name,codec_type,width,height,r_frame_rate,duration,nb_frames,pix_fmt:format=duration,size','-of','json',str(path)]))
    return r
def assets(folder):
    out=[]
    for path in sorted(pathlib.Path(folder).rglob('*')):
        if path.is_file() and path.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.tif','.tiff','.bmp'):
            im=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
            if im is None: out.append({'file':str(path.relative_to(folder)),'error':'unreadable'});continue
            h,w=im.shape[:2];out.append({'file':str(path.relative_to(folder)),'width':w,'height':h,'short_side_under_480':min(w,h)<480})
    return out
def hashes(path,stream,start=None,duration=None):
    args=[FFMPEG,'-v','error']
    if start is not None:args+=['-ss',str(start)]
    args+=['-i',str(path)]
    if duration is not None:args+=['-t',str(duration)]
    args+=['-map','0:'+('v:0' if stream=='video' else 'a:0')]
    if start is None and duration is None:args+=['-c','copy','-f','hash','-']
    elif stream=='video':args+=['-an','-c:v','rawvideo','-pix_fmt','rgb24','-f','framemd5','-']
    else:args+=['-vn','-c:a','pcm_s16le','-ac','2','-ar','48000','-f','hash','-']
    data=run(args)
    if 'framemd5' in args:return [line.split(',')[-1].strip() for line in data.splitlines() if line and not line.startswith('#')]
    return data.strip()
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    for command in ('assets','video'):
        q=sub.add_parser(command);q.add_argument('path',type=pathlib.Path)
    q=sub.add_parser('compare');q.add_argument('a');q.add_argument('b');q.add_argument('--stream',choices=['video','audio'],default='video');q.add_argument('--start-a',type=float);q.add_argument('--start-b',type=float);q.add_argument('--duration',type=float)
    a=p.parse_args()
    if a.cmd=='assets':res=assets(a.path)
    elif a.cmd=='video':res=video(a.path)
    else:
        if (a.start_a is not None or a.start_b is not None or a.duration is not None) and (a.duration is None or a.duration<=0):p.error('range comparisons require positive --duration')
        h1=hashes(a.a,a.stream,a.start_a,a.duration);h2=hashes(a.b,a.stream,a.start_b,a.duration)
        res={'unchanged':h1==h2 and bool(h1),'stream':a.stream,'comparison':'decoded range' if a.duration else 'encoded full stream','frames_a':len(h1) if isinstance(h1,list) else None,'frames_b':len(h2) if isinstance(h2,list) else None}
    print(json.dumps(res,ensure_ascii=False,indent=2))
    if a.cmd=='compare' and not res['unchanged']:sys.exit(2)
if __name__=='__main__':main()
