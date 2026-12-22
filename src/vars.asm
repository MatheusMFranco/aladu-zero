        SEG.U VARS
        ORG $80

gfx0    ds 2
mask0   ds 2
c0      ds 2
hm0     ds 2
gfx1    ds 2
m1p     ds 2
blp     ds 2
bp0     ds 2
bp1     ds 2
bp2     ds 2
bp3     ds 2
setA    ds 4
setB    ds 4
sand    ds 16

frame   ds 1
joy     ds 1
joyPrev ds 1
btn     ds 1
gstate  ds 1
gtimer  ds 1

hx      ds 1
hxf     ds 1
hy      ds 1
hyf     ds 1
hvx     ds 1
hvy     ds 1
hflags  ds 1
hstate  ds 1
htimer  ds 1
hframe  ds 1
scarfT  ds 1
scarfV  ds 1
scarfPh ds 1

form    ds 1
powers  ds 2
meter   ds 1
boostT  ds 1
caps    ds 2
wallp   = boostT

seed    ds 2
rng     ds 1
score   ds 2
zone    ds 1
mapPos  ds 1
room    ds 1
roomReq ds 1
cleared ds 2

ex      ds 1
ey      ds 1
etype   ds 1
estate  ds 1
etimer  ds 1
ehp     ds 1
evx     ds 1
evy     ds 1
ewave   ds 1
epat    ds 1

mx      ds 1
my      ds 1
mvx     ds 1
bx      ds 1
by      ds 1
bttl    ds 1
ox      ds 1
oy      ds 1

grains  ds 3
pourN   ds 1
pourC   ds 1

sfx     ds 1
sfxT    ds 1
mode    ds 1
hitstop ds 1
flash   ds 1
envHM   ds 1

tmp     ds 6
ptr     ds 2

mask1   ds 2

VARS_END
        ECHO "Free RAM:", ($100 - VARS_END) - 6, "bytes (8 kept for the stack, 2 above mask1)"

HF_LEFT   = $80
HF_GROUND = $40
HF_CROUCH = $20
HF_FLY    = $10
HF_DJ     = $08
HF_MOM    = $04
HF_RIDE   = $02
HF_GHOST  = $01
MD_WON    = $80
MD_INV    = $40
MD_CATA   = $20
MD_SPLAT  = $10
MD_VS     = $08
MD_MUS    = $07
HS_NORMAL = 0
HS_DASH   = 1
HS_BOOST  = $81
HS_DEAD   = 3
HS_CLIMB  = 4
HS_CHARGE = 5
BT_CUT2   = $04
BT_LEFT2  = $08
BST_P1    = $80
BST_P2    = $40
BST_GO2   = $20
BST_DN2   = $10
BST_TW2   = $08
VSB_ANGEL  = $01
VSB_POL   = $02
VSB_BAN   = $04
VSB_ONI   = $08
VSB_DEM   = $10
VSB_YOK   = $20
VSB_HAN   = $40
VSB_RAI   = $80
PW_WRAITH  = $02
PW_PHANTOM = $04
PW_POLTER = $08
PW_BANSHEE = $10
PW_ONI    = $20
PW1_HANTU = $01
P2_IDLE   = $1C
P2_RUN    = $1D
P2_JUMP   = $1E
P2_SLASH  = $1F
ES_NONE   = 0
ES_SPAWN  = 1
ES_DYING  = 2
ES_MOVE   = 3
ES_WARN   = 4
ES_ATTACK = 5
ES_REST   = 6
ES_FROZEN = 7

F_ANGEL     = 1
F_WRAITH = 2
F_PHANTOM   = 3
F_POLTER   = 4
F_BANSHEE  = 5
F_ONI      = 6
F_DEMON  = 7
F_YOKAI    = 8
F_HANTU    = 9
F_RAIJU    = 10
