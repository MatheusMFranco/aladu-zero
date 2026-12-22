L_VERSUS  = 22
VS_LIVES  = 6
P2_DASH_T = 13
P2_LEFT   = 6
P2_RIGHT  = 144
VS_SAFE   = 60
VS_FUEL   = 7
P2_FLY    = 100
VS_BACK   = 28
VS_XL     = 28
VS_XR     = 124
VS_TOP    = 24
CAM_LOW   = 136
CAM_HIGH  = 72
GH_WAIT   = 5
GH_LIFE   = 7
VS_T      = 12 + OS_EXTRA
VS_TA     = 9 + OS_EXTRA
VS_TL     = 7 + OS_EXTRA
VS_TG     = 6 + OS_EXTRA
K_BLADE   = 0
P2_CUT0   = 7
K_SHOT    = 1
K_ORB     = 2
K_BOLT    = 3
K_SPIKE   = 4
K_SHIELD  = 5
K_DASH    = 6
K_BOOST   = 7

VsStart:
        SUBROUTINE
        jsr ClearRoom
        lda #L_VERSUS
        sta room
        lda #ZONE_VS
        sta zone
        lda mode
        and #MD_MUS
        ora #MD_VS
        sta mode
        lda #VS_LIVES*$11
        sta cleared
        lda #0
        sta meter
        sta form
        sta boostT
        sta mapPos
        sta caps
        sta caps+1
        sta seed+1
        sta flash
        sta ehp
        JMPBANK LOGICBANK, TowerSet

VsUpdate:
        SUBROUTINE
        lda caps
        lsr
        bcc .pw
        lda #VS_FUEL
        bit hflags
        bvs .fu
        lda meter
        beq .pw
        cmp #VS_FUEL
        bcs .pw
        lda frame
        and #15
        bne .pw
        lda meter
        adc #1
.fu     sta meter
.pw     lda hstate
        bpl .nb
        lda hitstop
        bne .nb
        lda #BOOST_V
        bit hflags
        bpl .bp
        lda #256-BOOST_V
.bp     clc
        adc hx
        sta hx
        cmp #P2_LEFT+1
        bcc .be
        cmp #P2_RIGHT
        bcc .nb
.be     lda #0
        sta hstate
        sta htimer
        sta hvx
        sta hvy
.nb     lda hx
        cmp #P2_LEFT
        bcs .l1
        lda #P2_LEFT
.l1     cmp #P2_RIGHT+1
        bcc .l2
        lda #P2_RIGHT
.l2     sta hx
        ldx #0
        bit seed+1
        bvc .nr
        lda ox
        sta ex
        lda oy
        sta ey
        lda cleared+1
        sta etype
        lda #ES_SPAWN
        ldy etimer
        bne .s
        lda #ES_MOVE
.s      sta estate
        lda seed+1
        and #~$40
        sta seed+1
        inx
.nr     stx tmp+5
        jsr BankRide
        lda hflags
        and #HF_CROUCH
        beq .nd
        lda gtimer
        cmp #$80+DOWN_HOLD
        bcc .nd
        lda hy
        cmp #150
        bcs .nd
        adc #9
        sta hy
        lda hflags
        and #~[HF_GROUND|HF_CROUCH]
        sta hflags
.nd     jsr VsCam
        lda cleared
        and #$0F
        beq .over
        lda cleared
        cmp #$10
        bcs VsFight
.over   jmp VsOver
VsDone  JMPBANK LOGICBANK, Logic

VsFight:
        lda tmp+5
        bne .g
        jsr VsHits
        jmp .h
.g      jsr GhostHits
.h      lda hitstop
        bne .f
        lda estate
        cmp #ES_DYING
        beq .f
        lda INTIM
        cmp #VS_T
        bcc .f
        jsr P2Control
        jsr P2Move
        lda INTIM
        cmp #VS_TA
        bcc .f
        jsr P2Atk
.f      jmp VsDone

P2Control:
        SUBROUTINE
        lda SWCHA
        eor #$0F
        and #$0F
        sta tmp
        lda ewave
        eor #$0F
        and tmp
        and #$0F
        sta tmp+1
        lda INPT5
        eor #$80
        and #$80
        tay
        lda ewave
        asl
        asl
        asl
        eor #$80
        sta tmp+2
        tya
        and tmp+2
        sta tmp+2
        tya
        lsr
        lsr
        lsr
        ora tmp
        sta tmp+3
        lda ewave
        and #$E0
        ora tmp+3
        sta ewave
        inc ehp
        bne .g0
        dec ehp
.g0     lda boostT
        tax
        and #BST_GO2
        bne .x0
        txa
        and #7
        cmp #K_SPIKE
        bne .g1
        lda epat
        and #$3F
        beq .g1
.x0     rts
.g1     lda tmp+1
        and #$0C
        bne .side
        lda tmp+1
        and #2
        beq .nd1
        ldx #BST_DN2
        lda boostT
        and #BST_DN2
        beq .rec
        lda ehp
        cmp #GEST_WIN+DOWN_HOLD
        bcs .rec
        bit evx
        bvc .sw
        lda evx
        and #~$40
        sta evx
        lda #0
        sta seed
        beq .tap
.sw     bit ewave
        bpl .tap
        jsr P2Switch
.tap    ldx #0
.rec    lda boostT
        and #~[BST_DN2|BST_TW2]
        stx tmp+3
        ora tmp+3
        sta boostT
        lda #0
        sta ehp
        beq .nd1
.side   ldx #0
        and #$04
        beq .td
        ldx #$20
.td     stx tmp+3
        ldx #0
        lda ewave
        tay
        and #~$20
        ora tmp+3
        sta ewave
        tya
        eor ewave
        and #$20
        bne .rec
        lda boostT
        and #BST_DN2
        bne .rec
        lda ehp
        cmp #GEST_WIN+3
        bcs .rec
        lda boostT
        and #BST_TW2
        bne .t3
        lda caps+1
        and #VSB_ONI
        beq .tw
        jsr P2Dash
.tw     ldx #BST_TW2
        bne .rec
.t3     bit caps+1
        bpl .tap
        bit boostT
        bvc .tap
        jmp P2Boost
.nd1
        lda tmp
        and #2
        beq .nb
        bit ewave
        bpl .nb
        lda ehp
        cmp #DOWN_HOLD
        bcc .nb
        lda ey
        cmp #150
        bcs .nb
        adc #9
        sta ey
        lda ewave
        and #$7F
        sta ewave
.nb
        lda tmp+1
        lsr
        bcc .nj
        bit ewave
        bpl .air
        lda ewave
        and #$7F
        sta ewave
        lda #JUMP_V
        bne .jv
.air    bvc .dj
        lda caps+1
        lsr
        bcc .nj
        lda evx
        and #$60
        bne .nj
        lda evx
        ora #$60
        sta evx
        lda #P2_FLY
        sta seed
        lda #0
        sta evy
        SFX SFX_GEST
        jmp .nj
.dj     lda ewave
        ora #$40
        sta ewave
        lda #JUMP_V2
.jv     sta evy
        lda #0
        sta evx
        SFX SFX_JUMP
.nj
        bit tmp+2
        bmi .fire
.xf     rts
.fire
        ldx mapPos
        ldy P2Kind,x
        lda epat
        and #$3F
        beq .go
        cpy #K_ORB
        bne .xf
        cmp #ORB_FLY
        bcs .xf
.go     lda ewave
        and #$20
        tax
        cpy #K_DASH
        bcc .fc
        lda tmp
        and #$0C
        beq .fc
        ldx #0
        and #$04
        beq .fc
        ldx #$20
.fc     txa
        eor ewave
        and #$20
        eor ewave
        sta ewave
        stx tmp+3
        cpy #K_DASH
        bcc .k
        bne .bo
        jmp P2Dash
.bo     bit boostT
        bvc .rc
        jmp P2Boost
.rc     ldy #K_BLADE
.k      cpy #K_SPIKE
        bne .k2
        bit ewave
        bmi .k2
        ldy #K_BLADE
.k2     sty tmp+3
        lda boostT
        and #$F8
        ora tmp+3
        sta boostT
        lda P2Sfx,y
        sta sfx
        lda hx
        clc
        adc #1
        sta mx
        lda #0
        sta sfxT
        sta my
        lda P2AtkT,y
        cpy #K_BOLT
        bcc .lo
        bne .dir
        ldx #32
        stx my
        bne .dir
.lo
        cpy #K_BLADE
        beq .dir
        tax
        lda ey
        sec
        sbc #6
        sta my
        lda ewave
        and #$20
        beq .sr
        lda #256-8
.sr     ora #8
        clc
        adc ex
        cmp #151
        bcc .in
        cmp #208
        lda #150
        bcc .in
        lda #0
.in     sta mx
        txa
        cmp #ORB_FLY
        bcc .dir
        lda tmp
        lsr
        lda #ORB_UP+2
        bcs .dir
        lda rng
        eor frame
        eor ex
        and #7
        ora #ORB_FLY&$F8
        adc #ORB_FLY&7
.dir    sta epat
        lda ewave
        asl
        asl
        and #$80
        ora epat
.r      sta epat
.x      rts

P2Boost:
        SUBROUTINE
        lda boostT
        and #~[BST_P2|BST_TW2]
        ora #BST_GO2
        sta boostT
        lda #0
        sta epat
        sta my
        ldy #SFX_BOOST
        bne .go
P2Dash  ldy #SFX_DASH
.go     sty sfx
        lda tmp+3
        asl
        asl
        ora #P2_DASH_T
        sta tmp+3
        lda evx
        and #$20
        ora tmp+3
        sta evx
        lda #0
        sta evy
        sta sfxT
        rts

P2Switch:
        SUBROUTINE
        ldy #SFX_DENY
        lda caps+1
        beq .s
        ldx mapPos
.l      inx
        cpx #11
        bcc .a
        ldx #0
        beq .g
.a      lda VsBit4,x
        and caps+1
        beq .l
.g      stx mapPos
        lda #0
        sta epat
        sta my
        ldy #SFX_GEST
.s      sty sfx
        lda #0
        sta sfxT
        rts
VsBit4  .byte 0, VSB_ANGEL, 0, 0, VSB_POL, VSB_BAN, VSB_ONI, VSB_DEM
        .byte VSB_YOK, VSB_HAN, VSB_RAI

P2Move:
        SUBROUTINE
        lda evx
        and #$1F
        beq .walk
        lda boostT
        and #BST_GO2
        beq .dn
        lda #BOOST_V
        bne .ds
.dn     dec evx
        lda #3
.ds     bit evx
        bpl .dx
        eor #$FF
        clc
        adc #1
        jmp .dx
.walk   lda epat
        jsr P2Locked
        lda #0
        bcs .dx
        ldx #1
        lda caps+1
        and #VSB_DEM
        beq .w0
        lda frame
        and #7
        beq .w1
        inx
        bne .w1
.w0     lda frame
        and #3
        bne .w1
        inx
.w1     lda tmp
        and #$0C
        beq .dx0
        and #$04
        beq .r
        txa
        eor #$FF
        clc
        adc #1
        jmp .dx
.r      txa
        jmp .dx
.dx0    lda #0
.dx     clc
        adc ex
        cmp #P2_LEFT
        bcs .x1
        lda #P2_LEFT
.x1     cmp #P2_RIGHT+1
        bcc .x2
        lda #P2_RIGHT
.x2     sta ex
        cmp #P2_LEFT
        beq .wl
        cmp #P2_RIGHT
        bne .nw
.wl     lda evx
        and #$E0
        sta evx
        lda boostT
        and #~BST_GO2
        sta boostT
.nw     lda evx
        and #$1F
        bne .x
        bit evx
        bvc .x
        lda #0
        sta evy
        dec seed
        beq .fe
        lda tmp
        lsr
        bcc .fd
        dec ey
.x      rts
.fd     lsr
        bcc .x
        lda ey
        cmp #159
        bcs .fe
        inc ey
        rts
.fe     lda evx
        and #~$40
        sta evx
        lda #0
        sta seed
        rts

VsCam:
        SUBROUTINE
        ldx hy
        ldy ey
        cpx ey
        bcs .o
        ldx ey
        ldy hy
.o      lda roomReq
        beq .up
        cpx #CAM_LOW+1
        bcc .up
        sbc #2
        sta roomReq
        ldx #256-4
        lda #256-8
        bne .mv
.up     cpy #CAM_HIGH
        bcs .cl
        cpx #CAM_LOW-8
        bcs .cl
        lda frame
        lsr
        bcs .cl
        cpy hy
        bne .u2
        lda mvx
        beq .u3
        bne .cl
.u2     lda estate
        cmp #ES_SPAWN
        beq .cl
.u3     lda roomReq
        cmp #2*TOWER_MAX
        bcs .cl
        adc #2
        sta roomReq
        ldx #4
        lda #8
.mv     sta tmp
        stx tmp+1
        ldx #6
.b      lda bp0,x
        clc
        adc tmp+1
        sta bp0,x
        dex
        dex
        bpl .b
        lda hy
        clc
        adc tmp
        sta hy
        lda ey
        clc
        adc tmp
        sta ey
        lda my
        beq .nm
        clc
        adc tmp
        cmp #160
        bcc .m
        lda #0
.m      sta my
.nm     lda bttl
        beq .cl
        lda by
        clc
        adc tmp
        sta by
        cmp #160
        bcc .cl
        lda #0
        sta bttl
.cl     lda #VS_TOP
        cmp hy
        bcc .c1
        sta hy
        bit hvy
        bpl .c1
        ldx #0
        stx hvy
.c1     cmp ey
        bcc .c2
        sta ey
        bit evy
        bpl .c2
        ldx #0
        stx evy
.c2     rts

P2Atk:
        SUBROUTINE
        lda epat
        and #$3F
        bne .on
        sta epat
        sta my
        beq .pose
.on     lda boostT
        and #7
        tay
        cpy #K_ORB
        bne .d
        lda frame
        and #3
        bne .nd
.d      dec epat
.nd     lda epat
        and #$3F
        sta tmp+4
        bit epat
        bvs .off
        lda P2KHi,y
        pha
        lda P2KLo,y
        pha
        rts
KShield
.off    lda #0
        sta my
.pose   jsr P2Locked
        bcc .ns
        lda #P2_SLASH
        bne .set
.ns     bit ewave
        bmi .gr
        lda #P2_JUMP
        bne .set
.gr     lda evx
        and #$1F
        bne .run
        lda tmp
        and #$0C
        beq .idle
        lda frame
        and #8
        beq .idle
.run    lda #P2_RUN
        bne .set
.idle   lda #P2_IDLE
.set    sta etype
        rts
P2Pose  = .pose

P2Locked:
        lda boostT
        and #7
        tax
        lda epat
        and #$3F
        cmp P2Lock,x
        rts

KBlade:
        SUBROUTINE
        lda #0
        sta my
        lda tmp+4
        sec
        sbc #P2_CUT0
        cmp #6
        bcs .r
        lsr
        tax
        lda ey
        sec
        sbc CutY,x
        cmp #8
        bcs .y
        lda #8
.y      sta my
        lda CutX,x
        tax
        bne FrontX2
CutY    .byte 2, 12, 26
CutX    .byte 11, 16, 16
FrontX  ldx #8
FrontX2 lda ewave
        and #$20
        beq .rt
        txa
        eor #$FF
        tax
        inx
.rt     txa
        clc
        adc ex
        cmp #151
        bcc .in
        cmp #208
        lda #150
        bcc .in
        lda #0
.in     sta mx
.r      jmp P2Pose

KSpike:
        lda ey
        sec
        sbc #4
        sta my
        ldx #14
        jmp FrontX2

KShot:
        SUBROUTINE
        lda my
        beq .r
        lda #4
        jsr .ad
        cmp #4
        bcc .k
        cmp #151
        bcc .s
.k      lda #0
        sta my
.s      sta mx
.r      jmp P2Pose
.ad     bit epat
        bpl .rt
        eor #$FF
        clc
        adc #1
.rt     clc
        adc mx
        rts

KOrb:
        lda tmp+4
        cmp #ORB_FLY
        bcc .ride
        cmp #ORB_UP
        bcc .h
        lda my
        sbc #3
        cmp #28
        bcc .st
        sta my
.h      lda #3
        jsr .ad
        cmp #150
        bcc .s
.st     lda #ORB_FLY-1
        sta epat
        bne .r
.ride   lda evy
        bmi .r
        lda evx
        and #$5F
        bne .r
        lda ex
        clc
        adc #6
        sec
        sbc mx
        cmp #13
        bcs .r
        lda ey
        sbc my
        adc #7
        cmp #12
        bcs .r
        lda my
        sbc #2
        sta ey
        lda #0
        sta evy
        sta seed
        sta evx
        lda ewave
        ora #$80
        and #~$40
        sta ewave
        bne .r

KBolt:
        SUBROUTINE
        lda #12
        sec
        sbc tmp+4
        bcc .t
        cmp #2
        bcs .a
.t      lda #2
.a      asl
        asl
        asl
        asl
        sta my
        jmp P2Pose

P2KLo   .byte <[KBlade-1], <[KShot-1], <[KOrb-1], <[KBolt-1], <[KSpike-1], <[KShield-1]
P2KHi   .byte >[KBlade-1], >[KShot-1], >[KOrb-1], >[KBolt-1], >[KSpike-1], >[KShield-1]
P2Kind  .byte K_BLADE, K_BLADE, K_BLADE, K_BLADE, K_ORB, K_SHIELD, K_DASH
        .byte K_SHOT, K_BOLT, K_SPIKE, K_BOOST
P2AtkT  .byte  18,    38,  ORB_FLY, 24, 18,    SHIELD_T
P2Lock  .byte  6,     33,  63,     19,  1,     63
P2Sfx   .byte  SFX_SLASH, SFX_SHOOT, SFX_SHOOT, SFX_SHOOT, SFX_KILL, SFX_GEST

VsHits:
        SUBROUTINE
        jsr M1Hits
        bcs .x
        bit envHM
        bvc .n1
        jsr P1Shld
        bcs .n1
        jsr P2Open
        bcc .n1
        lda tmp+3
        ora #2
        sta tmp+3
.n1     lda envHM
        and #$20
        beq .n3
        lda evx
        and #$1F
        tax
        lda hstate
        cmp #HS_DASH
        bne .p2d
        txa
        bne .n3
        jsr P2Open
        bcc .n3
        lda tmp+3
        ora #2
        sta tmp+3
        bne .n3
.p2d    txa
        beq .n3
        jsr P1Open
        bcc .n3
        lda tmp+3
        ora #1
        sta tmp+3
.n3     jmp VsKills
.x      rts

GhostHits:
        SUBROUTINE
        jsr M1Hits
        bcs .x
        lda seed+1
        and #$38
        beq .k
        bit CXPPMM
        bpl .k
        bit envHM
        bvs .k
        lda hstate
        cmp #HS_DASH
        beq .k
        jsr P1Open
        bcc .k
        lda tmp+3
        ora #1
        sta tmp+3
.k      jsr VsKills
        lda estate
        cmp #ES_SPAWN
        bcc .p1
        lda my
        beq .p1
        bit CXM1P
        bvc .p1
        ldy #1
        jmp Capture
.p1     lda hstate
        cmp #HS_DEAD
        beq .x
        bit envHM
        bvs .c1
        bit CXPPMM
        bpl .x
        lda hstate
        cmp #HS_DASH
        bne .x
.c1     ldy #0
        jmp Capture
.x      rts

M1Hits:
        SUBROUTINE
        lda #0
        sta tmp+3
        lda hstate
        cmp #HS_DEAD
        beq .no
        bit envHM
        bpl .m1
        lda bttl
        beq .m1
        jsr P1Shld
        bcs .pk
        lda #0
        sta bttl
.pk     lda #0
        sta my
        lda #$4A
        sta epat
        SFX SFX_SLASH
        sec
        rts
.m1     jsr P2Cut
        bcs .h
        lda my
        beq .no
        bit CXM1P
        bpl .no
.h      jsr P1Open
        bcc .no
        inc tmp+3
.no     clc
        rts

P2Cut:
        SUBROUTINE
        lda boostT
        and #BST_GO2
        bne .on
        lda boostT
        and #7
        tax
        lda epat
        and #$7F
        ldy #16
        cpx #K_SPIKE
        beq .t
        cpx #K_BLADE
        bne .no
        ldy #6
        sec
        sbc #P2_CUT0-1
.t      sty tmp
        sec
        sbc #1
        cmp tmp
        bcs .no
.on     lda hy
        sec
        sbc ey
        clc
        adc #28
        cmp #49
        bcs .no
        lda hx
        sec
        sbc ex
        bcs .p
        eor #$FF
        adc #1
.p      sta tmp
        lda boostT
        and #BST_GO2
        beq .f
        lda hx
        cmp ex
        ror
        eor evx
        bmi .f
        lda tmp
        cmp #8
        bcs .no
        bcc .y
.f      lda tmp
        cmp #24
        bcs .no
.y      sec
        rts
.no     clc
        rts

P1Open:
        SUBROUTINE
        lda mvx
        bne .no
        lda hstate
        bmi .no
        cmp #HS_DEAD
        beq .no
        cmp #HS_DASH
        bne .yes
        lda caps
        and #VSB_HAN
        bne .no
        lda htimer
        cmp #DASH_INV+1
        bcs .no
.yes    jsr P1Shld
        bcc .y
        lda hx
        cmp ex
        ror
        eor hflags
        bpl .no
.y      sec
        rts
.no     clc
        rts

P1Shld: lda form
        cmp #F_BANSHEE
        bne .no
        lda bttl
        cmp #$C0+SHIELD_OFF
        rts

P2Open:
        SUBROUTINE
        lda boostT
        and #BST_GO2
        bne .no
        lda boostT
        and #7
        cmp #K_SHIELD
        bne .o
        lda epat
        and #$3F
        cmp #SHIELD_OFF
        bcs .no
.o
        lda estate
        cmp #ES_MOVE
        rts
.no     clc
        rts

VsKills:
        SUBROUTINE
        lda tmp+3
        bne .k
        rts
.k      lsr
        bcc .k2
        dec cleared
        ldx #1
        jsr VsPoint
        lda #0
        sta form
        sta caps
        sta mvx
        jsr KillHero
.k2     lda tmp+3
        and #2
        beq OverChk
        lda cleared
        sec
        sbc #$10
        sta cleared
        ldx #0
        jsr VsPoint
        lda #ES_DYING
        sta estate
        lda #0
        sta etimer
        sta my
        sta evx
        sta epat
        sta mapPos
        sta caps+1
        lda hitstop
        cmp #3
        bcs .h
        lda #3
        sta hitstop
.h      lda #2
        sta flash
        SFX SFX_KILL
OverChk lda cleared
        and #$0F
        beq .o
        lda cleared
        cmp #$10
        bcs .x
.o      lda #0
        sta ehp
        sta seed+1
.x      rts

VsPoint:
        SUBROUTINE
        sed
        clc
        lda score,x
        adc #1
        bcs .x
        sta score,x
.x      cld
        rts

Capture:
        SUBROUTINE
        lda seed+1
        and #7
        tax
        lda VsPool,x
        tax
        lda VsBit4,x
        ora caps,y
        sta caps,y
        txa
        cpy #0
        bne .p2
        sta form
        lda #0
        sta bttl
        beq .c
.p2     sta mapPos
        lda #0
        sta epat
        sta my
.c      lda #0
        sta seed+1
        lda #4
        sta flash
        SFX SFX_GEST
        rts

VsPool  .byte F_ANGEL, F_POLTER, F_BANSHEE, F_ONI, F_DEMON, F_YOKAI
        .byte F_HANTU, F_RAIJU

VsOver:
        SUBROUTINE
        lda #0
        sta my
        lda ehp
        cmp #60
        bcs .f
        inc ehp
        jmp VsDone
.f      lda INPT4
        and INPT5
        bmi .d
        lda #0
        sta form
        sta oy
        sta ox
        sta mvx
        sta btn
        JMPBANK HUDBANK, Menu
.d      jmp VsDone
