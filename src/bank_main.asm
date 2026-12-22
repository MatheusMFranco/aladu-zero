        ORG $7000
        RORG $F000

Start:
        CLEAN_START
        JMPBANK HUDBANK, MenuBoot

MainLoop:
        VERTICAL_SYNC
        lda #VBLANK_T
        sta TIM64T
        inc frame
        lda hitstop
        beq .vb
        dec hitstop
.vb     JMPKB DispVblank

SetupFrame:
        lda hitstop
        bne .frozen
        jsr UpdateBall
.frozen
SetupDraw:
        jsr KernelSetup
        JMPBANK LOGICBANK, PostSetup

Overscan:
        jsr Collisions
        lda hitstop
        bne .os
        jsr ReadInput
        jsr HeroControl
.os     lda mode
        and #MD_VS
        beq .env
        JMPKB DispOverscan
.env    JMPBANK HUDBANK, Env
Overscan2:
        JMPBANK MAPBANK, MapUpdate

EndFrame:
.w      bit TIMINT
        bpl .w
        jmp MainLoop

ReadInput:
        SUBROUTINE
        lda joy
        sta joyPrev
        lda SWCHA
        ora #$0F
        sta joy
        lda btn
        lsr
        and #$40
        sta btn
        lda INPT4
        bmi .nf
        lda btn
        ora #$80
        sta btn
.nf     rts

HeroControl:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        bcc .alive
        rts
.alive  lda mode
        and #~MD_SPLAT
        sta mode
        lda htimer
        beq .nt
        dec htimer
        bne .nt
        lda hstate
        cmp #HS_DASH
        bne .endst
        bit hflags
        bvs .endst
        lda hflags
        ora #HF_MOM
        sta hflags
.endst  lda #HS_NORMAL
        sta hstate
.nt     lda hstate
        cmp #HS_DASH
        beq .nb2
        lda hflags
        and #~HF_GHOST
        sta hflags
.nb2    bit hflags
        bvc .air
        lda hflags
        and #~[HF_DJ|HF_MOM]
        sta hflags
        lda mode
        and #~MD_CATA
        sta mode
.air    lda mode
        and #MD_CATA
        beq .ctl
        rts
.ctl    lda bttl
        cmp #$C0
        bcc .ctf
        lda form
        cmp #F_HANTU
        bne .ctf
        lda hflags
        ora #HF_CROUCH
        sta hflags
        lda #0
        sta hvx
        rts
.ctf    jsr Gestures
        jsr AttackButton
        lda hflags
        and #HF_FLY
        beq .nofly
        lda meter
        bne .fl
        lda hflags
        and #~HF_FLY
        sta hflags
        jmp .nofly
.fl     lda frame
        and #7
        bne .fv
        dec meter
.fv     ldx #0
        lda joy
        and #$10
        bne .fd
        ldx #[256-FLY_V]
.fd     lda joy
        and #$20
        bne .fs
        ldx #FLY_V
.fs     stx hvy
.nofly
        lda hstate
        asl
        cmp #HS_DASH*2
        bne .walk
        lda #0
        sta hvy
        lda #DASH_V
        bit hflags
        bpl .dr
        lda #[256-DASH_V]
.dr     sta hvx
        rts
.walk   lda hflags
        and #~HF_CROUCH
        sta hflags
        lda joy
        and #$20
        bne .nocr
        bit hflags
        bvc .nocr
        lda hflags
        ora #HF_CROUCH
        sta hflags
        lda gtimer
        cmp #$80+DOWN_HOLD
        bcc .crx
        lda hy
        cmp #150
        bcs .crx
        lda meter
        beq .crx
        ldx #F_PHANTOM
        jsr HasPower
        beq .crx
        lda hflags
        ora #HF_GHOST
        sta hflags
.crx    jmp .fric
.nocr   ldy #WALK_MAX
        lda mode
        and #MD_VS
        bne .fu
        lda meter
        cmp #16
        bne .m1
.fu     ldx #F_DEMON
        jsr HasPower
        beq .m1
        ldy #RAGE_MAX
.m1     lda hflags
        and #HF_MOM
        beq .m2
        ldy #DASH_V
.m2     sty tmp+2
        lda joy
        bmi .tryL
        lda hflags
        and #~HF_LEFT
        sta hflags
        lda hvx
        clc
        adc #WALK_ACC
        bmi .rs
        cmp tmp+2
        bcc .rs
        lda tmp+2
.rs     sta hvx
        rts
.tryL   lda joy
        and #$40
        bne .fric
        lda hflags
        ora #HF_LEFT
        sta hflags
        lda #0
        sec
        sbc tmp+2
        sta tmp+2
        lda hvx
        sec
        sbc #WALK_ACC
        bpl .ls
        cmp tmp+2
        bcs .ls
        lda tmp+2
.ls     sta hvx
        rts
.fric   ldy #4
        bit hflags
        bvs .f1
        ldy #1
.f1     sty tmp+2
        lda hvx
        beq .fx
        bmi .fneg
        sec
        sbc tmp+2
        bpl .fset
        lda #0
        beq .fset
.fneg   clc
        adc tmp+2
        bmi .fset
        lda #0
.fset   sta hvx
.fx     rts

Gestures:
        SUBROUTINE
        lda gstate
        and #3
        cmp #2
        bne .inc
        lda joy
        ora joyPrev
        and #$20
        bne .inc
        ldx gtimer
        bmi .h
        ldx #$7F
.h      inx
        beq .nores
        bne .gt
.inc    ldx gtimer
        bmi .rel
        inx
        bpl .gt
        bmi .nores
.rel    ldx #0
.gt     stx gtimer
.nores  lda joyPrev
        and #$F0
        sta tmp
        lda joy
        eor #$F0
        and tmp
        bne .press
        rts
.press  ldx #3
        lsr
        lsr
        lsr
        lsr
.bit    lsr
        bcs .got
        dex
        bne .bit
.got    stx tmp
        lda gstate
        and #3
        cmp tmp
        bne .first
        lda gtimer
        cmp #GEST_WIN+1
        bcs .first
        lda gstate
        and #$30
        cpx #2
        bne .t3
        cmp #$20
        beq .first
.t3     cmp #$30
        beq .first
        lda gstate
        clc
        adc #$10
        bne .store
.first  lda tmp
        ora #$10
.store  sta gstate
        lda #0
        sta gtimer
        lda gstate
        lsr
        lsr
        lsr
        lsr
        and #3
        sta tmp+1
        lda tmp
        lsr
        beq GSide
        bcc .dn
        jmp GUp
.dn     lda tmp+1
        cmp #2
        bne .x
        bit hflags
        bvs .sw
        lda hflags
        and #HF_FLY
        beq .x
        eor hflags
        sta hflags
        lda #SFX_GEST
        jmp Sfx
.sw     jmp SwitchForm
.x      rts

GSide:
        SUBROUTINE
        ldy tmp+1
        cpy #2
        bne .b
        ldx #F_ONI
        jsr HasPower
        beq .x
        lda #DASH_COST
        jsr Spend
        bcc .no
DashGo  ldx #DASH_T
        ldy #SFX_DASH
        lda #HS_DASH
        bne .go
.b      cpy #3
        bne .x
        ldx #F_RAIJU
        jsr HasPower
        beq .x
        jsr SpendBoost
        bcc .no
BoostGo ldy #SFX_BOOST
        ldx #$0C
        lda #HS_BOOST
.go     stx htimer
        sta hstate
        sty sfx
        lda #0
        sta sfxT
        sta hvy
        asl hflags
        lsr tmp
        ror hflags
        jmp Kick
.no     lda #SFX_DENY
        jmp Sfx
.x      rts

SpendBoost:
        SUBROUTINE
        lda mode
        and #MD_VS
        beq .st
        lda boostT
        asl
        bcc .x
        lsr
        sta boostT
        sec
.x      rts
.st     lda #BOOST_COST
Spend:
        SUBROUTINE
        sta tmp+2
        lda mode
        and #MD_VS
        bne .ok
        lda meter
        cmp tmp+2
        bcc .x
        sbc tmp+2
        sta meter
.ok     sec
.x      rts

GUp:
        SUBROUTINE
        bit hflags
        bvc .air
        lda #JUMP_V
        sta hvy
        lda hflags
        and #~HF_GROUND
        sta hflags
.jmp    jsr KeepDash
        lda #SFX_JUMP
        jmp Sfx
.air    lda hflags
        and #HF_FLY
        bne .x
        lda tmp+1
        cmp #3
        bne .dj
        ldx #F_ANGEL
        jsr HasPower
        beq .dj
        lda meter
        beq .dj
        lda hflags
        ora #HF_FLY
        sta hflags
        lda #0
        sta hvy
        lda #SFX_GEST
        jsr Sfx
        jmp Kick
.dj     lda hflags
        and #HF_DJ
        bne .x
        lda hflags
        ora #HF_DJ
        sta hflags
        lda #JUMP_V2
        sta hvy
        bne .jmp
.x      rts

KeepDash:
        SUBROUTINE
        lda hstate
        cmp #HS_DASH
        bne .x
        lda #HS_NORMAL
        sta hstate
        sta htimer
        lda hflags
        ora #HF_MOM
        sta hflags
.x      rts

Kick:   lda scarfV
        clc
        adc #24
        sta scarfV
        rts

SwitchForm:
        SUBROUTINE
        jsr IsVs
        beq .st
        lda caps
        jmp .t
.st     lda powers
        ora powers+1
.t      beq .no
        lda form
        sta tmp+5
        ldx form
.lp     inx
        cpx #11
        bcc .ok
        ldx #0
        beq .got
.ok     jsr HasPower
        beq .lp
.got    cpx tmp+5
        beq .no
        jsr FormSet
        lda #SFX_GEST
        jsr Sfx
        jmp Kick
.no     lda #SFX_DENY
        jmp Sfx

FormSet:
        SUBROUTINE
        stx form
        jsr IsVs
        bne .v
        sta oy
.v      lda #0
        sta bttl
        cpx #F_WRAITH
        beq .x
        lda mode
        and #~MD_INV
        sta mode
.x      rts

HasPower:
        SUBROUTINE
        lda mode
        and #MD_VS
        bne .v
        lda PowBit,x
        cpx #9
        bcs .hi
        and powers
        rts
.hi     and powers+1
        rts
.v      lda VsBit,x
        and caps
        rts
PowBit  .byte $00,$01,$02,$04,$08,$10,$20,$40,$80,$01,$02
VsBit   .byte 0, VSB_ANGEL, 0, 0, VSB_POL, VSB_BAN, VSB_ONI, VSB_DEM
        .byte VSB_YOK, VSB_HAN, VSB_RAI

AttackButton:
        SUBROUTINE
        lda btn
        and #$C0
        cmp #$80
        bne .x
        lda joy
        and #$20
        bne .nu
        bit powers+1
        bpl .nu
        lda meter
        cmp #16
        bcc .nu
        lda estate
        cmp #ES_MOVE
        bcc .nu
        lda #0
        sta meter
        sta my
        lda #ULT_FLASH
        sta flash
        jmp KillEnemy
.nu     lda form
        cmp #F_POLTER
        beq .go
        lda bttl
        bne .x
.go     lda form
        asl
        tax
        lda AtkJmp+1,x
        pha
        lda AtkJmp,x
        pha
.x      rts
AtkJmp  .word AtkSlash-1, AtkSlash-1, AtkFlip-1, AtkSlash-1, AtkOrb-1, AtkShield-1
        .word AtkDash-1, AtkShot-1, AtkBolt-1, AtkSpike-1, AtkBoost-1
FormCost .byte 0,  0,  1,  0,  2,  2,  DASH_COST, 1, 2, 2, BOOST_COST

Pay:
        SUBROUTINE
        ldx form
        lda FormCost,x
        jsr Spend
        bcs .x
        pla
        pla
NoPow   ldx #0
        jsr FormSet
        jsr Kick
AtkSlash
        ldx #$88
        lda #SFX_SLASH
AtkSet  stx bttl
        jmp Sfx
.x      rts

AtkShield:
        SUBROUTINE
        jsr IsVs
        beq AtkSlash
        jsr Pay
        ldx #$C0+SHIELD_T
        lda #SFX_GEST
        bne AtkSet
AtkSpike:
        bit hflags
        bvc AtkSlash
        jsr Pay
        ldx #$C0+SPIKE_T
        lda #SFX_KILL
        bne AtkSet

AtkDash:
        SUBROUTINE
        lda hstate
        bne AtkR
        jsr Pay
        jsr Facing
        jmp DashGo
AtkBoost:
        lda hstate
        bne AtkR
        jsr SpendBoost
        bcs .go
        jsr IsVs
        beq NoPow
        bne AtkSlash
.go     jsr Facing
        jmp BoostGo
Facing  lda hflags
        asl
        lda #0
        rol
        sta tmp
AtkR    rts

AtkFlip:
        SUBROUTINE
        bit mode
        bvc .pay
        bit hflags
        bvc AtkR
        bvs .go
.pay    jsr Pay
.go     lda mode
        eor #MD_INV
        sta mode
        lda #0
        sta hvy
        sta hyf
        lda hflags
        and #~[HF_GROUND|HF_CROUCH|HF_FLY]
        sta hflags
        lda #SFX_GEST
        jmp Sfx

AtkShot:
        SUBROUTINE
        jsr Pay
        lda #38
        bit hflags
        bpl .r
        ora #$40
.r      sta bttl
        jmp BallPut

AtkOrb:
        SUBROUTINE
        lda bttl
        and #$3F
        cmp #ORB_FLY
        bcs AtkR
        jsr Pay
        jsr IsVs
        bne .new
        lda bttl
        beq .clr
        lda bx
        sta ox
        lda by
.clr    sta oy
.new    lda joy
        and #$10
        bne .h
        lda #ORB_UP+2
        bne .d
.h      jsr OrbRnd
.d      bit hflags
        bpl .r
        ora #$40
.r      sta bttl
BallPut lda hy
        sec
        sbc #13
        sta by
        lda #9
        bit hflags
        bpl .p
        lda #256-9
.p      clc
        adc hx
        sta bx
        lda #SFX_SHOOT
        jmp Sfx

OrbRnd  lda rng
        eor frame
        eor hx
        and #7
        clc
        adc #ORB_FLY
        rts

AtkBolt:
        SUBROUTINE
        jsr Pay
        ldy #10
        jsr IsVs
        beq .st
        ldy #24
        lda ex
        bit seed+1
        bvc .v
        lda ox
.v      clc
        adc #3
        bne .s
.st     lda estate
        cmp #ES_MOVE
        bcc .front
        lda etype
        ldx #4
        cmp #3
        bcc .c
        ldx #16
        cmp #6
        bcc .c
        ldx #8
.c      stx tmp
        lda ex
        clc
        adc tmp
        bne .s
.front  lda hx
        clc
        adc #20
        bit hflags
        bpl .s
        sec
        sbc #36
        bcs .s
        lda #2
.s      sta bx
        sty bttl
        lda #SFX_SHOOT
        jmp Sfx

StreakY .byte 8, 16
StreakSz .byte $00, $10, $20, $30

UpdateBall:
        SUBROUTINE
        ldx form
        lda bttl
        beq .x
        bmi .dec
        cpx #F_POLTER
        beq OrbUpdate
.dec    sec
        sbc #1
        sta bttl
        and #$3F
        bne .al
        sta bttl
.x      rts
.al     bit bttl
        bmi .x
        cpx #F_YOKAI
        beq .bolt
        lda #4
        bit bttl
        bvc .rt
        lda #256-4
.rt     clc
        adc bx
        sta bx
        cmp #150
        bcc .x
        lda #0
        sta bttl
        rts
.bolt   cmp #10
        bcc .b
        lda #10
.b      tay
        lda BoltY,y
        sta by
        rts
BoltY   .byte 160, 160, 160, 144, 128, 112, 96, 80, 64, 48, 32

OrbUpdate:
        SUBROUTINE
        lda frame
        and #3
        bne .mv
        dec bttl
        lda bttl
        and #$3F
        bne .al
        sta bttl
        jsr IsVs
        bne .x
        sta oy
        rts
.al     cmp #ORB_UP-1
        bne .mv
        jsr OrbRnd
        jsr .set
.mv     lda bttl
        and #$3F
        cmp #ORB_FLY
        bcc .hover
        cmp #ORB_UP
        bcc .h
        lda by
        sec
        sbc #3
        cmp #28
        bcc .end
        sta by
.h      lda #3
        bit bttl
        bvc .rt
        lda #256-3
.rt     clc
        adc bx
        cmp #150
        bcs .end
        sta bx
        rts
.end    lda #ORB_FLY-1
.set    sta tmp
        lda bttl
        and #$C0
        ora tmp
        sta bttl
        rts
.hover  jsr IsVs
        bne .x
        lda oy
        beq .x
        ldx bx
        ldy by
        sta by
        lda ox
        sta bx
        stx ox
        sty oy
.x      rts
IsVs    lda mode
        and #MD_VS
        rts

WinBottom:
        SUBROUTINE
        lsr
        sta tmp+5
        lda #79
        sec
        sbc tmp+5
        bcs .a
        lda #0
.a      cmp #65
        bcc .b
        lda #64
.b      rts

SplatSize:
        SUBROUTINE
        ldy #0
        lda hstate
        cmp #HS_DEAD
        bne .no
        lda mode
        and #MD_SPLAT
        beq .no
        iny
        lda htimer
        cmp #6
        lda #$35
        bcc .x
        lda #$37
.x      rts
.no     lda #0
        rts

RunPtr:
        SUBROUTINE
        cmp #192
        bcc .in
        lda #<RunOff
        bcs .st
.in     lsr
        clc
        adc #<[Run2Base-79]
.st     sta 0,x
        lda #>Run2Base
        sta 1,x
        rts
        IF >RunOff != >Run2Base
        ECHO "RunOff and Run2Base must share a page"
        ERR
        ENDIF

KernelSetup:
        SUBROUTINE
        ldx hframe
        lda hy
        cpx #FR_RUN4
        bne .bob
        sbc #2
.bob    jsr WinBottom
        sta tmp
        lda HeroFrameLo,x
        sec
        sbc tmp
        sta gfx0
        lda HeroFrameHi,x
        sbc #0
        sta gfx0+1
        lda #<[MaskBase+3]
        sec
        sbc tmp
        sta mask0
        lda #>[MaskBase+3]
        sbc #0
        sta mask0+1
        lda #<RunOff
        sta hm0
        lda #>RunOff
        sta hm0+1
        lda btn
        lsr
        bcs .hid
        lda hstate
        cmp #HS_DEAD
        bne .scarf
        lda htimer
        cmp #24
        bcc .nos
.hid    lda #<RunOff
        sta gfx0
        lda #>RunOff
        sta gfx0+1
.nos    lda #<RunOff
        sta c0
        lda #>RunOff
        sta c0+1
        lda hx
        jmp .m0
.scarf  lda hstate
        cmp #HS_CHARGE
        bne .scv
        lda scarfPh
        clc
        adc #<ChakraC0
        sec
        sbc tmp
        sta c0
        lda #>ChakraC0
        sta c0+1
        lda scarfT
        jmp .m0
.scv    bit mode
        bvc .sc2
        lda ScarfC0Lo+F_WRAITH
        clc
        adc #2
        sec
        sbc tmp
        sta c0
        lda ScarfC0Hi+F_WRAITH
        sbc #0
        sta c0+1
        lda hx
        adc #1
        bne .m0
.collar   lda hx
        jmp .m0
.sc2    ldx form
        lda ScarfC0Lo,x
        sec
        sbc tmp
        sta c0
        lda ScarfC0Hi,x
        sbc #0
        sta c0+1
        lda scarfPh
        lsr
        lsr
        lsr
        and #7
        sta tmp+3
        ldx #0
        lda scarfT
        clc
        adc #64
        cmp #48
        bcc .fit
        inx
        cmp #80
        bcc .fit
        inx
.fit    stx tmp+1
        lda hx
        bit hflags
        bmi .fl
        cmp ScarfMinX,x
        bcs .fok
        bcc .shr
.fl     cmp ScarfMaxX,x
        bcc .fok
.shr    txa
        beq .collar
        ldx #0
        beq .fit
.fok
        lda tmp+1
        asl
        bit hflags
        bpl .r
        ora #1
.r      sta tmp+2
        tax
        lda tmp+3
        clc
        adc ScarfHMLo,x
        sec
        sbc tmp
        sta hm0
        lda ScarfHMHi,x
        sbc #0
        sta hm0+1
        lda tmp+2
        asl
        asl
        asl
        ora tmp+3
        tax
        lda ScarfOffset,x
        clc
        adc hx
        bcs .s160
        cmp #160
        bcc .m0
.s160   sbc #160
.m0     ldx #2
        jsr PosObject
        lda estate
        beq .ck
        lda frame
        lsr
        bcs .enj
        bit seed+1
        bvc .ck
        lda mode
        and #MD_VS
        bne .enj
.ck     jsr SlashAura
        bcc .ck2
        sta tmp+2
        lda hflags
        sta tmp+1
        ldy hy
        lda hx
        jmp .cut
.enj    jmp .ene
.ck2    lda btn
        and #BT_CUT2
        beq .enj
        lda btn
        asl
        asl
        asl
        asl
        sta tmp+1
        lda btn
        lsr
        lsr
        lsr
        lsr
        and #3
        sta tmp+2
        lda btn
        and #2
        asl
        ora tmp+2
        sta tmp+2
        ldy ey
        lda ex
.cut    ldx tmp+2
        bit tmp+1
        bpl .cr
        sec
        sbc SlashXL,x
        bcs .cm
        lda #0
        beq .cx
.cr     clc
        adc SlashXR,x
.cm     cmp #141
        bcc .cx
        lda #140
.cx     sta tmp+3
        tya
        jsr WinBottom
        sta tmp+4
        ldx tmp+2
        lda SlashLo,x
        sec
        sbc tmp+4
        sta gfx1
        lda SlashHi,x
        sta gfx1+1
        lda #<MaskBase
        sbc tmp+4
        sta mask1
        lda #>MaskBase
        sta mask1+1
        lda tmp+1
        lsr
        lsr
        lsr
        lsr
        sta REFP1
        lda frame
        and #2
        beq .cc
        txa
        clc
        adc #8
        tax
.cc     lda SlashCol,x
        sta COLUP1
        lda #$80
        sta tmp+4
        lda tmp+3
        jmp .px1
.ene    lda ey
        jsr WinBottom
        sta tmp+4
        ldx #<[MaskBase+2]
        lda etype
        cmp #$10
        bcc .m14
        ldx #<MaskBase
        cmp #P2_IDLE
        bcc .m14
        ldx #<[MaskBase+3]
.m14    txa
        sec
        sbc tmp+4
        sta mask1
        lda #>MaskBase
        sbc #0
        sta mask1+1
        ldx zone
        lda PalEN,x
        sta tmp+1
        lda estate
        bne .eon
.eoff0  jmp .eoff
.eon    cmp #ES_SPAWN
        bne .e1
        lda frame
        and #1
        beq .eoff0
        lda ewave
        bne .enorm
        lda etype
        cmp #P2_IDLE
        bcs .enorm
        lda #TVC_AE
        sta tmp+1
        bne .enorm
.e1     cmp #ES_DYING
        bne .e2
        lda PalPF,x
        sta tmp+1
        lda etimer
        lsr
        lsr
        lsr
        cmp #3
        bcc .ec
        lda #2
.ec     tax
        lda CrumbleLo,x
        ldy CrumbleHi,x
        jmp .eptr
.e2     cmp #ES_FROZEN
        bne .e3
        lda #TVC_AE
        sta tmp+1
        bne .enorm
.e3     cmp #ES_MOVE
        bne .e4
        lda etype
        cmp #$12
        bne .enorm
        lda frame
        and #2
        bne .enorm
        jmp .eoff
.e4     cmp #ES_WARN
        bne .enorm
        lda frame
        and #2
        beq .enorm
        lda #TVC_0E
        sta tmp+1
.enorm  lda etype
        cmp #$10
        bcc .reg
        and #$0F
        tax
        lda GuardFrameLo,x
        ldy GuardFrameHi,x
        jmp .eptr
.reg    cmp #3
        bcc .reg2
        jmp TrapGfx
.reg2   jsr GetKB
        lda KB6,x
        sta tmp+2
        lda frame
        lsr
        lsr
        lsr
        and #1
        ora tmp+2
        sta tmp+2
        lda etype
        asl
        clc
        adc tmp+2
        tax
        lda EnemyFrameLo,x
        ldy EnemyFrameHi,x
        jmp .eptr
.eoff   lda #<RunOff
        sta gfx1
        lda #>RunOff
        sta gfx1+1
        jmp .eset
KSTrapRet
.eptr   sec
        sbc tmp+4
        sta gfx1
        tya
        sbc #0
        sta gfx1+1
.eset   lda tmp+1
        sta COLUP1
        lda etype
        cmp #P2_IDLE
        lda #0
        sta tmp+3
        lda ewave
        bcs .p2f
        lda ex
        cmp hx
        lda #0
        bcc .ef
        lda #8
        .byte $2C
.p2f    lsr
        lsr
.ef     sta REFP1
        lda estate
        cmp #ES_WARN
        bne .nsh
        lda frame
        lsr
        and #1
        sta tmp+3
.nsh    lda ex
        clc
        adc tmp+3
.px1    ldx #1
        jsr PosObject
        ldy #$80
        ldx #m1p
        lda btn
        and #BT_CUT2
        beq .m1a
        lda frame
        lsr
        bcs .m1b
.m1a    lda my
        bne .m1
        lda btn
        and #$3C
        beq .m1b
        asl
        eor #$80
        tay
        and #BT_CUT2*2
        bne .m1b
        lda ey
        sbc #VS_NECK-1
        bne .m1r
.m1b    lda #<RunOff
        sta m1p
        lda #>RunOff
        sta m1p+1
        jmp .m1d
.m1     lda btn
        and #BT_CUT2|2
        cmp #2
        bne .m1s
        lda my
        jsr MaskPtr
        jmp .m1d
.m1s    lda my
.m1r    jsr RunPtr
.m1d    sty tmp+3
        lda bttl
        beq .nob
        bmi .bloff
        lda form
        cmp #F_YOKAI
        bne .bl2
        lda by
        ldx #blp
        jsr MaskPtr
        jmp .bld
.nob    lda hstate
        asl
        cmp #HS_DASH*2
        bne .bloff
        bit hflags
        bmi .sr
        lda hx
        sec
        sbc #10
        jmp .sxx
.sr     lda hx
        clc
        adc #10
.sxx    sta bx
        lda frame
        and #1
        tay
        lda hy
        sec
        sbc StreakY,y
        sta by
        jmp .bl2
.bloff  lda envHM
        bne .bld
        lda #<RunOff
        sta blp
        lda #>RunOff
        sta blp+1
        jmp .bld
.bl2    ldx #blp
        lda by
        jsr RunPtr
.bld
        jsr SplatSize
        and #2
        asl
        asl
        ora #4
        cpy #0
        bne .sp
        tya
.sp     sta tmp
        lda hx
        sec
        sbc tmp
        ldx #0
        jsr PosClip
        lda mx
        ldx #3
        jsr PosObject
        lda bx
        ldx #4
        jsr PosClip
        sta WSYNC
        sta HMOVE
        lda #0
        sta PF0
        sta PF1
        sta PF2
        sta GRP0
        sta GRP1
        sta GRP0
        sta ENAM0
        sta ENAM1
        sta ENABL
        sta COLUP0
        sta VDELP1
        lda #1
        sta VDELP0
        sta VDELBL
        jsr BallSize
        ora #1
        sta CTRLPF
        jsr SplatSize
        bne .n8
        lda #$00
        ldx hstate
        cpx #HS_CHARGE
        beq .n8
        lda #$30
        bit mode
        bvc .n8
        lda #$20
.n8     sta NUSIZ0
        bit tmp+4
        bmi .n2x
        ldx #$20
        lda etype
        cmp #3
        bcc .n1
        ldx #$27
        cmp #6
        bcc .n1
        ldx #$30
        cmp #P2_IDLE
        bcs .n1
.n2x    ldx #$25
        lda mode
        and #MD_VS
        beq .n1
        ldx #$35
.n1     stx NUSIZ1
        lda hflags
        lsr
        lsr
        lsr
        lsr
        sta REFP0
        ldx zone
        lda PalPF,x
        ldy flash
        beq .bk
        dec flash
        lda #0
.bk     sta COLUPF
        lda #$80
        sta HMP0
        sta HMP1
        sta HMM0
        sta HMBL
        lda tmp+3
        sta HMM1
        sta CXCLR
        rts

SlashLo .byte <Slash0, <Slash1, <Slash2, <Slash1
        .byte <[Spike+SPIKE_K], <[Spike+SPIKE_K/2], <Spike, <Slash1, <AuraGfx
SlashHi .byte >Slash0, >Slash1, >Slash2, >Slash1
        .byte >[Spike+SPIKE_K], >[Spike+SPIKE_K/2], >Spike, >Slash1, >AuraGfx
SlashXR .byte 7, 7, 7, 7, 256+7-SPIKE_K, 7-SPIKE_K/2, 7, 7, 256-4
SlashXL .byte 17, 17, 17, 17, 17-SPIKE_K, 17-SPIKE_K/2, 17, 17, 4
SlashCol .byte TVC_0E, TVC_0E, TVC_0E, TVC_0E, TVC_04, TVC_04, TVC_04, TVC_5A
        .byte $0E, $0E, $0E, $9C, $04, $04, $04, $58, $5A

Sfx     sta sfx
        lda #0
        sta sfxT
        rts

SlashOn:
        SUBROUTINE
        lda #3
        bit hstate
        bmi .y
        lda bttl
        bpl SlashNo
        cmp #$C0
        bcs .sp
        lda #$85
        adc #1
        sbc bttl
        cmp #6
        bcs SlashNo
        lsr
.y      sec
.x      rts
.sp     lda form
        cmp #F_HANTU
        beq .h
        lda bttl
        cmp #$C0+SHIELD_OFF
        lda #7
        rts
.h      lda bttl
        and #$1F
        lsr
        tax
        lda SpikePh,x
        sec
        rts
SpikePh .byte 4, 5, 6, 6, 6, 6, 5, 4, 4
SlashNo clc
        rts

AuraOn  lda mode
        and #MD_VS
        bne SlashNo
        bit wallp
        bvc SlashNo
        sec
        rts

SlashAura:
        jsr SlashOn
        bcs .r
        jsr AuraOn
        lda #8
.r      rts

SlashBox:
        SUBROUTINE
        sec
        sbc hy
        clc
        adc #28
        cmp tmp+2
        bcs SlashNo
        sty tmp
        txa
        sec
        sbc hx
        bit hflags
        bpl .r
        clc
        adc tmp
        eor #$FF
        clc
        adc #9
.r      clc
        adc tmp
        sec
        sbc #5
        sta tmp+1
        lda tmp
        clc
        adc #18
        cmp tmp+1
        rts

MaskPtr:
        SUBROUTINE
        cmp #32
        bcs .ok
        lda #32
.ok     cmp #160
        bcc .ok2
        lda #159
.ok2    lsr
        clc
        adc #<[MaskBase-79]
        sta 0,x
        lda #>[MaskBase-79]
        adc #0
        sta 1,x
        rts

BallSize:
        SUBROUTINE
        lda bttl
        beq .dash
        lda #$30
        ldx form
        cpx #F_YOKAI
        bne .r
        lda #$20
.r      rts
.dash   lda envHM
        bne .r
        lda htimer
        lsr
        lsr
        and #3
        tax
        lda StreakSz,x
        rts

TrapGfx:
        SUBROUTINE
        ldx zone
        lda etype
        cmp #6
        bne .tr
        lda PalPF,x
        sec
        sbc #2
        sta tmp+1
        lda #<[MaskBase+2]
        ldy #>[MaskBase+2]
        jmp KSTrapRet
.tr     lda estate
        cmp #ES_WARN
        beq .c2
        cmp #ES_ATTACK
        beq .c2
        lda PalPF,x
        sta tmp+1
.c2     jsr GetKB
        lda KB4,x
        sta tmp+2
        ldy #0
        lda etype
        cmp #5
        bne .n5
        lda estate
        cmp #ES_ATTACK
        bne .f
        ldy #3
        bne .f
.n5     cmp #4
        bne .it
        lda estate
        cmp #ES_ATTACK
        bcs .f
        lda ey
        cmp #TSURU_Y+1
        bcs .f
        ldy #2
        bne .f
.it     lda frame
        and #$7F
        cmp #6
        bcs .f
        ldy #1
.f      tya
        clc
        adc tmp+2
        tax
        lda SlabLo,x
        ldy SlabHi,x
        jmp KSTrapRet

PosClip cmp #151
        bcc PosObject
        cmp #208
        lda #150
        bcc PosObject
        lda #0
PosObject:
        SUBROUTINE
        sta WSYNC
        sec
.d15    sbc #15
        bcs .d15
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0,x
        sta RESP0,x
        rts

GetKB:
        SUBROUTINE
        lda room
        and #$7F
        ldx #0
        cmp #6
        bcc .x
        inx
        cmp #12
        bcc .x
        ldx #5
        cmp #18
        bcc .x
        ldx #2
.x      rts
KB6     .byte 0, 6, 0, 0, 0, 12
KB4     .byte 0, 4, 0, 0, 0, 8

Collisions:
        SUBROUTINE
        lda mode
        and #MD_VS
        beq .st
        ldx #0
        lda hstate
        cmp #HS_DEAD
        beq .vx
        jsr Touch
        bcc .nt
        ldx #$20
.nt     txa
        asl
        asl
        sta tmp+4
        jsr HitP1
        ror tmp+4
        jsr HitM1
        ror tmp+4
        ldx tmp+4
.vx     stx envHM
        rts
.st     lda estate
        cmp #ES_MOVE
        bcc .nolethal
        jsr HitP1
        bcc .nobl
        jsr BallHit
        jmp .nolethal
.nobl   bit CXPPMM
        bpl .nolethal
        jsr Body
        bcc .nolethal
        lda hstate
        cmp #HS_DASH
        bne .hurt
        jsr KillEnemy
        jmp .nolethal
.hurt   lda etype
        cmp #3
        bcc .h2
        cmp #5
        beq .nolethal
        cmp #6
        beq .nolethal
        bcs .h2
        lda estate
        cmp #ES_ATTACK
        bne .nolethal
        lda hflags
        and #HF_RIDE
        bne .nolethal
        lda powers
        and #PW_ONI
        beq .h2
        lda #ES_REST
        sta estate
        lda #90
        sta etimer
        bne .nolethal
.h2     jsr HurtHero
.nolethal
        lda my
        beq .x
        lda mvx
        clc
        adc #REFL_V-1
        cmp #REFL_V*2-1
        bcs .refl
        jsr HitM1
        bcc .nopar
        lda hstate
        bmi .pk
        lda powers
        and #PW_BANSHEE|PW_POLTER
        beq .nopar
        and #PW_POLTER
        beq .pk
        lda mvx
        beq .pk
        asl
        lda #REFL_V
        bcs .rv
        lda #256-REFL_V
.rv     sta mvx
        bne .ps
.pk     lda #0
        sta my
.ps     lda #SFX_SLASH
        jmp Sfx
.nopar  bit CXM1P
        bpl .x
        jmp HurtHero
.refl   lda frame
        lsr
        bcc .x
        bit CXM1P
        bvc .x
        lda estate
        cmp #ES_MOVE
        bcc .x
        lda #0
        sta my
        jmp KillEnemy
.x      rts

HitP1:
        SUBROUTINE
        lda bttl
        ora hstate
        beq HitNo
        jsr SlashOn
        bcc .ball
        lda #49
        sta tmp+2
        ldx ex
        ldy #8
        lda etype
        cmp #3
        bcc .w
        cmp #P2_IDLE
        bcs .w
        ldy #16
        cmp #6
        bcs .w
        ldy #32
        lda #31
        sta tmp+2
.w      lda ey
        jmp SlashBox
.ball   lda envHM
        bne HitNo
        lda bttl
        beq HitNo
        jsr Seen
        bcc HitNo
        lda CXP1FB
        asl
        asl
        rts
HitNo   clc
        rts

HitM1:
        SUBROUTINE
        lda my
        beq HitNo
        lda bttl
        ora hstate
        beq HitNo
        jsr SlashOn
        bcc .ball
        lda btn
        and #BT_CUT2
        beq .m
        lda tmp+4
        asl
        bcs .x
.m      lda #31
        sta tmp+2
        ldx mx
        ldy #4
        lda my
        jmp SlashBox
.ball   lda CXM1FB
        asl
        asl
.x      rts

Body:
        SUBROUTINE
        lda frame
        lsr
        bcs .r
        jsr SlashAura
        bcc Seen
        clc
.r      rts

Seen:
        SUBROUTINE
        lda btn
        and #BT_CUT2
        beq .y
        lda frame
        lsr
        rts
.y      sec
        rts

Touch:
        SUBROUTINE
        lda CXPPMM
        asl
        bcs Body
        rts

BallHit:
        SUBROUTINE
        lda bttl
        cmp #$C0
        bcc .k
        lda form
        cmp #F_BANSHEE
        beq Push
.k      jmp KillEnemy
Push:   lda etype
        cmp #3
        bcc .e
        cmp #7
        bcc .r
.e      lda #ES_REST
        sta estate
        lda #45
        sta etimer
        lda ex
        cmp hx
        bcc .l
        adc #AURA_PUSH-1
        cmp #140
        bcc .s
        lda #140
        bne .s
.l      sec
        sbc #AURA_PUSH
        cmp #5
        bcs .s
        lda #5
.s      sta ex
        lda #SFX_SLASH
        jmp Sfx
.r      rts

HurtHero:
        SUBROUTINE
        bit wallp
        bvc .h
        bit CXM1P
        bpl Push
        lda #0
        sta my
        rts
.h      lda hstate
        bmi .x
        cmp #HS_DEAD
        beq .x
        cmp #HS_DASH
        bne .die
        ldx #F_HANTU
        jsr HasPower
        bne .x
        lda htimer
        cmp #DASH_INV+1
        bcs .x
.die    lda #HS_DEAD
        sta hstate
        lda #0
        sta htimer
        sta hvx
        sta hvy
        sta bttl
        lda hflags
        and #~HF_FLY
        sta hflags
        lda #5
        sta hitstop
        lda #SFX_DEATH
        jsr Sfx
.x      rts

KillEnemy:
        SUBROUTINE
        lda etype
        cmp #$10
        bcc .die
        dec ehp
        beq .die
        lda ex
        sec
        sbc #12
        lsr
        lsr
        sta pourC
        lda #3
        sta pourN
        ldx #120
        lda hx
        cmp #80
        bcc .far
        ldx #24
.far    stx ex
        lda #ES_SPAWN
        sta estate
        lda #40
        sta etimer
        lda #4
        sta hitstop
        lda #0
        sta bttl
        sta my
        sta evx
        sta evy
        lda #SFX_KILL
        jmp Sfx
.die    lda flash
        bne .fl
        lda #2
        sta flash
.fl     lda #ES_DYING
        sta estate
        lda #0
        sta etimer
        sta evy
        lda #3
        sta hitstop
        lda meter
        clc
        adc #2
        cmp #17
        bcc .m
        lda #16
.m      sta meter
        bit bttl
        bmi .s
        lda form
        cmp #F_DEMON
        beq .s
        cmp #F_POLTER
        beq .s
        lda #0
        sta bttl
.s      lda #SFX_KILL
        jmp Sfx

        include "dispmisc.inc"

MAIN_END
        ECHO "Bank 7: code ends at", MAIN_END

        BANKSTUB 7
