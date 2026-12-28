import json
K=230/200; px=lambda v:round(v*K,1); hw=117.5
print(json.dumps([[-40,px(738),px(97),hw,3,{"dry":.84,"v":1,"rope":0,"wet":[.28,.36]}],[-40,px(592),px(295),hw,6,{"end":"roll","v":1,"rope":0,"wet":[.40,1.0]}]]))
