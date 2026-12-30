window.FV=function(host){'use strict';var d=document,root=host.attachShadow({mode:'open'});root.innerHTML='<style>'+":host{--navy:#1B2B4A;--paper:#FFFFFF;--btn-bg:#C9A055;--btn-bg-hover:#D4AE6A;--btn-ink:#101A30;--navy-2:#16243D;--navy-3:#101A30;--cream:#F7F4EF;--gold:#C9A055;--earth:#6B5A3E;--gold-line:rgba(201,160,85,.25);--navy-70:rgba(27,43,74,.72);--navy-60:rgba(27,43,74,.68);--navy-line:rgba(27,43,74,.14);--cream-70:rgba(247,244,239,.70);--cream-60:rgba(247,244,239,.60);--line:rgba(247,244,239,.09);--sans:\"IBM Plex Sans\",\"Segoe UI\",system-ui,sans-serif;--mono:\"IBM Plex Mono\",ui-monospace,monospace;--gutter:clamp(24px,5vw,64px);--radius:0;--ease:cubic-bezier(.22,1,.36,1);display:block;font-family:var(--sans);font-weight:400;font-size:16px;letter-spacing:0;background:var(--paper);color:var(--navy);line-height:1.6;-webkit-font-smoothing:antialiased;text-align:left}*{margin:0;padding:0;box-sizing:border-box}img,svg{display:block;max-width:100%}.ey{font-family:var(--mono);font-size:13px;letter-spacing:.18em;text-transform:uppercase;color:var(--navy-60);margin-bottom:18px}.sv{fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}.sv text{stroke:none;paint-order:normal}.vn-hd{--vn-navy:#1B2B4A;--vn-navy3:#101A30;--vn-gold:#C9A055;--vn-cream:#F7F4EF;position:relative;z-index:60;display:flex;align-items:center;justify-content:space-between;height:104px;padding:0 max(clamp(24px,5vw,64px), calc((100% - 1200px) / 2));background:#fff;border-bottom:1px solid rgba(27,43,74,.14);font-family:\"IBM Plex Sans\",\"Segoe UI\",system-ui,sans-serif}.vn-hd *{box-sizing:border-box}.vn-logo{display:flex;align-items:center}.vn-logo img{display:block;height:96px;width:auto}.vn-links{display:flex;align-items:center;gap:30px}.vn-link{display:inline-flex;align-items:center;min-height:40px;font-size:14px;font-weight:500;letter-spacing:0;color:rgba(27,43,74,.72);text-decoration:none;white-space:nowrap;border-bottom:1px solid transparent;transition:color .2s}.vn-burger{display:none;position:relative;width:44px;height:44px;padding:0;background:none;border:0;cursor:pointer;color:var(--vn-navy)}.vn-burger i{position:absolute;left:10px;right:10px;top:21px;height:1.5px;background:currentColor;transition:transform .3s cubic-bezier(.22,1,.36,1)}.vn-burger i:first-child{transform:translateY(-4.5px)}.vn-burger i:last-child{transform:translateY(4.5px)}.vn-btn{display:flex;align-items:center;justify-content:center;min-height:52px;padding:0 24px;background:var(--vn-gold);color:var(--vn-navy3);font-weight:600;font-size:16px;border-radius:0;text-decoration:none}.vn-btn--bar{display:inline-flex;min-height:40px;padding:0 18px;font-size:14px;white-space:nowrap}.more::after{content:\"\";width:6px;height:6px;margin:-3px 0 0 8px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(45deg)}@media (max-width:1080px){.vn-link,.vn-btn--bar{display:none}.vn-link--cta{display:inline-flex}.vn-burger{display:block}.vn-links{gap:12px}}@media (max-width:720px){.vn-hd{height:84px}.vn-logo img{height:74px}}@media (min-width:1200px){.vn-logo{margin-left:-38px}}.rs-pin{position:relative;height:calc(100vh - var(--hd-h));height:calc(100svh - var(--hd-h));padding-bottom:calc(var(--rs-off,0px) + var(--rs-ch,0px));display:grid;grid-template-rows:auto minmax(0,1fr);overflow:hidden;background:var(--paper)}.rs-world{position:relative;min-height:0;margin-bottom:clamp(26px,4.4vh,40px)}.rs-svg{position:absolute;left:0;top:0;width:100%;height:100%;color:var(--navy);overflow:hidden;pointer-events:none;-webkit-user-select:none;user-select:none}.rs-gr{fill:none;stroke:currentColor;stroke-width:2;opacity:.3}.rs-fig{font-family:var(--mono);font-weight:500;font-size:64px;letter-spacing:-.03em;fill:var(--navy);stroke:none}.rs-dg.rs-fig{font-size:92px}.rs-cl{fill:var(--navy-60)}.rs-lab{font-family:var(--mono);font-size:26px;fill:var(--navy-70);stroke:none}.rs-lab--a{font-weight:500;fill:var(--earth)}.rs-lab--z{font-weight:500;fill:var(--navy-60)}.rs-draw .dr{stroke-dasharray:1 2;stroke-dashoffset:var(--d,1.05)}.rs-draw .f{opacity:var(--f,0)}.rs-draw .ff{fill-opacity:calc(var(--fo,1) * var(--f,0))}.rs-draw .rs-x{opacity:var(--f,0)}.rs-raw{fill:var(--navy);fill-opacity:.16;stroke:var(--navy);stroke-width:3}.rs-gold{fill:var(--gold);fill-opacity:.55;stroke:var(--gold);stroke-width:3}.rs-fine{fill:var(--gold);stroke:none}.rs-coarse{fill:var(--navy);fill-opacity:.16;stroke:var(--navy);stroke-width:2.5}:host{--hd-h:104px}@media (max-width:720px){:host{--hd-h:84px}}.rs-cap{position:relative;z-index:1;padding:clamp(6px,2.4vh,30px) var(--gutter) 0}.rs-bar{display:flex;align-items:center;justify-content:space-between;gap:16px;max-width:1200px;margin:0 auto;min-height:44px}.rs-ticks{display:flex;gap:6px}.rs-ticks i{display:block;position:relative;width:clamp(38px,6vw,76px);height:4px;background:var(--navy-line);border-radius:1px;overflow:hidden}.rs-ticks i::after{content:\"\";position:absolute;left:0;top:0;right:0;bottom:0;background:var(--gold);transform-origin:0 50%;transform:scaleX(var(--t,0))}.rs-skip{display:inline-flex;align-items:center;min-height:44px;font-family:var(--mono);font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--navy-60);transition:color .2s}.rs-skip:hover{color:var(--navy)}.rs-skip:focus-visible{outline:2px solid var(--navy);outline-offset:4px}.rs-beats{display:grid;max-width:1200px;margin:6px auto 0}.rs-beat{grid-area:1/1;display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:0 56px;align-items:start;align-content:start;opacity:0;transition:opacity .26s var(--ease);pointer-events:none}.rs-beat.on{opacity:1;transition:opacity .5s var(--ease) .14s}.rs-beat .ey{margin-bottom:12px}.rs-beat>div:last-child{padding-top:44px}.rs-h{font-weight:700;font-size:clamp(28px,4.1vw,52px);letter-spacing:-.03em;line-height:1.05}.rs-h1{margin:0}.rs-ln{display:block;overflow:hidden;padding:.06em 0 .14em;margin:-.06em 0 -.14em}.rs-ln>span{display:block;text-wrap:balance;transform:translateY(112%);transition:transform 0s linear .3s}.rs-beat.on .rs-ln>span{transform:none;transition:transform .85s cubic-bezier(.19,.8,.22,1) .14s}.rs-beat.on .rs-ln+.rs-ln>span{transition-delay:.23s}.rs-ps{display:grid}.rs-p{grid-area:1/1;font-weight:300;font-size:clamp(17px,1.9vw,22px);line-height:1.5;color:var(--navy-70);max-width:40ch;opacity:0;transition:opacity .26s var(--ease)}.rs-p.on{opacity:1;transition:opacity .6s var(--ease) .34s}.rs-note{position:absolute;z-index:1;left:var(--gutter);right:var(--gutter);bottom:calc(var(--rs-off,0px) + var(--rs-ch,0px) + clamp(8px,1.6vh,16px));max-width:1200px;margin:0 auto;font-family:var(--mono);font-size:12.5px;line-height:1.5;letter-spacing:.02em;color:var(--navy-60);opacity:0;transition:opacity .3s var(--ease);pointer-events:none}.rs-note.on{opacity:1;transition:opacity .6s var(--ease) .2s}.rs-hint{position:absolute;z-index:1;left:50%;bottom:calc(var(--rs-off,0px) + var(--rs-ch,0px) + clamp(12px,2vh,18px));width:12px;height:12px;margin-left:-6px;border-right:2px solid var(--gold);border-bottom:2px solid var(--gold);transform:rotate(45deg);opacity:var(--o,0);animation:rs-nod 1.8s var(--ease) infinite}@keyframes rs-nod{0%,100%{translate:0 -3px}50%{translate:0 3px}}@media (max-width:820px){.rs-beat{grid-template-columns:1fr;gap:10px 0}.rs-beat>div:last-child{padding-top:0}.rs-beat .ey{margin-bottom:8px}.rs-p{max-width:none}.rs-note{font-size:12px}}@media (max-height:620px){.rs-h{font-size:clamp(24px,3.4vw,38px)}.rs-p{font-size:16px}.rs-bar{min-height:36px}}@media (max-width:520px){.rs-wide{display:none}}@media (max-width:520px){.rs-world{margin-bottom:64px}.rs-note{font-size:11.5px;line-height:1.45}}.rs-skip{border:0;background:none;cursor:pointer;pointer-events:auto;transition:opacity .3s,color .2s}:host(:not([open])) .rs-skip{opacity:0;pointer-events:none}"+'</style>'+"<div class=\"vn-hd\"><span class=\"vn-logo\"><img src=\"/assets/ny3/verminord-dark.png\" alt=\"\" width=\"560\" height=\"373\"></span><span class=\"vn-links\"><span class=\"vn-link\">Product</span><span class=\"vn-link\">Use</span><span class=\"vn-link\">Documentation</span><span class=\"vn-link\">Dealers</span><span class=\"vn-link vn-link--cta\">Contact</span><span class=\"vn-link more\">More</span><span class=\"vn-btn vn-btn--bar\">Join the waiting list</span><span class=\"vn-burger\"><i></i><i></i></span></span></div><div class=\"rs-pin\"><div class=\"rs-cap\"><div class=\"rs-bar\"><div class=\"rs-ticks\" aria-hidden=\"true\"><i></i><i></i><i></i><i></i></div><button class=\"rs-skip\" type=\"button\" tabindex=\"-1\">Skip</button></div><div class=\"rs-beats\"><div class=\"rs-beat on\"><div><p class=\"ey\">Plant and process<span class=\"rs-wide\"> · Klepp Stasjon, Jæren</span></p><p class=\"rs-h rs-h1\"><span class=\"rs-ln\"><span>How we make VermiCast.</span></span></p></div><div class=\"rs-ps\"><p class=\"rs-p on\">Local by-products in. Sanitised vermicompost out. Four steps, logged all the way.</p></div></div><div class=\"rs-beat\"><div><p class=\"ey\">Step 1 · Raw materials</p><p class=\"rs-h\"><span class=\"rs-ln\"><span>Four raw materials.</span></span><span class=\"rs-ln\"><span>No additives.</span></span></p></div><div class=\"rs-ps\"><p class=\"rs-p\">All four are by-products from the neighbourhood on Jæren.</p></div></div><div class=\"rs-beat\"><div><p class=\"ey\">Step 2 · Sanitising</p><p class=\"rs-h\"><span class=\"rs-ln\"><span>70 °C for 60 minutes.</span></span><span class=\"rs-ln\"><span>The whole batch.</span></span></p></div><div class=\"rs-ps\"><p class=\"rs-p\">Closed tank with active aeration. Mixed before it goes in.</p></div></div><div class=\"rs-beat\"><div><p class=\"ey\">The plant</p><p class=\"rs-h\"><span class=\"rs-ln\"><span>Two zones. One way.</span></span></p></div><div class=\"rs-ps\"><p class=\"rs-p\">The worms never meet 70 °C.</p></div></div><div class=\"rs-beat\"><div><p class=\"ey\">Step 3 · Vermicomposting</p><p class=\"rs-h\"><span class=\"rs-ln\"><span>Feed on top.</span></span><span class=\"rs-ln\"><span>Harvest below.</span></span></p></div><div class=\"rs-ps\"><p class=\"rs-p\">Sanitised pre-compost, Mondays and Fridays.</p><p class=\"rs-p\">The worms work in the top layer.</p><p class=\"rs-p\">Finished compost sinks. Harvested under the grate.</p></div></div><div class=\"rs-beat\"><div><p class=\"ey\">Step 4 · Harvest</p><p class=\"rs-h\"><span class=\"rs-ln\"><span>Harvested, sieved, labelled.</span></span></p></div><div class=\"rs-ps\"><p class=\"rs-p\">Sieved before packing. The coarse part does not go in the bag.</p><p class=\"rs-p\">Batch number and production date on every bag.</p></div></div><div class=\"rs-beat\"><div><p class=\"ey\">How we make VermiCast</p><p class=\"rs-h\"><span class=\"rs-ln\"><span>Four steps.</span></span><span class=\"rs-ln\"><span>Logged all the way.</span></span></p></div><div class=\"rs-ps\"><p class=\"rs-p\">Local by-products in. Sanitised vermicompost out.</p></div></div></div></div><div class=\"rs-world\" aria-hidden=\"true\"><svg class=\"rs-svg\" focusable=\"false\"><defs><clipPath id=\"rsTankClip\"><rect x=\"203\" y=\"163\" width=\"414\" height=\"262\" rx=\"8\"/></clipPath><clipPath id=\"rsBedClip\"><rect x=\"146\" y=\"66\" width=\"448\" height=\"232\"/></clipPath><clipPath id=\"rsBinClip\"><rect x=\"472\" y=\"262\" width=\"316\" height=\"58.5\"/></clipPath><clipPath id=\"rsBin2Clip\"><rect x=\"832\" y=\"266\" width=\"96\" height=\"54.5\"/></clipPath><clipPath id=\"rsSackClip\"><path d=\"M1088,140 q -16,10 -20,40 L1060,290 q 0,10 10,10 H1174 q 10,0 10,-10 L1178,180 q -4,-30 -20,-40 Z\"/></clipPath></defs><g id=\"rsCam\"><path class=\"rs-gr\" d=\"M-1400,500 H2010 L2290,400 H6400\"/><g id=\"rsS1\" class=\"rs-st rs-draw\" data-c=\"439\" data-hw=\"420\"><g transform=\"translate(30,340.4) scale(1.9)\"><g class=\"sv\" style=\"stroke-width:1.6\"><path d=\"M8,84 C 20,56 34,42 48,40 C 62,42 76,56 88,84 Z\" fill=\"currentColor\" fill-opacity=\".08\"/><path d=\"M66,8 V40 M52,40 H80 M54,40 V58 M66,40 V62 M78,40 V58\"/></g></g><g transform=\"translate(242,336.6) scale(1.9)\"><g class=\"sv\" style=\"stroke-width:1.6\"><rect x=\"10\" y=\"52\" width=\"76\" height=\"34\" fill=\"currentColor\" fill-opacity=\".08\"/><path d=\"M22,52 V40 M22,40 q -14,0 -14,-12 q 0,-10 18,-10 q 18,0 18,10 q 0,12 -14,12 Z\"/><path d=\"M58,52 V44 M58,44 q -10,0 -10,-9 q 0,-8 14,-8 q 14,0 14,8 q 0,9 -10,9 Z\" fill=\"currentColor\" fill-opacity=\".08\"/><path d=\"M20,66 H76 M20,76 H60\" opacity=\".4\"/></g></g><g transform=\"translate(454,344.2) scale(1.9)\"><g class=\"sv\" style=\"stroke-width:1.6\"><path d=\"M14,82 C 14,40 40,16 84,14 C 84,56 58,82 14,82 Z\" fill=\"currentColor\" fill-opacity=\".08\"/><path d=\"M14,82 C 34,62 52,46 76,22\"/><path d=\"M38,60 q 10,-2 16,-10 M52,46 q 10,-2 14,-10\"/></g></g><g transform=\"translate(666,336.6) scale(1.9)\"><g class=\"sv\" style=\"stroke-width:1.6\"><path d=\"M10,74 H86 V86 H10 Z\" fill=\"currentColor\" fill-opacity=\".08\"/><path d=\"M34,70 c -14,-10 -10,-34 8,-36 c 16,-2 26,14 16,26 c -6,8 -18,8 -22,0 c -3,-6 2,-12 8,-11\"/><path d=\"M62,72 c -4,-10 4,-20 14,-16\"/></g></g><text class=\"rs-lab\" x=\"121\" y=\"548\" text-anchor=\"middle\">llama manure</text><text class=\"rs-lab\" x=\"333\" y=\"548\" text-anchor=\"middle\"><tspan x=\"333\">mushroom</tspan><tspan x=\"333\" dy=\"30\">substrate</tspan></text><text class=\"rs-lab\" x=\"545\" y=\"548\" text-anchor=\"middle\">leaf mould</text><text class=\"rs-lab\" x=\"757\" y=\"548\" text-anchor=\"middle\">sawdust</text><g class=\"rs-x\"><text class=\"rs-lab rs-dg\" x=\"439\" y=\"158\" text-anchor=\"middle\">parts by volume</text><text class=\"rs-fig rs-dg\" x=\"121\" y=\"268\" text-anchor=\"middle\">3</text><text class=\"rs-fig rs-dg rs-cl\" x=\"227\" y=\"262\" text-anchor=\"middle\">:</text><text class=\"rs-fig rs-dg\" x=\"333\" y=\"268\" text-anchor=\"middle\">3</text><text class=\"rs-fig rs-dg rs-cl\" x=\"439\" y=\"262\" text-anchor=\"middle\">:</text><text class=\"rs-fig rs-dg\" x=\"545\" y=\"268\" text-anchor=\"middle\">2</text><text class=\"rs-fig rs-dg rs-cl\" x=\"651\" y=\"262\" text-anchor=\"middle\">:</text><text class=\"rs-fig rs-dg\" x=\"757\" y=\"268\" text-anchor=\"middle\">1</text></g></g><g id=\"rsS2\" class=\"rs-st rs-draw\" transform=\"translate(1070,30)\" data-c=\"1490\" data-hw=\"410\"><g class=\"sv\"><rect x=\"180\" y=\"440\" width=\"460\" height=\"12\" fill=\"currentColor\" fill-opacity=\".15\" stroke-width=\"2\"/><rect x=\"190\" y=\"452\" width=\"36\" height=\"18\" stroke-width=\"2\"/><rect x=\"402\" y=\"452\" width=\"36\" height=\"18\" stroke-width=\"2\"/><rect x=\"604\" y=\"452\" width=\"36\" height=\"18\" stroke-width=\"2\"/><rect class=\"rs-x\" id=\"rsMat\" x=\"200\" y=\"428\" width=\"420\" height=\"12\" fill=\"currentColor\" fill-opacity=\".55\" stroke-width=\"2\"/><path d=\"M150,140 V428 H670 V140 Z M180,140 V428 H640 V140 Z\" fill=\"currentColor\" fill-opacity=\".1\" fill-rule=\"evenodd\" stroke=\"none\"/><path d=\"M150,140 V428 H670 V140\"/><path d=\"M180,140 V428 H640 V140\"/><rect x=\"200\" y=\"160\" width=\"420\" height=\"268\" rx=\"10\"/><g class=\"rs-x\" clip-path=\"url(#rsTankClip)\"><path id=\"rsFillN\" d=\"\" fill=\"currentColor\" fill-opacity=\".12\" stroke=\"currentColor\" stroke-width=\"2\"/><path id=\"rsFillG\" d=\"\" fill=\"#C9A055\" fill-opacity=\".5\" stroke=\"#C9A055\" stroke-width=\"2\"/></g><g class=\"rs-x\" id=\"rsAir\" stroke-width=\"2.5\"><path d=\"M270,412 V392 m -8,8 l 8,-8 8,8 M340,412 V392 m -8,8 l 8,-8 8,8 M410,412 V392 m -8,8 l 8,-8 8,8 M480,412 V392 m -8,8 l 8,-8 8,8 M550,412 V392 m -8,8 l 8,-8 8,8\"/></g><circle cx=\"80\" cy=\"400\" r=\"28\"/><g class=\"rs-x\" id=\"rsFan\"><path d=\"M80,372 V428 M56,386 L104,414 M56,414 L104,386\"/></g><circle cx=\"80\" cy=\"400\" r=\"4\" fill=\"currentColor\" stroke=\"none\"/><path d=\"M108,400 H205\" stroke-width=\"12\"/><path d=\"M108,400 H205\" stroke=\"#FFFFFF\" stroke-width=\"6\"/><path d=\"M700,262 H650 L598,404 M700,286 H650 L470,330 M700,310 H650 L250,404\" stroke-width=\"2.5\"/><g class=\"rs-x\" id=\"rsSens\" fill=\"currentColor\" stroke=\"none\"><circle cx=\"598\" cy=\"404\" r=\"6\"/><circle cx=\"470\" cy=\"330\" r=\"6\"/><circle cx=\"250\" cy=\"404\" r=\"6\"/></g><rect x=\"700\" y=\"225\" width=\"100\" height=\"120\"/><rect x=\"714\" y=\"240\" width=\"72\" height=\"42\" fill=\"currentColor\" fill-opacity=\".15\" stroke-width=\"2\"/><g fill=\"currentColor\" stroke=\"none\"><circle cx=\"730\" cy=\"315\" r=\"5\"/><circle cx=\"770\" cy=\"315\" r=\"5\"/></g><path class=\"rs-x\" id=\"rsCurve\" d=\"M720,276 C736,276 740,250 752,249 L780,249\" stroke-width=\"2.5\" pathLength=\"1\"/></g><g class=\"rs-x\" id=\"rsRead\"><path id=\"rsTick\" d=\"M386,174 H434\" fill=\"none\" stroke=\"#C9A055\" stroke-width=\"3\" stroke-linecap=\"round\" pathLength=\"1\"/><text class=\"rs-fig\" id=\"rsTemp\" x=\"344.5\" y=\"216\" style=\"font-size:46px\"></text><text class=\"rs-fig\" id=\"rsMin\" x=\"475.5\" y=\"216\" style=\"font-size:46px;white-space:pre\"></text></g><g class=\"rs-x\" id=\"rsLid\"><rect x=\"150\" y=\"96\" width=\"520\" height=\"44\" fill=\"#FFFFFF\" stroke=\"none\"/><g class=\"sv\"><rect x=\"150\" y=\"96\" width=\"520\" height=\"44\" fill=\"currentColor\" fill-opacity=\".1\"/><path d=\"M150,118 H670\" opacity=\".5\"/></g></g></g><g id=\"rsBar\" class=\"rs-st\" data-c=\"2150\" data-hw=\"210\"><path d=\"M2150,240 V449\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"3\" stroke-dasharray=\"10 10\" stroke-linecap=\"round\"/><text class=\"rs-lab rs-lab--a\" x=\"2150\" y=\"180\" text-anchor=\"middle\" letter-spacing=\".08em\">HYGIENE BARRIER</text><text class=\"rs-lab\" x=\"2150\" y=\"214\" text-anchor=\"middle\">tools · hands · clothes</text><text class=\"rs-lab rs-lab--z\" x=\"2124\" y=\"312\" text-anchor=\"end\">ZONE 1</text><text class=\"rs-lab\" x=\"2124\" y=\"346\" text-anchor=\"end\">unclean · below</text><text class=\"rs-lab rs-lab--z\" x=\"2176\" y=\"312\" text-anchor=\"start\">ZONE 2</text><text class=\"rs-lab\" x=\"2176\" y=\"346\" text-anchor=\"start\">clean · above</text></g><g id=\"rsS3\" class=\"rs-st rs-draw\" transform=\"translate(2320,-80)\" data-c=\"2690\" data-hw=\"320\"><g class=\"sv\"><path d=\"M120,60 V480 M620,60 V480 M100,480 H140 M600,480 H640\"/><rect x=\"140\" y=\"60\" width=\"460\" height=\"240\" rx=\"8\" fill=\"#fff\"/><g class=\"rs-x\" clip-path=\"url(#rsBedClip)\" stroke=\"none\"><rect x=\"146\" y=\"66\" width=\"448\" height=\"232\" fill=\"#C9A055\" fill-opacity=\".15\"/><rect id=\"rsNew\" x=\"146\" y=\"66\" width=\"448\" height=\"52\" fill=\"#C9A055\" fill-opacity=\".2\"/><rect id=\"rsBand\" x=\"146\" y=\"66\" width=\"448\" height=\"52\" fill=\"#C9A055\" fill-opacity=\".62\"/></g><g fill=\"currentColor\" stroke=\"none\" fill-opacity=\".4\"><circle cx=\"165\" cy=\"222\" r=\"2.2\"/><circle cx=\"195\" cy=\"222\" r=\"2.2\"/><circle cx=\"180\" cy=\"250\" r=\"2.2\"/><circle cx=\"165\" cy=\"278\" r=\"2.2\"/><circle cx=\"195\" cy=\"278\" r=\"2.2\"/><circle cx=\"225\" cy=\"222\" r=\"2.2\"/><circle cx=\"255\" cy=\"222\" r=\"2.2\"/><circle cx=\"285\" cy=\"222\" r=\"2.2\"/><circle cx=\"315\" cy=\"222\" r=\"2.2\"/><circle cx=\"345\" cy=\"222\" r=\"2.2\"/><circle cx=\"375\" cy=\"222\" r=\"2.2\"/><circle cx=\"405\" cy=\"222\" r=\"2.2\"/><circle cx=\"435\" cy=\"222\" r=\"2.2\"/><circle cx=\"465\" cy=\"222\" r=\"2.2\"/><circle cx=\"495\" cy=\"222\" r=\"2.2\"/><circle cx=\"525\" cy=\"222\" r=\"2.2\"/><circle cx=\"555\" cy=\"222\" r=\"2.2\"/><circle cx=\"585\" cy=\"222\" r=\"2.2\"/><circle cx=\"210\" cy=\"250\" r=\"2.2\"/><circle cx=\"240\" cy=\"250\" r=\"2.2\"/><circle cx=\"270\" cy=\"250\" r=\"2.2\"/><circle cx=\"300\" cy=\"250\" r=\"2.2\"/><circle cx=\"330\" cy=\"250\" r=\"2.2\"/><circle cx=\"360\" cy=\"250\" r=\"2.2\"/><circle cx=\"390\" cy=\"250\" r=\"2.2\"/><circle cx=\"420\" cy=\"250\" r=\"2.2\"/><circle cx=\"450\" cy=\"250\" r=\"2.2\"/><circle cx=\"480\" cy=\"250\" r=\"2.2\"/><circle cx=\"510\" cy=\"250\" r=\"2.2\"/><circle cx=\"540\" cy=\"250\" r=\"2.2\"/><circle cx=\"570\" cy=\"250\" r=\"2.2\"/><circle cx=\"225\" cy=\"278\" r=\"2.2\"/><circle cx=\"255\" cy=\"278\" r=\"2.2\"/><circle cx=\"285\" cy=\"278\" r=\"2.2\"/><circle cx=\"315\" cy=\"278\" r=\"2.2\"/><circle cx=\"345\" cy=\"278\" r=\"2.2\"/><circle cx=\"375\" cy=\"278\" r=\"2.2\"/><circle cx=\"405\" cy=\"278\" r=\"2.2\"/><circle cx=\"435\" cy=\"278\" r=\"2.2\"/><circle cx=\"465\" cy=\"278\" r=\"2.2\"/><circle cx=\"495\" cy=\"278\" r=\"2.2\"/><circle cx=\"525\" cy=\"278\" r=\"2.2\"/><circle cx=\"555\" cy=\"278\" r=\"2.2\"/><circle cx=\"585\" cy=\"278\" r=\"2.2\"/></g><g fill=\"currentColor\" stroke=\"none\"><circle cx=\"158\" cy=\"300\" r=\"4\"/><circle cx=\"182\" cy=\"300\" r=\"4\"/><circle cx=\"206\" cy=\"300\" r=\"4\"/><circle cx=\"230\" cy=\"300\" r=\"4\"/><circle cx=\"254\" cy=\"300\" r=\"4\"/><circle cx=\"278\" cy=\"300\" r=\"4\"/><circle cx=\"302\" cy=\"300\" r=\"4\"/><circle cx=\"326\" cy=\"300\" r=\"4\"/><circle cx=\"350\" cy=\"300\" r=\"4\"/><circle cx=\"374\" cy=\"300\" r=\"4\"/><circle cx=\"398\" cy=\"300\" r=\"4\"/><circle cx=\"422\" cy=\"300\" r=\"4\"/><circle cx=\"446\" cy=\"300\" r=\"4\"/><circle cx=\"470\" cy=\"300\" r=\"4\"/><circle cx=\"494\" cy=\"300\" r=\"4\"/><circle cx=\"518\" cy=\"300\" r=\"4\"/><circle cx=\"542\" cy=\"300\" r=\"4\"/><circle cx=\"566\" cy=\"300\" r=\"4\"/><circle cx=\"590\" cy=\"300\" r=\"4\"/></g><path d=\"M140,340 L600,420\"/><path d=\"M520,36 V190\"/><rect x=\"508\" y=\"16\" width=\"24\" height=\"20\" fill=\"#fff\"/></g><g class=\"rs-x\" id=\"rsWorms\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"4.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\"></g><text class=\"rs-x rs-fig\" id=\"rsBedT\" x=\"140\" y=\"-8\" style=\"font-size:54px\">15–25 °C</text><text class=\"rs-x rs-lab\" id=\"rsBedL\" x=\"420\" y=\"-8\">in the bed</text></g><g id=\"rsS4\" class=\"rs-st rs-draw\" data-c=\"3750\" data-hw=\"390\"><g transform=\"translate(2806,-50.8) scale(1.4)\"><g class=\"sv\" style=\"stroke-width:2.15\"><path d=\"M440,121 V322 M428,322 H452 M810,213.5 V322 M800,322 H820\"/><path d=\"M420,90 L820,190 V216 L420,116 Z\" fill=\"#fff\"/><path d=\"M450,98 v26 M490,108 v26 M530,118 v26 M570,128 v26 M610,138 v26 M650,148 v26 M690,158 v26 M730,168 v26 M770,178 v26 M810,188 v26\"/><g class=\"rs-x\" clip-path=\"url(#rsBinClip)\"><rect id=\"rsBinG\" x=\"472\" y=\"321\" width=\"316\" height=\"60\" fill=\"#C9A055\" fill-opacity=\".45\" stroke=\"none\"/></g><g class=\"rs-x\" clip-path=\"url(#rsBin2Clip)\"><rect id=\"rsBinN\" x=\"832\" y=\"321\" width=\"96\" height=\"56\" fill=\"currentColor\" fill-opacity=\".2\" stroke=\"none\"/></g><path d=\"M470,266 V322 H790 V266\"/><path d=\"M830,270 V322 H930 V270\"/></g></g><text class=\"rs-lab\" x=\"3688\" y=\"448\" text-anchor=\"middle\">VermiCast</text><text class=\"rs-lab\" x=\"4038\" y=\"448\" text-anchor=\"middle\">coarse</text><text class=\"rs-x rs-fig\" id=\"rsMm\" x=\"3960\" y=\"112\" text-anchor=\"middle\">10 mm</text></g><g id=\"rsS5\" class=\"rs-st rs-draw\" data-c=\"4620\" data-hw=\"300\"><g transform=\"translate(3340,100)\"><g class=\"sv\"><path d=\"M1088,140 q -16,10 -20,40 L1060,290 q 0,10 10,10 H1174 q 10,0 10,-10 L1178,180 q -4,-30 -20,-40 Z\" fill=\"#fff\"/><g class=\"rs-x\" clip-path=\"url(#rsSackClip)\"><rect id=\"rsSackG\" x=\"1054\" y=\"300\" width=\"136\" height=\"170\" fill=\"#C9A055\" fill-opacity=\".45\" stroke=\"none\"/></g><path d=\"M1088,140 q -16,10 -20,40 L1060,290 q 0,10 10,10 H1174 q 10,0 10,-10 L1178,180 q -4,-30 -20,-40\"/><ellipse cx=\"1121\" cy=\"140\" rx=\"30\" ry=\"9\" fill=\"#fff\"/><path d=\"M1106,132 L1100,110 M1136,132 L1142,110\"/><rect x=\"1092\" y=\"200\" width=\"60\" height=\"44\" fill=\"#fff\" stroke-width=\"2\"/><path class=\"rs-x\" id=\"rsTag\" d=\"M1100,216 H1144 M1100,228 H1132\" stroke-width=\"2\" opacity=\".7\" pathLength=\"1\"/></g></g><g class=\"rs-x\" id=\"rsStore\"><g transform=\"translate(3512,100)\"><g class=\"sv\"><path d=\"M1088,140 q -16,10 -20,40 L1060,290 q 0,10 10,10 H1174 q 10,0 10,-10 L1178,180 q -4,-30 -20,-40 Z\" fill=\"#fff\"/><ellipse cx=\"1121\" cy=\"140\" rx=\"30\" ry=\"9\" fill=\"#fff\"/><path d=\"M1106,132 L1100,110 M1136,132 L1142,110\"/><rect x=\"1092\" y=\"200\" width=\"60\" height=\"44\" fill=\"#fff\" stroke-width=\"2\"/><path d=\"M1100,216 H1144 M1100,228 H1132\" stroke-width=\"2\" opacity=\".7\"/></g></g><g transform=\"translate(3684,100)\"><g class=\"sv\"><path d=\"M1088,140 q -16,10 -20,40 L1060,290 q 0,10 10,10 H1174 q 10,0 10,-10 L1178,180 q -4,-30 -20,-40 Z\" fill=\"#fff\"/><ellipse cx=\"1121\" cy=\"140\" rx=\"30\" ry=\"9\" fill=\"#fff\"/><path d=\"M1106,132 L1100,110 M1136,132 L1142,110\"/><rect x=\"1092\" y=\"200\" width=\"60\" height=\"44\" fill=\"#fff\" stroke-width=\"2\"/><path d=\"M1100,216 H1144 M1100,228 H1132\" stroke-width=\"2\" opacity=\".7\"/></g></g></g><text class=\"rs-x rs-lab rs-lab--a\" id=\"rsBatch\" x=\"4462\" y=\"186\" text-anchor=\"middle\">batch + date</text><text class=\"rs-x rs-fig\" id=\"rsFive\" x=\"4718\" y=\"150\" text-anchor=\"middle\">5 L</text></g><g id=\"rsSift\"></g><g id=\"rsFines\"></g><g id=\"rsPour\"></g><g id=\"rsGoldP\"></g><g id=\"rsRaw\"></g></g></svg></div><p class=\"rs-note\">The principle, not a measured curve.<br>Status · December 2026: ABP application sent to the Norwegian Food Safety Authority.</p><span class=\"rs-hint\" aria-hidden=\"true\"></span></div>";[['Sans',300],['Sans',500],['Sans',700],['Mono',400],['Mono',500]].forEach(function(f){try{var x=new FontFace('IBM Plex '+f[0],'url(/assets/ny3/ibm-plex-'+f[0].toLowerCase()+'-latin-'+f[1]+'-normal.woff2)',{weight:f[1]});d.fonts.add(x);x.load().catch(function(){})}catch(e){}});
var NS='http://www.w3.org/2000/svg';
function $(id){return root.getElementById(id)}
function clamp(v,a,b){return v<a?a:v>b?b:v}
function lerp(a,b,t){return a+(b-a)*t}
function sat(x,a,b){return clamp((x-a)/(b-a),0,1)}
function eio(t){return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2}
function eo(t){return 1-Math.pow(1-t,3)}
var SEG=[['intro',.5],['ratio',.5],['fly1',.8],['heat',.9],['hold',.5],['out',.4],['ramp',.8],['feed',.45],['worm',.85],['harv',.5],['fly3',.6],['sift',.85],['fly4',.55],['sack',.7],['end',.4]];
var T={}, tot=0, acc=0, i;
for(i=0;i<SEG.length;i++) tot+=SEG[i][1];
for(i=0;i<SEG.length;i++){ T[SEG[i][0]]=[acc/tot,(acc+SEG[i][1])/tot]; acc+=SEG[i][1]; }
function at(n,f){var s=T[n];return s[0]+(s[1]-s[0])*f}
function sg(p,n){var s=T[n];return clamp((p-s[0])/(s[1]-s[0]),0,1)}
function bez(g,t){var u=1-t,a=u*u*u,b=3*u*u*t,c=3*u*t*t,e=t*t*t;return [a*g[0]+b*g[2]+c*g[4]+e*g[6],a*g[1]+b*g[3]+c*g[5]+e*g[7]]}
function mkPath(q){
var segs=[],cx=0,cy=0,k=0,c,x,y;
while(k<q.length){ c=q[k++];
if(c==='M'){cx=q[k++];cy=q[k++];}
else if(c==='L'){x=q[k++];y=q[k++];segs.push([cx,cy,cx+(x-cx)/3,cy+(y-cy)/3,cx+(x-cx)*2/3,cy+(y-cy)*2/3,x,y]);cx=x;cy=y;}
else {segs.push([cx,cy,q[k],q[k+1],q[k+2],q[k+3],q[k+4],q[k+5]]);cx=q[k+4];cy=q[k+5];k+=6;}
}
var lut=[],L=0,px=0,py=0,first=true,N=28,s,j,pt;
for(s=0;s<segs.length;s++) for(j=(s?1:0);j<=N;j++){ pt=bez(segs[s],j/N); if(!first) L+=Math.sqrt((pt[0]-px)*(pt[0]-px)+(pt[1]-py)*(pt[1]-py)); first=false; px=pt[0]; py=pt[1]; lut.push(L,px,py); }
return {lut:lut,L:L};
}
function ptAt(P,f,out){
var l=P.lut, want=f*P.L, lo=0, hi=l.length/3-1, m;
while(hi-lo>1){ m=(lo+hi)>>1; if(l[m*3]<want) lo=m; else hi=m; }
var a=l[lo*3], b=l[hi*3], r=b>a?(want-a)/(b-a):0;
out[0]=l[lo*3+1]+(l[hi*3+1]-l[lo*3+1])*r; out[1]=l[lo*3+2]+(l[hi*3+2]-l[lo*3+2])*r; return out;
}
var pin=root.querySelector('.rs-pin'), worldEl=root.querySelector('.rs-world'), cam=$('rsCam');
var beats=root.querySelectorAll('.rs-beat'), ticks=root.querySelectorAll('.rs-ticks i'), hint=root.querySelector('.rs-hint'), note=root.querySelector('.rs-note');
var helps=[]; for(i=0;i<beats.length;i++) helps.push(beats[i].querySelectorAll('.rs-p'));
var S={}; ['S1','S2','S3','S4','S5','Bar'].forEach(function(k){var el=$('rs'+k);S[k]={el:el,c:+el.getAttribute('data-c'),hw:+el.getAttribute('data-hw')}});
var dg=root.querySelectorAll('.rs-dg'), DGI=[3,0,1,1,2,2,3,3];
var lid=$('rsLid'), fillN=$('rsFillN'), fillG=$('rsFillG'), tempEl=$('rsTemp'), minEl=$('rsMin'), tick=$('rsTick'), readEl=$('rsRead'), mat=$('rsMat'), fan=$('rsFan'), air=$('rsAir'), sens=$('rsSens').querySelectorAll('circle'), curve=$('rsCurve');
var band=$('rsBand'), newEl=$('rsNew'), bedT=$('rsBedT'), bedL=$('rsBedL'), wormG=$('rsWorms');
var binG=$('rsBinG'), binN=$('rsBinN'), mm=$('rsMm');
var sackG=$('rsSackG'), tag=$('rsTag'), batch=$('rsBatch'), five=$('rsFive'), store=$('rsStore').children, STX=[3512,3684];
curve.style.strokeDasharray='1 2'; tag.style.strokeDasharray='1 2'; tick.style.strokeDasharray='1 2';
Array.prototype.forEach.call(root.querySelectorAll('.rs-draw'),function(g){
Array.prototype.forEach.call(g.querySelectorAll('path,rect,circle,ellipse,line,polyline,polygon,text'),function(el){
if(el.closest('.rs-x')) return;
var st=el.getAttribute('stroke');
if(el.tagName==='text'||st==='none'||el.closest('g[stroke="none"]')||el.hasAttribute('stroke-dasharray')) el.classList.add('f');
else {
el.setAttribute('pathLength','1'); el.classList.add('dr');
var fl=el.getAttribute('fill');
if(fl&&fl!=='none'){ el.style.setProperty('--fo',el.getAttribute('fill-opacity')||'1'); el.classList.add('ff'); }
}
});
});
function circles(parent,n,cls,r){var a=[],c,k;for(k=0;k<n;k++){c=d.createElementNS(NS,'circle');c.setAttribute('class',cls);c.setAttribute('r',r);c.style.opacity=0;parent.appendChild(c);a.push(c)}return a}
var raw=circles($('rsRaw'),9,'rs-raw',10), gold=circles($('rsGoldP'),9,'rs-gold',10), fines=circles($('rsFines'),16,'rs-fine',5.5), pour=circles($('rsPour'),14,'rs-fine',5.5), sift=circles($('rsSift'),15,'rs-fine',5);
for(i=0;i<fines.length;i++) fines[i].setAttribute('r',(4+((i*7)%5)*.7).toFixed(1));
for(i=0;i<pour.length;i++) pour[i].setAttribute('r',(4+((i*3)%5)*.7).toFixed(1));
for(i=0;i<sift.length;i+=3){ sift[i].setAttribute('class','rs-coarse'); sift[i].setAttribute('r',7.5); }
var worms=[]; for(i=0;i<6;i++) worms.push(wormG.appendChild(d.createElementNS(NS,'path')));
var IC=[121.2,333.2,545.2,757.2], CNT=[3,3,2,1], slots=[], k, j;
for(k=3;k>=0;k--) for(j=CNT[k]-1;j>=0;j--) slots.push({x:IC[k]+(j-(CNT[k]-1)/2)*30,y:314,g:k});
var rawP=slots.map(function(s,n){var lx=1345+(n%5)*66+(n>4?33:0), ly=454-178*(n/9);
return mkPath(['M',s.x,s.y,'C',s.x+210,s.y-36,1125,22,1262,98,'C',1335,138,lx-34,ly-130,lx,ly]);});
var goldP=[], finesP=[], pourP=[];
for(k=0;k<9;k++){ var sx=1380+(k%3)*95, ex=2486+k*50;
goldP.push(mkPath(['M',sx,300,'C',sx+15,200,1560,112,1650,100,'C',1760,88,1880,120,1915,300,'C',1928,380,1936,445,1942,489,'L',2010,489,'L',2290,389,'L',2385,389,'C',2398,150,ex-70,-170,ex,-24])); }
for(k=0;k<16;k++){ var fx=2494+k*26.4, fy=260+(fx-2460)*(80/460)-7;
finesP.push(mkPath(['M',fx,227,'L',fx,fy,'L',2924,333,'C',3040,336,3250,-80,3407,58])); }
for(k=0;k<14;k++){ var bx=3560+k*19.5, ex2=4452+(k%3)*9;
pourP.push(mkPath(['M',bx,350,'C',bx+90,270,3850,292,3930,284,'C',4090,268,4290,120,ex2,224,'L',ex2,285])); }
var DN=84, MINUP=470;
var C0={cx:439,g:500,w:890,up:235,mu:350}, C1={cx:439,g:500,w:890,up:385}, C2={cx:1490,g:500,w:830,up:515},
CB={cx:2150,g:470,w:640,up:340}, C3={cx:2725,g:400,w:700,up:575}, C4={cx:3750,g:400,w:790,up:430}, C5={cx:4634,g:400,w:610,up:340,mu:395};
var KEYS=[[0,C0,1],[at('intro',.3),C0,1.03],[at('intro',.75),C1,1],[at('ratio',1),C1,1.03],[at('fly1',.95),C2,1],[at('out',.75),C2,1.035],[at('ramp',.5),CB,1],[at('feed',.55),C3,1],[at('harv',1),C3,1.035],[at('fly3',.92),C4,1],[at('sift',1),C4,1.035],[at('fly4',.92),C5,1],[1,C5,1.035]];
function camAt(p,o){
for(var n=1;n<KEYS.length;n++) if(p<=KEYS[n][0]||n===KEYS.length-1){
var a=KEYS[n-1], b=KEYS[n], t=eio(clamp((p-a[0])/((b[0]-a[0])||1),0,1));
o.cx=lerp(a[1].cx,b[1].cx,t); o.g=lerp(a[1].g,b[1].g,t); o.w=lerp(a[1].w,b[1].w,t); o.up=lerp(a[1].up,b[1].up,t); o.mu=lerp(a[1].mu||MINUP,b[1].mu||MINUP,t); o.z=lerp(a[2],b[2],t); return o;
}
}
function set(el,key,v){ if(el['_'+key]!==v){ el['_'+key]=v; el.setAttribute(key,v); } }
function op(el,v){ v=v<.004?0:v>.996?1:Math.round(v*100)/100; if(el._o!==v){ el._o=v; el.style.opacity=v; } }
function txt(el,s){ if(el._t!==s){ el._t=s; el.textContent=s; } }
function cls(el,c,yes){ if(el['_c'+c]!==yes){ el['_c'+c]=yes; el.classList[yes?'add':'remove'](c); } }
var C={}, tmp=[0,0], W=0, Hh=0, DT=.016, wavePh=0;
function dim(st){ return 1-sat(Math.abs(C.cx-st.c)-st.hw*.5,150,440); }
function station(st,dd,f){
dd=Math.round(dd*1000)/1000; f=Math.round(f*100)/100;
if(st._d!==dd){ st._d=dd; st.el.style.setProperty('--d',(dd*1.05).toFixed(3)); }
if(st._f!==f){ st._f=f; st.el.style.setProperty('--f',f); }
op(st.el,Math.min(1,(1-dd)/.12)*dim(st));
}
function fillD(y,ph){ var x=(130+ph).toFixed(1); return 'M'+x+','+y+' q 20,-10 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 t 40,0 V418 H'+x+' Z'; }
function wormD(n,tm){
var bx=172+n*66+18*Math.sin(tm*.45+n*2.1), by=140+(n%3)*22+3*Math.sin(tm*.6+n), s='M', q, x, y;
for(q=0;q<=10;q++){ x=bx+q*5.4; y=by+7.5*Math.sin(q*.85-tm*4.2+n*1.7)*Math.sin(Math.PI*(q+1.2)/12.4); s+=(q?' L':'')+x.toFixed(1)+','+y.toFixed(1); }
return s;
}
var res=[0,0];
function stream(nodes,paths,u,spread,soft,jit){
var n=nodes.length, arr=0, dep=0, t, e, m, w;
for(m=0;m<n;m++){
t=sat(u,(m/(n-1))*spread,(m/(n-1))*spread+1-spread); e=lerp(t,eio(t),soft);
ptAt(paths[m],e,tmp);
if(jit){ w=Math.sin(Math.PI*e)*jit; tmp[0]+=w*Math.sin(m*12.9898)*.8; tmp[1]+=w*Math.sin(m*78.233+1.3); }
set(nodes[m],'cx',tmp[0].toFixed(1)); set(nodes[m],'cy',tmp[1].toFixed(1));
op(nodes[m],t<=0||t>=1?0:Math.min(1,t/.03,(1-t)/.03));
dep+=sat(t,0,.06); arr+=sat(t,.95,1);
}
res[0]=arr/n; res[1]=dep/n; return res;
}
function render(p,q,tm,tin){
var a, v, m, t, e, n;
camAt(p,C);
var s=Math.min(W/C.w,Hh/(Math.max(C.up,C.mu)+DN))*C.z, tx=W/2-C.cx*s, ty=Hh-(C.g+DN)*s-Math.max(0,Hh-(C.up+DN)*s)*.55;
cam.setAttribute('transform','translate('+tx.toFixed(1)+' '+ty.toFixed(1)+') scale('+s.toFixed(4)+')');
station(S.S1,1-eio(sat(tin,.15,1.7)),sat(tin,1.1,1.8));
station(S.S2,1-sat(p,at('fly1',.1),at('fly1',.62)),sat(p,at('fly1',.5),at('fly1',.8)));
station(S.S3,1-sat(p,at('ramp',.3),at('ramp',.8)),sat(p,at('ramp',.65),at('ramp',.95)));
station(S.S4,1-sat(p,at('fly3',.15),at('fly3',.7)),sat(p,at('fly3',.55),at('fly3',.9)));
station(S.S5,1-sat(p,at('fly4',.15),at('fly4',.7)),sat(p,at('fly4',.55),at('fly4',.9)));
op(S.Bar.el,sat(p,at('out',.6),at('ramp',.2))*dim(S.Bar));
var pI=sg(p,'intro');
for(m=0;m<dg.length;m++){ a=sat(pI,.42+DGI[m]*.1,.66+DGI[m]*.1); op(dg[m],a); set(dg[m],'transform','translate(0 '+((1-eo(a))*12).toFixed(1)+')'); }
var pR=sg(p,'ratio'), u1=sat(sg(p,'fly1'),0,.9), land=0;
n=raw.length;
for(m=0;m<n;m++){
t=sat(u1,(m/(n-1))*.5,(m/(n-1))*.5+.5); e=eio(t); ptAt(rawP[m],e,tmp);
v=eo(sat(pR,slots[m].g*.2,slots[m].g*.2+.35));
set(raw[m],'cx',tmp[0].toFixed(1)); set(raw[m],'cy',tmp[1].toFixed(1)); set(raw[m],'r',(10*v).toFixed(1));
op(raw[m],v<=0||t>=1?0:Math.min(1,(1-t)/.06));
land+=sat(t,.9,1);
}
land/=n;
var pHeat=sg(p,'heat'), pHold=sg(p,'hold'), pOut=sg(p,'out'), pRamp=sg(p,'ramp');
var lift=100*Math.max(1-eio(sat(pHeat,0,.25)),eio(sat(pOut,0,.45))*(1-eio(sat(pRamp,.3,.65))));
set(lid,'transform','translate(0 '+(-lift).toFixed(1)+')');
var temp=20+50*Math.sin(sat(pHeat,.28,.96)*Math.PI/2), hot=sat(temp,56,70), onNow=sat(pHeat,.22,.3)*(1-sat(pOut,0,.3));
var CW=26.22, room=eio(sat(pHold,0,.16)), rx=lerp(410-2.5*CW,410-6.8*CW,room), mn=Math.round(60*sat(pHold,.12,.92));
txt(tempEl,Math.round(temp)+' °C'); set(tempEl,'x',rx.toFixed(1));
v=1+.05*Math.sin(Math.PI*sat(pHeat,.9,1)); set(tempEl,'transform','translate('+(rx+2.5*CW).toFixed(1)+' 200) scale('+v.toFixed(3)+') translate('+(-rx-2.5*CW).toFixed(1)+' -200)');
txt(minEl,' · '+mn+' min'); set(minEl,'x',(rx+5*CW).toFixed(1)); op(minEl,room);
tick.style.strokeDashoffset=(1.02*(1-sat(temp,64,70))).toFixed(3); set(tick,'transform','translate('+(rx+2.5*CW-410).toFixed(1)+' 0)');
op(readEl,sat(pHeat,.2,.3)*(1-sat(pOut,.05,.35)));
set(mat,'fill-opacity',(.2+.6*onNow).toFixed(2));
if(onNow>0) set(fan,'transform','rotate('+((tm*230)%360).toFixed(1)+' 80 400)');
op(air,onNow*(.5+.5*Math.sin(tm*5)));
if(onNow>0) set(air,'transform','translate(0 '+(-5*((tm*1.3)%1)).toFixed(1)+')');
v=(pHold>0&&pHold<1)?6+2*(.5+.5*Math.sin(tm*6)):6; for(m=0;m<3;m++) set(sens[m],'r',v.toFixed(1));
curve.style.strokeDashoffset=(1.02*(1-sat(p,at('heat',.28),at('hold',.9)))).toFixed(3);
stream(gold,goldP,sat(p,at('out',.35),at('feed',.85)),.42,.5,0);
var feedIn=res[0], level=land*(1-res[1]), ly=(418-178*level).toFixed(1);
wavePh=(wavePh+DT*13*onNow)%40;
v=ly+'|'+wavePh.toFixed(1);
if(fillN._y!==v){ fillN._y=v; fillN.setAttribute('d',fillD(ly,wavePh)); fillG.setAttribute('d',fillD(ly,wavePh)); }
op(fillN,level>.01?1-hot:0); op(fillG,level>.01?hot:0);
var pWorm=sg(p,'worm'), pHarv=sg(p,'harv');
set(band,'y',(66+180*eio(sat(pWorm,.06,.96))).toFixed(1));
set(band,'width',(448*feedIn).toFixed(1)); op(band,1-sat(pHarv,.05,.55));
op(newEl,sat(pWorm,.25,.7));
a=sat(p,at('feed',.3),at('feed',.8)); v='translate(0 '+((1-eo(a))*14).toFixed(1)+')'; set(bedT,'transform',v); set(bedL,'transform',v);
a*=1-sat(p,at('fly3',.2),at('fly3',.5)); op(bedT,a); op(bedL,a);
if(p>at('ramp',.55)&&p<at('sift',.3)) for(m=0;m<6;m++) worms[m].setAttribute('d',wormD(m,tm));
op(wormG,sat(p,at('ramp',.7),at('ramp',.95)));
stream(fines,finesP,sat(p,at('harv',.1),at('fly3',.88)),.45,.35,16);
var pSift=sg(p,'sift'), aS=sat(p,at('fly3',.82),at('sift',.04))*(1-sat(p,at('fly4',.45),at('fly4',.8)));
v=eio(sat(pSift,.08,.95)); a=sat(p,at('fly4',.25),at('sack',.55));
set(binG,'y',(321-46*v*(1-.6*a)).toFixed(1)); set(binN,'y',(321-30*v).toFixed(1));
a=sat(p,at('fly3',.78),at('fly3',1)); set(mm,'transform','translate(0 '+((1-eo(a))*14).toFixed(1)+')'); op(mm,a*(1-sat(p,at('fly4',.15),at('fly4',.45))));
for(m=0;m<sift.length;m++){
if(aS<=0){ op(sift[m],0); continue; }
var ph=((tm/3.1)+m/sift.length)%1, coarse=(m%3===0), r=coarse?7.5:5, x, y, o=1;
if(ph<.1){ x=3408; y=lerp(18,75.2+(x-3394)*.25-r-1.5,ph/.1); o=ph/.04; }
else if(coarse){
if(ph<.62){ x=lerp(3408,3954,(ph-.1)/.52); y=75.2+(x-3394)*.25-r-1.5; }
else if(ph<.84){ t=(ph-.62)/.22; x=lerp(3954,4034,t); y=lerp(215.2-r,388,t*t); o=(1-t)/.25; }
else { x=4034; y=388; o=0; }
} else {
var xd=3480+((m*97)%380), ts=.1+.5*(xd-3408)/546;
if(ph<ts){ x=lerp(3408,xd,(ph-.1)/(ts-.1)); y=75.2+(x-3394)*.25-r-1.5; }
else if(ph<ts+.24){ t=(ph-ts)/.24; x=xd; y=lerp(75.2+(x-3394)*.25-r,392,t*t); o=(1-t)/.2; }
else { x=xd; y=392; o=0; }
}
set(sift[m],'cx',x.toFixed(1)); set(sift[m],'cy',y.toFixed(1)); op(sift[m],aS*clamp(o,0,1));
}
var pSack=sg(p,'sack');
stream(pour,pourP,sat(p,at('fly4',.3),at('sack',.6)),.5,.4,14);
set(sackG,'y',(300-150*res[0]).toFixed(1));
tag.style.strokeDashoffset=(1.02*(1-sat(pSack,.62,.85))).toFixed(3);
op(batch,sat(pSack,.62,.85));
a=sat(pSack,.1,.35); set(five,'transform','translate(0 '+((1-eo(a))*14).toFixed(1)+')'); op(five,a);
for(m=0;m<2;m++){ a=sat(pSack,.7+m*.12,.88+m*.12); set(store[m],'transform','translate('+(STX[m]+(1-eo(a))*30).toFixed(1)+' 100)'); op(store[m],a); }
var gi=p<at('intro',.36)?0:p<at('fly1',.5)?1:p<at('ramp',.1)?2:p<at('feed',.1)?3:p<at('fly3',.5)?4:p<at('sack',.94)?5:6;
var hi=gi===4?(p<at('worm',.08)?0:p<at('harv',.05)?1:2):gi===5?(p<at('fly4',.5)?0:1):0;
for(m=0;m<beats.length;m++){ cls(beats[m],'on',m===gi); for(n=0;n<helps[m].length;n++) cls(helps[m][n],'on',m===gi&&n===hi); }
cls(note,'on',p>at('fly1',.9)&&p<at('out',.5));
var cut=[at('intro',.36),at('fly1',.5),at('feed',.1),at('fly3',.5),at('sack',.94)];
for(m=0;m<4;m++){ v=(Math.round(sat(p,cut[m],cut[m+1])*200)/200); if(ticks[m]._v!==v){ ticks[m]._v=v; ticks[m].style.setProperty('--t',v); } }
v=Math.round(sat(tin,1.6,2.2)*(1-sat(p,.003,.02))*100)/100; if(hint._v!==v){ hint._v=v; hint.style.setProperty('--o',v); }
}
function measure(){W=worldEl.clientWidth;Hh=worldEl.clientHeight}return{measure:measure,at:at,draw:function(p,tm,tin,dt){DT=dt;if(!W)measure();render(p,1,tm,tin)}}};