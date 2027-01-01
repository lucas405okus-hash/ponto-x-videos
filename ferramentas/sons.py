# Motores V8 e batida por síntese: cada explosão de cilindro excita as ressonâncias do escape. Uso: sons.py pasta
import sys, wave, numpy as np
S = sys.argv[1]; SR = 32000; R = np.random.default_rng(7)
def grava(n, a, pico=.85):
    a = a-a.mean(); a = a/abs(a).max()*pico
    w = wave.open(f'{S}/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
def circ(x, h): return np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(np.pad(h, (0, max(0, len(x)-len(h))))[:len(x)]), len(x))
def tilt(x, fc, n=2):
    f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(np.fft.rfft(x)/(1+(f/fc)**2)**(n/2)*(f > 28), len(x))
def celular(x, f0): # tira o grave que o alto-falante do celular não toca
    f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(np.fft.rfft(x)*(f/(f+f0))**1.6, len(x))
def motor(nome, rpm, ciclos, aspero, fc, ganho):
    N = round(120/rpm*SR)*ciclos; x = np.zeros(N); rui = np.zeros(N); L = N/ciclos
    # ordem de ignição de virabrequim cruzado: os bancos alternam de forma desigual, daí o borbulho
    banco = [1, .62, .95, 1.06, .58, 1.0, .66, .92]
    for c in range(ciclos):
        for i in range(8):
            p = (c+i/8)*L+R.normal(0, aspero*L*.006); a = banco[i]*(1+R.normal(0, aspero)); w = L/8*.42; n = int(w*2.2)
            t = np.arange(n); pulso = a*(t/w)*np.exp(1-t/w*2.4); k = (int(p)+t) % N
            x[k] += pulso; rui[k] += pulso*R.normal(0, 1, n)
    x -= x.mean(); t = np.arange(int(SR*.12))/SR; h = np.zeros(len(t))
    for f, q, g in ((78, 22, .9), (142, 30, 1.0), (265, 42, .9), (430, 60, .75), (690, 85, .55), (1050, 120, .42), (1650, 190, .26), (2500, 300, .14)): h += g*np.exp(-t*q)*np.sin(2*np.pi*f*t)
    y = circ(x, h/abs(h).sum()*9)*1.0+x*.22; y /= y.std(); z = circ(rui, h/abs(h).sum()*9); z = tilt(z, 1800); z /= z.std()
    y = celular(y, 420); y /= y.std(); z = celular(z, 420); z /= z.std()
    y = np.tanh((y+z*.2)*ganho); y = tilt(y, fc); grava(nome, y)
motor('motor_lento', 900, 10, .16, 1500, .9); motor('motor_meio', 3000, 30, .07, 2600, 1.15); motor('motor_alto', 6000, 50, .035, 3600, 1.4)
# batida: pancada grave, lataria amassando em rajadas e vidro caindo
n = int(SR*1.9); t = np.arange(n)/SR; y = 1.1*np.exp(-t*15)*np.sin(2*np.pi*(48*t+2.6*(1-np.exp(-t*26))))
for k in range(46):
    p = int(SR*min(1.5, R.exponential(.13))); m = int(SR*R.uniform(.015, .09)); f = R.uniform(180, 1900); q = np.arange(m)/SR; g = R.uniform(.25, 1)*np.exp(-p/SR*2.6)
    b = (np.sin(2*np.pi*f*q+4*np.sin(2*np.pi*f*.37*q))*.55+R.normal(0, .45, m))*np.exp(-q*R.uniform(30, 90))*np.minimum(1, q*900); y[p:p+m] += g*b[:n-p]
for k in range(34):
    p = int(SR*(.10+R.exponential(.28))); m = int(SR*.07); f = R.uniform(2600, 6200); q = np.arange(m)/SR
    if p+m < n: y[p:p+m] += .13*np.exp(-p/SR*1.5)*np.sin(2*np.pi*f*q)*np.exp(-q*70)
grava('batida', np.tanh(tilt(y, 5200)*1.3)*np.minimum(1, (1.9-t)*6))
