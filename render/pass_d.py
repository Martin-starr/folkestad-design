import json
K=230/212; px=lambda v:round(v*K,1); hw=122.5; Y=[-54,154,362,570,778]
print(json.dumps([[-40,px(1520),px(Y[0]),hw,2,{"end":"x","rope":0,"wet":[.28,.34]}],[-40,px(1520),px(Y[1]),hw,3,{"end":"x","rope":.0,"wet":[.28,.36]}],[-40,px(1262),px(Y[2]),hw,5,{"dry":.82,"rope":.06,"wet":[.34,.55]}],[-40,px(1128),px(Y[3]),hw,8,{"dry":.78,"rope":.06,"wet":[.40,.70]}],[-40,px(916),px(Y[4]),hw,11,{"end":"roll","rope":.06,"wet":[.46,1.0]}]]))
