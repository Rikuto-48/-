// 3パターンの定義(色・頭身・目・線・影)
const WAKA={
 1:{kind:'waka',n:6.8,sw:74,eh:10,ew:1,browTh:3.2,bags:true,face:{back:-46,jawX:-32,jawY:28,chinX:16,chinY:50,chinW:8,cheekX:39},
    col:{skin:'#f6d9c4',hair:'#23242c',iris:'#3b4a63',brow:'#2a2a30',suit:'#2e3a5c',shirt:'#f6f7fa',tie:'#2c8a86',pants:'#2b3554',shoe:'#2c2628',bag:'#1f1f24'},
    style:{line:'#3b2c2c',lw:2.0,sh:0.42,grad:0,tint:'#7d6f9e'}},
 2:{kind:'waka',n:7.3,sw:72,eh:8.5,ew:0.95,browTh:2.8,bags:true,face:{back:-45,jawX:-30,jawY:30,chinX:15,chinY:51,chinW:7,cheekX:38},
    col:{skin:'#f1d2bc',hair:'#1c1d24',iris:'#2f3a4a',brow:'#22222a',suit:'#3a3d46',shirt:'#f3f4f6',tie:'#2d3f6b',pants:'#32353e',shoe:'#231f20',bag:'#1b1b1f'},
    style:{line:'#2a2022',lw:1.6,sh:0.55,grad:0,tint:'#5e5478'}},
 3:{kind:'waka',n:6.3,sw:76,eh:11.5,ew:1.05,browTh:3.4,bags:true,face:{back:-47,jawX:-33,jawY:27,chinX:17,chinY:49,chinW:9,cheekX:40},
    col:{skin:'#f8dcc8',hair:'#2a2630',iris:'#4a5a78',brow:'#2e2a32',suit:'#5a6782',shirt:'#fbfbfc',tie:'#23365f',pants:'#4c5770',shoe:'#3a3032',bag:'#2a2628'},
    style:{line:'#4a3530',lw:2.4,sh:0.36,grad:0.22,tint:'#a07a8a'}}
};
const OJI={
 1:{kind:'oji',n:6.6,sw:92,eh:8.4,ew:1,browTh:4.6,towel:true,face:{back:-48,jawX:-36,jawY:32,chinX:14,chinY:52,chinW:12,cheekX:42},
    col:{skin:'#ecc3a2',cap:'#d33a3a',gray:'#c4c4c8',iris:'#5a3c2a',brow:'#4a3f3c',jacket:'#a89470',tee:'#f3f0e8',towel:'#d33a3a',pants:'#38476a',shoe:'#efefec',shoeHi:'#c9ccd1'},
    style:{line:'#3b2c2c',lw:2.0,sh:0.42,grad:0,tint:'#7d6f9e'}},
 2:{kind:'oji',n:7.0,sw:96,eh:7.4,ew:0.95,browTh:4.4,towel:true,stubble:true,henley:true,face:{back:-48,jawX:-38,jawY:34,chinX:13,chinY:53,chinW:14,cheekX:42},
    col:{skin:'#e3b796',cap:'#c93434',gray:'#b8b8bd',iris:'#4a3426',brow:'#4a4442',jacket:'#5e6448',tee:'#5b5e66',towel:'#c93434',pants:'#2f3a52',shoe:'#e8e6e1',shoeHi:'#b9bcc0'},
    style:{line:'#2a2022',lw:1.6,sh:0.55,grad:0,tint:'#5e5478'}},
 3:{kind:'oji',n:6.2,sw:94,eh:9.4,ew:1.05,browTh:4.8,towel:true,face:{back:-49,jawX:-36,jawY:31,chinX:15,chinY:51,chinW:12,cheekX:42},
    col:{skin:'#f0c8a8',cap:'#d8403c',gray:'#cfcdcc',iris:'#6a4630',brow:'#55463f',jacket:'#8a6448',tee:'#f6f1e6',towel:'#d8403c',pants:'#465a78',shoe:'#f2f0ea',shoeHi:'#cfd2d6'},
    style:{line:'#4a3530',lw:2.4,sh:0.36,grad:0.22,tint:'#a07a8a'}}
};
