import json
K=230/200; px=lambda v:round(v*K,1); hw=119.5
print(json.dumps([[-40,px(722),px(97),hw,3,{"dry":.84,"v":1,"rope":0,"wet":[.30,.34]}],[-40,px(592),px(295),hw,6,{"end":"roll","v":1,"rope":0,"wet":[.30,1.0]}]]))
