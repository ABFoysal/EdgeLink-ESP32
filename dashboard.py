import json,sys,getpass,math
from collections import deque
from threading import Lock
import matplotlib.pyplot as plt
import paho.mqtt.client as mqtt

topic='edgelink/mk1/light'
def decode(data):
    if len(data)>256: raise ValueError
    obj=json.loads(data)
    keys=('boot','seq','ms','mv','dropped')
    if type(obj)!=dict or any(type(obj.get(k))!=int or not 0<=obj[k]<2**32 for k in keys):
        raise ValueError
    if obj['mv']>3600:raise ValueError
    return tuple(obj[k] for k in keys)

class Series:
    def __init__(self):
        self.points=deque(maxlen=120)
    def add(self,data):
        v=decode(data)
        if self.points:
            old=self.points[-1]
            if v[0]!=old[0]: self.points.clear()
            elif not 0<(v[1]-old[1])%2**32<2**31: return
        self.points.append(v)

def main():
    series=Series()
    lock=Lock()
    demo=sys.argv[1:] == ['--demo']
    if demo:
        for i in range(120):
            series.add(json.dumps(dict(boot=0,seq=i,ms=i*1000,mv=int(1700+720*math.sin(i*.12)+120*math.sin(i*.45)),dropped=0)))
    else:
        host,ca=sys.argv[1:]
        c=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        c.username_pw_set(input('Viewer MQTT user '),getpass.getpass('Viewer password '))
        c.tls_set(ca_certs=ca)
        def connected(c,u,flags,rc,props):
            if not rc.is_failure:c.subscribe(topic,qos=1)
        def receive(c,u,msg):
            try:
                with lock:series.add(msg.payload)
            except (ValueError,UnicodeError): print('Invalid telemetry')
        c.on_connect=connected
        c.on_message=receive
        c.connect_async(host,8883)
        c.loop_start()
    fig,ax=plt.subplots(figsize=(10,4),layout='constrained')
    while plt.fignum_exists(fig.number):
        with lock: rows=list(series.points)
        ax.clear()
        state='Synthetic replay' if demo else 'Connected' if c.is_connected() else 'Disconnected'
        if rows:
            b,q,t,v,d=rows[-1]
            state+=f'    /    {v} mV    /    {d} dropped'
            ax.plot([r[1] for r in rows],[r[3] for r in rows],color='#008879',lw=2)
        ax.set(title='EdgeLink-ESP32    /    '+state,xlabel='Sample sequence',ylabel='Light divider (mV)',ylim=(0,3400))
        ax.grid(alpha=.2)
        if demo:
            fig.savefig('demo.png',dpi=160)
            break
        plt.pause(.4)
    if not demo:c.disconnect();c.loop_stop()
if __name__=='__main__':main()
