// Laget av build_art.py: delene av helten, bakerst til forrest.
window.HERO_RIG = {
 "canvas": [
  1000,
  1500
 ],
 "ground_y": 1450,
 "center_x": 520,
 "faces": "right",
 "parts": [
  {
   "name": "netela_tail",
   "file": "hero_netela_tail.png",
   "parent": "body",
   "pivot": [
    430,
    530
   ],
   "z": -0.3,
   "box": [
    256,
    505,
    451,
    1000
   ]
  },
  {
   "name": "arm_back",
   "file": "hero_arm_back.png",
   "parent": "body",
   "pivot": [
    622,
    540
   ],
   "z": -0.24,
   "box": [
    538,
    499,
    671,
    937
   ]
  },
  {
   "name": "leg_back",
   "file": "hero_leg_back.png",
   "parent": "root",
   "pivot": [
    566,
    1080
   ],
   "z": -0.12,
   "box": [
    510,
    1072,
    695,
    1458
   ]
  },
  {
   "name": "leg_front",
   "file": "hero_leg_front.png",
   "parent": "root",
   "pivot": [
    428,
    1080
   ],
   "z": -0.06,
   "box": [
    372,
    1072,
    556,
    1459
   ]
  },
  {
   "name": "body",
   "file": "hero_body.png",
   "parent": "root",
   "pivot": [
    520,
    1080
   ],
   "z": 0,
   "box": [
    291,
    473,
    752,
    1240
   ]
  },
  {
   "name": "arm_front",
   "file": "hero_arm_front.png",
   "parent": "body",
   "pivot": [
    430,
    568
   ],
   "z": 0.12,
   "box": [
    348,
    517,
    482,
    956
   ]
  },
  {
   "name": "hair_puff",
   "file": "hero_hair_puff.png",
   "parent": "head",
   "pivot": [
    380,
    350
   ],
   "z": 0.02,
   "box": [
    185,
    216,
    461,
    500
   ]
  },
  {
   "name": "head",
   "file": "hero_head.png",
   "parent": "body",
   "pivot": [
    536,
    480
   ],
   "z": 0.06,
   "box": [
    314,
    48,
    704,
    525
   ]
  },
  {
   "name": "eyes",
   "file": "hero_eyes.png",
   "parent": "head",
   "pivot": [
    560,
    305
   ],
   "z": 0.07,
   "box": [
    423,
    263,
    680,
    343
   ]
  },
  {
   "name": "pupils",
   "file": "hero_pupils.png",
   "parent": "head",
   "pivot": [
    560,
    305
   ],
   "z": 0.075,
   "box": [
    486,
    264,
    672,
    338
   ]
  },
  {
   "name": "features",
   "file": "hero_features.png",
   "parent": "head",
   "pivot": [
    560,
    305
   ],
   "z": 0.08,
   "box": [
    399,
    206,
    686,
    438
   ]
  },
  {
   "name": "lids",
   "file": "hero_lids.png",
   "parent": "head",
   "pivot": [
    560,
    305
   ],
   "z": 0.085,
   "box": [
    413,
    260,
    685,
    355
   ]
  },
  {
   "name": "netela",
   "file": "hero_netela.png",
   "parent": "body",
   "pivot": [
    520,
    520
   ],
   "z": 0.14,
   "box": [
    362,
    465,
    673,
    641
   ]
  },
  {
   "name": "braid",
   "file": "hero_braid.png",
   "parent": "head",
   "pivot": [
    374,
    366
   ],
   "z": 0.2,
   "box": [
    333,
    343,
    416,
    644
   ]
  }
 ],
 "jebena": {
  "size": [
   372,
   474
  ],
  "handle": [
   29,
   217
  ],
  "spout": [
   351,
   126
  ],
  "glow_padding": 120,
  "height_units": 3.2,
  "note": "height_units er et forslag, målt når hun er stor (13 enheter)"
 }
};
