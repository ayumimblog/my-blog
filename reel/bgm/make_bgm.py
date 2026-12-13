# 自作の穏やかなBGM（著作権の心配なし）。使い方: python3 make_bgm.py 出力.wav 秒数
import sys, wave, numpy as np
out, dur = sys.argv[1], float(sys.argv[2])
sr = 44100; n = int(sr*dur); t = np.arange(n)/sr
bpm = 72; beat = 60/bpm
f = lambda m: 440*2**((m-69)/12)
# C - Am - F - G のくり返し（1小節4拍）
chords = [[60,64,67],[57,60,64],[53,57,60],[55,59,62]]
mel = [72,74,76,74, 72,71,69,71, 69,72,74,72, 71,67,69,71]
x = np.zeros(n)
def note(start, length, freq, amp):
    a = int(start*sr); b = min(n, int((start+length)*sr))
    if a >= n: return
    tt = np.arange(b-a)/sr
    env = np.minimum(1, tt/0.02) * np.exp(-tt*2.2)
    s = np.sin(2*np.pi*freq*tt) + 0.3*np.sin(4*np.pi*freq*tt) + 0.1*np.sin(6*np.pi*freq*tt)
    x[a:b] += amp*env*s
bar = 4*beat; i = 0; st = 0.0
while st < dur:
    ch = chords[i % 4]
    for k, m in enumerate(ch):  # やさしいアルペジオ
        for r in range(2):
            note(st + (k + 3*r)*beat*0.66, 2.5, f(m), 0.18)
    note(st, bar, f(ch[0]-12), 0.22)
    for j in range(4):
        note(st + j*beat, beat*1.5, f(mel[(i*4+j) % 16]), 0.14)
    st += bar; i += 1
# かるいリバーブ
for d, g in [(0.11,0.3),(0.23,0.2),(0.37,0.12)]:
    k = int(d*sr); x[k:] += g*x[:-k]
fade = int(1.5*sr)
x[:int(0.8*sr)] *= np.linspace(0,1,int(0.8*sr)); x[-fade:] *= np.linspace(1,0,fade)
x = x/np.max(np.abs(x))*0.9
y = (np.repeat(x[:,None],2,1)*32767).astype(np.int16)
w = wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes()); w.close()
