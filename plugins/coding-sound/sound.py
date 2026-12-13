import array, hashlib, io, json, math, msvcrt, os, pathlib, subprocess, sys, time, wave, winsound
import random
P=pathlib.Path(os.environ.get('LOCALAPPDATA',pathlib.Path.home()))/'CodexCodingSound'
Q=P/'queue'
Q.mkdir(parents=True,exist_ok=True)
cfg=P/'config.json'
events={'UserPromptSubmit':'start','PreToolUse':'tool','PostToolUse':'resume','PermissionRequest':'ask','Stop':'done'}
labels={'start':'任务开始','work':'工作 1 秒/拍','answer':'回答 4 拍/秒','tool':'工具调用','ask':'等待授权','error':'执行异常','done':'任务结束'}
def settings():
    defaults=dict(volume=24,tool_gap_seconds=6,idle_limit_seconds=300,work_octave=-1,tail_ms=550)
    if cfg.exists():defaults.update(json.loads(cfg.read_text(encoding='utf-8-sig')))
    return defaults
def render(name,c,seconds=2):
    if name in ('work','answer'):
        rate=1 if name=='work' else 4
        hz=24000
        size=hz//rate
        rng=random.SystemRandom()
        base=(330*2**c.get('work_octave',-1) if rate==1 else 440)*2**(c.get('pitch',0)/12)
        gain=c['volume']*c.get(name+'_level',28 if rate==1 else 42)/10000
        frames=array.array('h')
        for beat in range(round(seconds*rate)):
            pitch=rng.choice([0,3,5,7,10,12])*c.get('variation',65)/100
            f=base*2**(pitch/12)
            if seconds<=1 and recording:trace(f"{name} {f:.1f} Hz")
            tone=rng.uniform(.03,.21)
            count=min(size-1,int(hz*.13*100/c.get('tempo',100)))
            for i in range(count):
                phase=math.tau*f*i/hz
                env=min(1,i/110)*(1-i/count)**3
                frames.append(int(23000*gain*env*(math.sin(phase)+tone*math.sin(2*phase))))
            frames.extend([0]*(size-count))
        out=io.BytesIO()
        with wave.open(out,'wb') as w:
            w.setparams((1,2,hz,0,'NONE','NONE'));w.writeframes(frames.tobytes())
        return out.getvalue()
    rng=random.SystemRandom()
    u=rng.uniform
    v=c.get('variation',65)/100
    root=220*2**((c.get('pitch',0)+u(-4,4)*v)/12)
    if name=='done':root=440*2**((c.get('pitch',0)+12*v+2+u(0,1)*v)/12)
    step=rng.choice([3,4,5,7])
    chord={'start':[0,step+5],'work':[0,step,7,step,12,7],'tool':[12],
           'ask':[12,12+v*u(-1,1)],'error':[5,0,-step],'done':[0,rng.choice([2,3]),rng.choice([5,7]),rng.choice([9,12])]}[name]
    dur={'tool':.065,'start':.145,'ask':.29,'work':.35,'error':.195,'done':.16}[name]*100/c.get('tempo',100)
    gain=c['volume']*.01*c.get(name+'_level',{'work':28,'answer':42,'tool':35}.get(name,90))*.01
    hz=24000
    frames=array.array('h')
    for p in chord:
        f=root*2**((p+u(-.13,.13)*v)/12)
        length=int(hz*dur*(1+v*u(-.18,.18)))
        color=u(.06,.25)*v
        decay=u(2,5) if name!='work' else 1.5
        for i in range(length):
            t=i/length
            a=math.tau*f*i/hz
            env=min(1,i/(hz*(.045 if name=='work' else .006)))*math.exp(-decay*t)*min(1,6*(1-t))
            frames.append(int(22500*gain*env*(math.sin(a)+color*math.sin(2*a)+.05*math.sin(3*a))))
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setparams((1,2,hz,0,'NONE','NONE'));w.writeframes(frames.tobytes())
    return out.getvalue()
def play(name,c):
    if not (P/'muted').exists() and c.get(name,True):
        winsound.PlaySound(render(name,c),winsound.SND_MEMORY|winsound.SND_NODEFAULT)

def panel():
    import tkinter as tk
    from tkinter import ttk,messagebox
    import threading
    root=tk.Tk();root.title('听见 Codex   /   Coding Sound  Prototype 0.1');root.resizable(False,False)
    bg='#f4f7fa';ink='#172d41';teal='#006c69'
    root.configure(bg=bg)
    font='Microsoft YaHei UI'
    root.option_add('*Font',(font,10))
    style=ttk.Style();style.theme_use('clam')
    style.configure('TButton',padding=(10,5),background='#e0eeef',foreground=teal,font=(font,10))
    style.configure('TCheckbutton',background=bg,foreground=ink,font=(font,10))
    style.configure('TScale',background=bg)
    box=tk.Frame(root,bg=bg,padx=22,pady=16);box.pack()
    c=settings();vars={}
    def label(s,r,col,span=1,size=10,color=ink):
        b=tk.Label(box,text=s,bg=bg,fg=color,font=(font,size),anchor='w')
        b.grid(row=r,column=col,columnspan=span,sticky='w',pady=4);return b
    label('听见 Codex',0,0,3,17,teal)
    label('节拍试听各 2 秒  ·  回答音跟随窗口文字增长',1,0,5)
    def scale(k,r,lo,hi,value,col=1):
        v=vars[k]=tk.IntVar(value=c.get(k,value))
        s=tk.Scale(box,from_=lo,to=hi,variable=v,orient='horizontal',showvalue=False,length=225,bg=bg,activebackground=teal,troughcolor='#ccdce3',highlightthickness=0,bd=0)
        s.grid(row=r,column=col,sticky='w',padx=8)
        tk.Label(box,textvariable=v,width=4,bg=bg,fg=teal).grid(row=r,column=col+1)
    for r,(k,title,lo,hi,d) in enumerate([('volume','总音量 %',0,100,24),('variation','随机幅度 %',1,100,65),('pitch','基调 · 半音',-12,12,0),('work_octave','工作音 · 八度',-2,0,-1),('tail_ms','停顿容限 · 毫秒',250,1500,550),('tool_gap_seconds','工具冷却 · 秒',1,30,6),('idle_limit_seconds','静默超时 · 秒',60,900,300)],2):
        label(title,r,0);scale(k,r,lo,hi,d)
    label('自动提示',9,0);label('各状态音量 %',9,1);label('手动验收',9,3)
    queue=[];busy=False
    def current():return {**c,**{k:v.get() for k,v in vars.items()}}
    def advance():
        nonlocal busy
        if not queue:busy=False;status.config(text='试听结束');return
        busy=True;n=queue.pop(0);status.config(text='正在试听   ·   '+labels[n])
        data=render(n,current())
        errors=[]
        def run():
            try:winsound.PlaySound(data,winsound.SND_MEMORY|winsound.SND_NODEFAULT)
            except Exception as e:errors.append(str(e))
        t=threading.Thread(target=run,daemon=True);t.start()
        def poll():
            nonlocal busy
            if t.is_alive():root.after(50,poll)
            elif errors:busy=False;status.config(text='播放失败 '+errors[0])
            else:root.after(450,advance)
        poll()
    def listen(names):
        queue[:]=names
        if not busy:advance()
    for r,(n,title) in enumerate(labels.items(),10):
        v=vars[n]=tk.BooleanVar(value=c.get(n,True))
        ttk.Checkbutton(box,text=title,variable=v).grid(row=r,column=0,sticky='w',pady=4)
        scale(n+'_level',r,0,100,{'work':28,'answer':42,'tool':35}.get(n,90))
        ttk.Button(box,text='随机试听',command=lambda x=n:listen([x])).grid(row=r,column=3,pady=3)
    label('音色速度 %',19,0);scale('tempo',19,60,160,100)
    status=label('就绪  ·  试听独立于自动提示开关',17,0,4,10,teal)
    def save():
        temp=cfg.with_suffix('.'+str(os.getpid())+'.tmp')
        temp.write_text(json.dumps(current(),indent=2),encoding='utf8');temp.replace(cfg)
        status.config(text='已保存  ·  下次自动播放生效')
    def mute():
        f=P/'muted'
        if f.exists():f.unlink()
        else:f.touch()
        m.config(text='恢复自动音' if f.exists() else '静音自动音')
    m=ttk.Button(box,text='恢复自动音' if (P/'muted').exists() else '静音自动音',command=mute);m.grid(row=18,column=0)
    ttk.Button(box,text='依次试听七种状态',command=lambda:listen(list(labels))).grid(row=18,column=1)
    ttk.Button(box,text='保存参数',command=save).grid(row=18,column=3)
    if '--check' in sys.argv:root.after(50,root.destroy)
    root.mainloop()

recording=False
def trace(msg):
    try:
        log=P/'playback.log'
        with log.open('w' if log.exists() and log.stat().st_size>64000 else 'a',encoding='utf8') as f:
            f.write(time.strftime('%H:%M:%S')+' '+msg+'\n')
    except OSError:pass
def observe():
    import threading
    global growth
    watcher=subprocess.Popen(['powershell.exe','-NoProfile','-NonInteractive','-Command',
        pathlib.Path(__file__).with_name('observe.ps1').read_text(encoding='utf-8').replace('param([int]$owner)', '$owner='+str(os.getpid()))],
        stdout=subprocess.PIPE,stderr=None,stdin=subprocess.DEVNULL,creationflags=0x08000000)
    def read():
        global growth
        global role
        for line in watcher.stdout:
            if line.strip()==b'ready':trace('window ready')
            if line.startswith(b'sample ') and line.split()[1].isdigit():role=int(line.split()[1])
            if line.strip()==b'growth':growth=time.monotonic();trace('growth')
        trace('observer ended')
    threading.Thread(target=read,daemon=True).start()
    return watcher
growth=0
role=0
def worker():
    global growth
    with (P/'worker.lock').open('a+b') as lock:
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:return
        global recording
        recording=True
        trace("worker 0.1.0")
        watcher=observe()
        blocked=None
        previous=None
        active={}
        nextbeat=0
        last={}
        idle=time.time()
        while True:
            now=time.time()
            c=settings()
            for item in sorted(Q.glob('*.evt')):
                stamp,key,name=item.stem.split('-')
                item.unlink(missing_ok=True)
                if now-int(stamp)/1e9>20:continue
                if name in ('ask','done'):active.pop(key,None)
                else:active[key]=now
                if name in ('tool','ask','resume'):
                    blocked=role;growth=0
                if name=='start':blocked=None
                trace(name)
                if name=='resume':continue
                if now-last.get(name,0)<(c['tool_gap_seconds'] if name=='tool' else .8):continue
                last[name]=now
                last['work']=now
                growth=0
                play(name,c)
            active={k:v for k,v in active.items() if now-v<c['idle_limit_seconds']}
            if active:
                if watcher.poll() is not None and now-last.get("retry",0)>5:
                    last["retry"]=now;watcher=observe()
                idle=now
                tick=time.monotonic()
                mode='answer' if role!=blocked and tick-growth<c.get('tail_ms',550)/1000 else 'work'
                period=.25 if mode=='answer' else 1.
                if previous!=mode:nextbeat=0
                previous=mode
                if tick>=nextbeat:
                    nextbeat=(nextbeat if tick-nextbeat<.06 else tick)+period
                    if c.get(mode,True) and not (P/'muted').exists():
                        data=render(mode,c,period)
                        with wave.open(io.BytesIO(data)) as w:
                            short=io.BytesIO()
                            with wave.open(short,'wb') as b:
                                b.setparams(w.getparams());b.writeframes(w.readframes(3500))
                        winsound.PlaySound(short.getvalue(),winsound.SND_MEMORY)
            else:
                nextbeat=0;growth=0
                if now-idle>4:break
            time.sleep(.015 if active else .15)
        if watcher.poll() is None:watcher.terminate()
def main():
    mode=sys.argv[1]
    if mode=='panel':panel()
    elif mode=='worker':worker()
    elif mode=='mute':(P/'muted').touch()
    elif mode=='on':(P/'muted').unlink(missing_ok=True)
    elif mode=='test':
        for n in ('start','tool','work','answer','ask','error','done'):
            print(n,flush=True);play(n,settings());time.sleep(.3)
    elif mode=='hook':
        d=json.load(sys.stdin.buffer)
        name=events.get(d.get('hook_event_name'))
        if not name:return
        r=d.get('tool_response')
        if name=='resume' and isinstance(r,dict) and (r.get('isError') or r.get('exit_code',0) not in (0,None,'0')):name='error'
        key=hashlib.sha256(str(d.get('session_id')).encode()).hexdigest()[:16]
        (Q/f'{time.time_ns()}-{key}-{name}.evt').touch()
        subprocess.Popen([str(pathlib.Path(sys.executable).with_name('pythonw.exe')),'-I','-B',str(pathlib.Path(__file__).resolve()),'worker'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000,cwd=P)
if __name__=='__main__':
    try:main()
    except Exception as e:
        if sys.argv[1] in ('panel','test'):raise
        (P/'last-error.txt').write_text(type(e).__name__)
