"""Single-report temperature spikes: measured, transmitted wrongly, removed."""
from datetime import timedelta
JUMP=7.0                      # degrees away from both neighbours, same direction
NEAR=timedelta(hours=3)
def despike(rows):
    """rows: time-ordered (time, value). Returns rows without lone spikes."""
    out=[]
    for i,(t,v) in enumerate(rows):
        if 0<i<len(rows)-1:
            (a,x),(b,y)=rows[i-1],rows[i+1]
            if t-a<=NEAR and b-t<=NEAR and min(v-x,v-y)*max(v-x,v-y)>0 and min(abs(v-x),abs(v-y))>=JUMP:continue
        out.append((t,v))
    return out
