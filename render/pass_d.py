import json
K=230/212; px=lambda v:round(v*K,1); hw=118; Y=[-54,154,362,570,778]
print(json.dumps([[-40,px(1520),px(Y[0]),hw,2,{"end":"x"}],[-40,px(1520),px(Y[1]),hw,3,{"end":"x"}],[px(1236),-40,px(Y[2]),hw,5,{"end":"x"}],[-40,px(1150),px(Y[3]),hw,8,{"dry":.80}],[-40,px(916),px(Y[4]),hw,11,{"end":"roll"}]]))
