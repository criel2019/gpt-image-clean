"""GPT Image Clean: structure-aligned surface cleanup (numba-parallel).

Why: GPT blotches look like stains because tone variation is NOT aligned with
any structure (plank seams, panel lines). The filter reorganises it along structure:
 1. edge-aware denoise (grain off, seams kept)                     --range
 2. smooth ALONG the local structure direction (streamline averaging at 1/2
    scale), stopping at object boundaries -> plank-aligned tones   --length
 3. restore thin structure lines (seams) from the original, averaged along
    the structure direction so lines survive and grain cancels     --lines
Speed: per-pixel kernels are compiled with numba and run on CPU cores.
The first run includes compilation; elapsed time depends on image and machine.
usage: python gpt_image_clean.py in.png [more.png ...] out_or_dir
requires: opencv-contrib-python, numpy, numba
"""
import argparse, os, sys, time
import cv2
import numpy as np
try:
    from numba import njit, prange
except ImportError:
    sys.exit('numba is required:  pip install numba')
if not hasattr(cv2, 'ximgproc'):
    sys.exit('cv2.ximgproc is required: install opencv-contrib-python')
X = cv2.ximgproc

@njit(inline='always')
def _refl(i, n):
    if i < 0: i = -i - 1
    if i >= n: i = 2 * n - i - 1
    if i < 0: i = 0
    if i >= n: i = n - 1
    return i

@njit(inline='always')
def _bil(a, y, x, c):
    h, w = a.shape[0], a.shape[1]
    x0 = int(np.floor(x)); y0 = int(np.floor(y)); fx = x - x0; fy = y - y0
    xa = _refl(x0, w); xb = _refl(x0 + 1, w); ya = _refl(y0, h); yb = _refl(y0 + 1, h)
    return (a[ya, xa, c] * (1 - fx) + a[ya, xb, c] * fx) * (1 - fy) + (a[yb, xa, c] * (1 - fx) + a[yb, xb, c] * fx) * fy

@njit(inline='always')
def _bil2(a, y, x):
    h, w = a.shape[0], a.shape[1]
    x0 = int(np.floor(x)); y0 = int(np.floor(y)); fx = x - x0; fy = y - y0
    xa = _refl(x0, w); xb = _refl(x0 + 1, w); ya = _refl(y0, h); yb = _refl(y0 + 1, h)
    return (a[ya, xa] * (1 - fx) + a[ya, xb] * fx) * (1 - fy) + (a[yb, xa] * (1 - fx) + a[yb, xb] * fx) * fy

@njit(parallel=True, fastmath=True, cache=True)
def trace_paths(tx, ty, K):
    """streamline positions for every pixel, both directions: (2,K,h,w) y and x"""
    h, w = tx.shape
    PY = np.empty((2, K, h, w), np.float32); PX = np.empty((2, K, h, w), np.float32)
    for y in prange(h):
        for x in range(w):
            for si in range(2):
                sg = 1.0 if si == 0 else -1.0
                px = np.float32(x); py = np.float32(y); dx = tx[y, x]; dy = ty[y, x]
                for k in range(K):
                    ntx = _bil2(tx, py, px); nty = _bil2(ty, py, px)
                    if ntx * dx + nty * dy < 0: ntx = -ntx; nty = -nty
                    dx = ntx; dy = nty
                    px += sg * dx; py += sg * dy
                    PY[si, k, y, x] = py; PX[si, k, y, x] = px
    return PY, PX

@njit(parallel=True, fastmath=True, cache=True)
def streak_pass(cur, PY, PX, inv2sr2, kw):
    h, w, C = cur.shape; K = PY.shape[1]
    out = np.empty_like(cur)
    for y in prange(h):
        for x in range(w):
            c0 = cur[y, x, 0]; c1 = cur[y, x, 1]; c2 = cur[y, x, 2]
            a0 = c0; a1 = c1; a2 = c2; ws = 1.0
            for si in range(2):
                for k in range(K):
                    py = PY[si, k, y, x]; px = PX[si, k, y, x]
                    s0 = _bil(cur, py, px, 0); s1 = _bil(cur, py, px, 1); s2 = _bil(cur, py, px, 2)
                    d2 = (s0 - c0) ** 2 + (s1 - c1) ** 2 + (s2 - c2) ** 2
                    wr = np.exp(-d2 * inv2sr2)
                    if wr <= 0.05: break          # object boundary: stop this direction
                    g = wr * kw[k]
                    a0 += s0 * g; a1 += s1 * g; a2 += s2 * g; ws += g
            out[y, x, 0] = a0 / ws; out[y, x, 1] = a1 / ws; out[y, x, 2] = a2 / ws
    return out

@njit(parallel=True, fastmath=True, cache=True)
def line_avg(fine, tx, ty, K):
    h, w = fine.shape
    out = np.empty_like(fine)
    for y in prange(h):
        for x in range(w):
            a = fine[y, x]; n = 1
            dx = tx[y, x]; dy = ty[y, x]
            for k in range(1, K + 1):
                a += _bil2(fine, y + k * dy, x + k * dx) + _bil2(fine, y - k * dy, x - k * dx); n += 2
            out[y, x] = a / n
    return out


def clean(img,length=22,rho=6,sr=6,iters=2,range1=20,scale=2,lines=1.0):
    t0=time.perf_counter()
    h,w=img.shape[:2]; s=max(h,w)/1000
    base=X.dtFilter(img,img,15*s,range1,mode=X.DTF_RF,numIters=3)
    labF=cv2.cvtColor(base,cv2.COLOR_BGR2LAB).astype(np.float32)
    sw,sh=w//scale,h//scale; labS=cv2.resize(labF,(sw,sh),interpolation=cv2.INTER_AREA); ss=s/scale
    L=cv2.GaussianBlur(labS[...,0],(0,0),max(0.6,ss)); gx=cv2.Sobel(L,cv2.CV_32F,1,0); gy=cv2.Sobel(L,cv2.CV_32F,0,1); r=rho*ss
    Jxx=cv2.GaussianBlur(gx*gx,(0,0),r); Jyy=cv2.GaussianBlur(gy*gy,(0,0),r); Jxy=cv2.GaussianBlur(gx*gy,(0,0),r)
    th=0.5*np.arctan2(2*Jxy,Jxx-Jyy); tx=np.ascontiguousarray(-np.sin(th),np.float32); ty=np.ascontiguousarray(np.cos(th),np.float32)
    K=max(3,int(length*ss)); kw=np.exp(-((np.arange(1,K+1))/(K*0.7))**2).astype(np.float32)
    PY,PX=trace_paths(tx,ty,K)
    cur=np.ascontiguousarray(labS)
    for _ in range(iters): cur=streak_pass(cur,PY,PX,np.float32(1/(2*sr*sr)),kw)
    out=labF+cv2.resize(cur-labS,(w,h),interpolation=cv2.INTER_LINEAR)
    if lines>0:
        L0=cv2.cvtColor(img,cv2.COLOR_BGR2LAB).astype(np.float32)[...,0]
        fine=np.ascontiguousarray(L0-labF[...,0])
        out[...,0]+=lines*line_avg(fine,np.ascontiguousarray(cv2.resize(tx,(w,h))),np.ascontiguousarray(cv2.resize(ty,(w,h))),max(2,int(4*s)))
    res=cv2.cvtColor(np.clip(out+0.5,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
    return res,time.perf_counter()-t0


def process(src_path, dst_path, a):
    if os.path.abspath(src_path) == os.path.abspath(dst_path):
        raise ValueError('input and output must be different files')
    src = cv2.imread(src_path, cv2.IMREAD_UNCHANGED)
    if src is None:
        raise ValueError(f'cannot read input image: {src_path}')
    if src.dtype != np.uint8:
        raise ValueError(f'only 8-bit images are supported: {src_path}')
    if min(src.shape[:2]) < 2:
        raise ValueError('image dimensions must be at least 2x2')
    if src.ndim == 2: src = cv2.cvtColor(src, cv2.COLOR_GRAY2BGR)
    if src.shape[2] not in (3, 4):
        raise ValueError(f'unsupported number of channels: {src.shape[2]}')
    alpha = src[..., 3] if src.shape[2] == 4 else None
    out, t = clean(np.ascontiguousarray(src[..., :3]), length=a.length, range1=a.range, lines=a.lines)
    if alpha is not None: out = np.dstack([out, alpha])
    if not cv2.imwrite(dst_path, out):
        raise OSError(f'cannot write output image: {dst_path}')
    print(f'{os.path.basename(src_path)} -> {dst_path}  {t:.2f}s')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+', help='in.png out.png  |  in1.png in2.png ... out_dir')
    ap.add_argument('--length', type=float, default=22, help='streak length along structure (px at 1000px width)')
    ap.add_argument('--range', type=float, default=20, help='step-1 denoise colour range')
    ap.add_argument('--lines', type=float, default=1.0, help='seam/line restoration strength')
    a = ap.parse_args()
    *ins, dst = a.paths
    if not ins: ap.error('need input and output')
    if len(ins) == 1 and not os.path.isdir(dst):
        process(ins[0], dst, a)
    else:
        os.makedirs(dst, exist_ok=True)
        for p in ins:
            process(p, os.path.join(dst, os.path.splitext(os.path.basename(p))[0] + '_clean.png'), a)
