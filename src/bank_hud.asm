        ORG $6000
        RORG $F000

PIP1L   = $02
PIP2L   = $55
PIP2R   = $55
PIP1R   = $02

        MAC PIPLINE
        sta WSYNC
        lda {5}
        ora #{1}
        sta PF1
        lda {5}+1
        ora #{2}
        sta PF2
        lda {5}+2
        ora #{3}
        tax
        lda {5}+3
        ora #{4}
        sta $2D
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        stx PF2
        sta PF1
        lda {6}
        sta GRP0
        lda {7}
        sta GRP1
        ENDM

Hud:
        SUBROUTINE
        lda mode
        and #MD_VS
        beq .story
        jmp HudVs
.story  lda powers
        and #1
        asl
        sta tmp
        lda powers
        lsr
        and #$0F
        tax
        lda Spread2L,x
        sta tmp+1
        lda powers+1
        and #1
        asl
        asl
        asl
        sta tmp+2
        lda powers
        lsr
        lsr
        lsr
        lsr
        lsr
        ora tmp+2
        tax
        lda Spread2R,x
        sta tmp+2
        lda powers+1
        and #2
        sta tmp+3
        ldx meter
        lda MeterPF1,x
        ldy MeterPF2,x
        sta WSYNC
        sta PF1
        sty PF2
        lda #HUD_COLOR
        sta COLUPF
        ldx form
        lda SelPF1L,x
        sta tmp+4
        lda SelPF2L,x
        sta tmp+5
        lda SelPF2R,x
        sta tmp+6
        lda SelPF1R,x
        sta tmp+7
        lda #0
        sta digm
        jsr Digits
        sta WSYNC
        ldx #0
        stx VDELP0
        stx VDELP1
        stx REFP0
        stx NUSIZ0
        stx NUSIZ1
        sta HMCLR
        lda #$10
        sta HMP1
        ldy #6
.pos    dey
        bne .pos
        nop
        lda digm
        sta RESP0
        sta RESP1
        sta WSYNC
        sta HMOVE
        stx PF1
        stx PF2
        stx REFP1
        ldx form
        lda FormColor,x
        sta COLUPF
        ldx #TVC_0E
        lda score+1
        lsr
        bcc .sc
        ldx #TVC_06
.sc     stx COLUP0
        stx COLUP1
        PIPLINE 0, 0, 0, 0, tmp+4, dig, dig+5
        PIPLINE 0, 0, 0, 0, tmp, dig+1, dig+6
        PIPLINE PIP1L, PIP2L, PIP2R, PIP1R, tmp, dig+2, dig+7
        PIPLINE PIP1L, PIP2L, PIP2R, PIP1R, tmp, dig+3, dig+8
        PIPLINE 0, 0, 0, 0, tmp, dig+3, dig+8
        PIPLINE 0, 0, 0, 0, tmp+4, dig+4, dig+9
HudTail sta WSYNC
        lda #2
        sta VBLANK
        ldx #OVERSCAN_T
        lda #0
        sta PF1
        sta PF2
        stx TIM64T
        sta GRP0
        sta GRP1
        jsr ChargeUpdate
        JMPBANK MAINBANK, Overscan

VSL1     = $0A
VSL2     = $55
HudVs:
        SUBROUTINE
        lda cleared
        and #$0F
        tax
        lda VsPipPF1,x
        sta tmp
        lda VsPipPF2,x
        sta tmp+1
        lda cleared
        lsr
        lsr
        lsr
        lsr
        tax
        lda VsPipPF2,x
        sta tmp+2
        lda VsPipPF1,x
        sta tmp+3
        lda tmp
        ora tmp+1
        beq .go
        lda tmp+2
        ora tmp+3
        bne .pip
.go     bit frame
        bvs .pip
        jmp HudGo
.pip    lda #$0F
        sta digm
        jsr Digits
        sta WSYNC
        lda #$03
        sta CTRLPF
        ldx #$05
        stx NUSIZ0
        stx NUSIZ1
        lda #0
        sta VDELP0
        sta VDELP1
        sta.w RESP0
        sta REFP0
        lda #TVC_0E
        nop
        nop
        sta.w COLUP0
        ldy #4
.pos    dey
        bne .pos
        lda.w dig
        sta RESP1
        sta GRP0
        sta WSYNC
        lda scarfT
        sta COLUP1
        lda #0
        sta REFP1
        lda dig+5
        sta GRP1
        sta WSYNC
        ldx #6
.w7     dex
        bne .w7
        lda dig+1
        sta GRP0
        PIPLINE 0, 0, 0, 0, tmp, dig+2, dig+6
        PIPLINE 0, 0, 0, 0, tmp, dig+2, dig+7
        PIPLINE VSL1, VSL2, VSL2, VSL1, tmp, dig+3, dig+7
        PIPLINE VSL1, VSL2, VSL2, VSL1, tmp, dig+4, dig+8
        PIPLINE 0, 0, 0, 0, tmp, dig+4, dig+9
        PIPLINE 0, 0, 0, 0, tmp, dig+4, dig+9
        jmp HudTail
VsPipPF2 .byte $00, $40, $50, $54, $55, $55, $55
VsPipPF1 .byte $00, $00, $00, $00, $00, $02, $0A

        MAC GOLINE
        sta WSYNC
        lda GoPF1L+{1}
        sta PF1
        lda GoPF2L+{1}
        sta PF2
        ldx GoPF2R+{1}
        lda GoPF1R+{1}
        sta $2D
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        stx PF2
        sta PF1
        ENDM
HudGo:
        sta WSYNC
        lda #0
        sta PF1
        sta PF2
        lda #$03
        sta CTRLPF
        ldx #TVC_0E
        lda tmp+2
        ora tmp+3
        beq .w
        ldx scarfT
.w      stx COLUP0
        stx COLUP1
        GOLINE 0
        GOLINE 0
        GOLINE 1
        GOLINE 1
        GOLINE 2
        GOLINE 2
        GOLINE 3
        GOLINE 3
        GOLINE 4
        GOLINE 4
        jmp HudTail
GoPF1L  .byte $EE, $8A, $AE, $AA, $EA
GoPF2L  .byte $75, $17, $37, $15, $75
GoPF2R  .byte $75, $55, $55, $55, $72
GoPF1R  .byte $6E, $A2, $66, $A2, $AE

        IF [* & $FF] > 156
        ALIGN 256
        ENDIF
DigH    .byte $E0,$40,$E0,$E0,$A0,$E0,$E0,$E0,$E0,$E0
        .byte $A0,$C0,$20,$20,$A0,$80,$80,$20,$A0,$A0
        .byte $A0,$40,$E0,$E0,$E0,$E0,$E0,$20,$E0,$E0
        .byte $A0,$40,$80,$20,$20,$20,$A0,$20,$A0,$20
        .byte $E0,$E0,$E0,$E0,$20,$E0,$E0,$20,$E0,$E0
DigL    .byte $0E,$04,$0E,$0E,$0A,$0E,$0E,$0E,$0E,$0E
        .byte $0A,$0C,$02,$02,$0A,$08,$08,$02,$0A,$0A
        .byte $0A,$04,$0E,$0E,$0E,$0E,$0E,$02,$0E,$0E
        .byte $0A,$04,$08,$02,$02,$02,$0A,$02,$0A,$02
        .byte $0E,$0E,$0E,$0E,$02,$0E,$0E,$02,$0E,$0E

dig      = gfx0
digm     = m1p
        MAC DIGROWS
        lda DigH,x
        ora DigL,y
        sta {1}
        lda DigH+10,x
        ora DigL+10,y
        sta {1}+1
        lda DigH+20,x
        ora DigL+20,y
        sta {1}+2
        lda DigH+30,x
        ora DigL+30,y
        sta {1}+3
        lda DigH+40,x
        ora DigL+40,y
        sta {1}+4
        ENDM
Digits:
        lda score
        lsr
        lsr
        lsr
        lsr
        tax
        lda score
        and #$0F
        tay
        DIGROWS dig
        lda score+1
        lsr
        lsr
        lsr
        lsr
        tax
        lda score+1
        and digm
        tay
        DIGROWS dig+5
        rts
ChargeUpdate:
        SUBROUTINE
        lda hitstop
        bne .x
        lda mode
        and #MD_VS
        bne .x
        lda hstate
        cmp #HS_CHARGE
        beq Charge
        lda btn
        and #$C0
        cmp #$C0
        bne .x
        lda bttl
        ora hstate
        bne .x
        lda joy
        cmp #$FF
        bne .x
        bit mode
        bvs .x
        lda hflags
        and #HF_GROUND|HF_RIDE
        cmp #HF_GROUND
        bne .x
        lda #HS_CHARGE
        sta hstate
        lda #0
        sta htimer
        sta hvx
        sta hxf
        beq Aura
.x      rts

Charge:
        SUBROUTINE
        lda btn
        bpl .stop
        lda joy
        cmp #$FF
        bne .stop
        inc htimer
        lda htimer
        and #7
        bne .r
        lda meter
        cmp #16
        bcs .r
        inc meter
        SFX SFX_CHARGE
.r      jmp Aura
.stop   lda #HS_NORMAL
        sta hstate
        lda #0
        sta htimer
        rts

Aura:
        SUBROUTINE
        lda htimer
        lsr
        and #CHAKRA_PH-1
        eor #CHAKRA_PH-1
        tay
        lda htimer
        lsr
        lsr
        and #15
        tax
        lda htimer
        lsr
        bcc .ev
        tya
        adc #3
        and #CHAKRA_PH-1
        tay
        txa
        eor #8
        tax
.ev     sty scarfPh
        lda AuraSway,x
        clc
        adc hx
        sec
        sbc #11
        bcs .s
        lda #0
.s      cmp #158
        bcc .t
        lda #157
.t      sta scarfT
        rts

AuraSway .byte 14,18,22,24,25,24,22,18,14,10,6,4,3,4,6,10

E_WIND  = 0
E_FIRE  = 1
E_RAIN  = 2
E_WATER = 3
E_ICE   = 4
WATER_Y = 124
SURF_Y  = 114
BUB_DY  = 20
BUB_XL  = 2
BUB_XR  = 11
BUB_GAP = 6
SWIM_UP = 256-24
SWIM_SINK = 4
SWIM_VX = 12

Env:
        SUBROUTINE
        lda bttl
        bne .off
        lda hstate
        asl
        cmp #HS_DASH*2
        bne .on
.off    lda #0
        sta envHM
.on     bit mode
        bpl .nw
        jsr Won
        jmp .go
.nw     jsr EnvType
        bmi .go
        jsr EnvPhys
.go     jsr BoostStep
        jsr GetKB6
        lda #>[DispOverscan-1]
        pha
        lda #<[DispOverscan-1]
        pha
        jmp BankSwitch

BoostStep:
        SUBROUTINE
        lda hstate
        bpl .r
        lda hitstop
        bne .r
        lda #BOOST_V
        bit htimer
        bpl .v
        lda #256-4
.v      bit hflags
        bpl .a
        eor #$FF
        clc
        adc #1
.a      clc
        adc hx
        cmp #BOOST_R+16
        bcs .el
        cmp #BOOST_L
        bcc .el
        cmp #BOOST_R
        bcc .s
        lda #BOOST_R
        bne .e
.el     lda #BOOST_L
.e      ldx #0
        stx hvx
        stx hvy
        stx hxf
        ldx #$80
        stx htimer
.s      sta hx
.r      rts

PreFrame:
        SUBROUTINE
        lda hitstop
        bne .f
        lda mode
        and #MD_VS
        bne .a
        jsr ScarfUpdate
.a      jsr HeroAnim
.f      JMPBANK MAINBANK, SetupFrame

ScarfUpdate:
        SUBROUTINE
        lda hstate
        cmp #HS_CHARGE
        beq .rts
        ldx #[256-18]
        bit hflags
        bvs .gnd
        ldx #[256-56]
        lda hvy
        bmi .tgt
        ldx #44
        bne .tgt
.gnd    lda hvx
        bpl .ab
        eor #$FF
        clc
        adc #1
.ab     cmp #9
        bcc .tgt
        ldx #0
.tgt    txa
        sec
        sbc scarfT
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        clc
        adc scarfV
        sta scarfV
        cmp #$80
        ror
        cmp #$80
        ror
        sta tmp+1
        lda scarfV
        sec
        sbc tmp+1
        sta scarfV
        cmp #$80
        ror
        clc
        adc scarfT
        bvs .clip
        bmi .neg
        cmp #63
        bcc .st
.clip   lda scarfV
        bmi .lo
        lda #63
        bne .st
.lo     lda #$C0
        bne .st
.neg    cmp #$C0
        bcs .st
        lda #$C0
.st     sta scarfT
        lda hvx
        beq .slow
        lda scarfPh
        clc
        adc #3
        sta scarfPh
        rts
.slow   inc scarfPh
.rts    rts

HeroAnim:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        bne .alive
        lda mode
        and #~MD_INV
        sta mode
        lda htimer
        lsr
        lsr
        lsr
        cmp #3
        bcc .cr
        lda #2
.cr     clc
        adc #FR_CRUMBLE
        bne .set0
.alive  cmp #HS_CLIMB
        bne .ncl
        lda hy
        asl
        asl
        asl
        asl
        and #HF_LEFT
        sta tmp
        lda hflags
        and #~HF_LEFT
        ora tmp
        sta hflags
        lda #FR_CLIMB
.set0   jmp .set
.ncl    bit mode
        bvs .inv
        lda hstate
        asl
        cmp #HS_DASH*2
        bne .nd
        lda #FR_DASH
        bne .set
.nd     lda bttl
        bpl .ns
        cmp #$C0
        bcs .ns
        and #$3F
        cmp #8
        bcs .wu
        cmp #4
        bcs .sl
        cmp #2
        bcc .ns
        lda #FR_FOLLOW
        bne .set
.wu     lda #FR_WINDUP
        bne .set
.sl     lda #FR_SLASH
        bne .set
.ns     lda hflags
        and #HF_CROUCH
        beq .nc
        lda #FR_CROUCH
        bne .set
.nc     bit hflags
        bvs .ground
        lda #FR_JUMP
        ldx hvy
        bmi .set
        lda #FR_FALL
        bne .set
.ground lda hvx
        bpl .ab
        eor #$FF
        clc
        adc #1
.ab     cmp #3
        bcc .idle
        lda hx
        ldx hvx
        bpl .fw
        eor #$FF
.fw     and #15
        tax
        lda RunPose,x
        bne .set
.idle   lda #FR_IDLE0
.set    sta hframe
        rts
.inv    lda hvx
        clc
        adc #2
        cmp #5
        lda #FR_RUN2F
        bcc .set
        bit hflags
        bvc .set
        lda room
        and #$7F
        cmp #18
        lda #FR_RUN2F
        bcs .set
        lda hx
        and #4
        lsr
        lsr
        adc #FR_RUN2F
        bne .set

        include "animtab.inc"

EnvType:
        SUBROUTINE
        ldx zone
        cpx #5
        bcs .no
        lda room
        and #$7F
        cmp #18
        bcs .no
        bit mode
        bmi .no
        txa
        rts
.no     ldx #$FF
        rts

ENVLATE_T = 7 + OS_EXTRA
EnvLate:
        SUBROUTINE
        bit roomReq
        bmi .x
        lda INTIM
        cmp #ENVLATE_T
        bcc .x
        bmi .x
        bit mode
        bpl .nw
        jsr WonWind
        jmp .x
.nw     jsr EnvType
        bmi .none
        jsr EnvPart
        jsr EnvSound
        jmp .x
.none   lda #0
        sta envHM
        ldy etype
        cpy #$10
        bcc .z
        ldy ewave
        bne .x
.z      sta AUDV1
.x      JMPBANK MAINBANK, EndFrame

GetKB6:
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

EnvPhys:
        SUBROUTINE
        lda hitstop
        bne .r
        lda hstate
        cmp #HS_DEAD
        bcs .r
        cpx #E_WIND
        bne .n1
        jmp Wind
.n1     cpx #E_WATER
        bne .n2
        jmp Water
.n2     cpx #E_ICE
        bne .r
        jmp Ice
.r      rts

WindForce:
        lda frame
        lsr
        lsr
        lsr
        and #15
        tay
        lda WindAmp,y
        rts
WindAmp .byte 0,0,0,1,3,5,8,10,12,12,12,11,9,6,3,1

Wind:
        SUBROUTINE
        lda hflags
        and #HF_CROUCH
        bne .r
        jsr WindForce
        beq .r
        tay
        lda mapPos
        lsr
        bcs .wl
        lda hx
        cmp #134
        bcs .r
        tya
        bcc .add
.wl     lda hx
        cmp #16
        bcc .r
        tya
        eor #$FF
        adc #0
.add    clc
        adc hxf
        sta hxf
.r      rts

Ice:
        SUBROUTINE
        lda hstate
        bne .r
        bit hflags
        bvc .r
        lda hvx
        beq .r
        ldy #3
        lda hflags
        and #HF_CROUCH
        bne .give
        lda hvx
        bmi .left
        lda joy
        bpl .r
        and #$40
        bne .give
        dey
        bne .give
.left   lda joy
        and #$40
        beq .r
        lda joy
        bmi .give
        dey
.give   lda frame
        lsr
        bcc .g2
        iny
.g2     sty tmp
        lda hvx
        bmi .gn
        clc
        adc tmp
        sta hvx
        rts
.gn     sec
        sbc tmp
        sta hvx
.r      rts

Water:
        SUBROUTINE
        bit mode
        bvs .r
        lda hflags
        and #HF_FLY
        bne .r
        lda hy
        cmp #WATER_Y
        bcc .r
        lda hvx
        bmi .xn
        cmp #SWIM_VX
        bcc .y
        lda #SWIM_VX
        bne .xs
.xn     cmp #256-SWIM_VX
        bcs .y
        lda #256-SWIM_VX
.xs     sta hvx
.y      lda joy
        and #$10
        bne .sink
        lda hy
        cmp #WATER_Y+8
        bcs .up
        lda #JUMP_V2
        sta hvy
        rts
.up     lda hvy
        sec
        sbc #6
        bpl .us
        cmp #SWIM_UP
        bcs .us
        lda #SWIM_UP
.us     sta hvy
        rts
.sink   lda hvy
        bmi .r
        cmp #SWIM_SINK
        bcc .r
        lda #SWIM_SINK
        sta hvy
.r      rts

EnvPart:
        SUBROUTINE
        lda bttl
        bne .rr
        lda hstate
        asl
        cmp #HS_DASH*2
        beq .rr
        cpx #E_WATER
        bne .go
        jmp Bubbles
.rr     lda #0
        sta envHM
        rts
.go     lda frame
        and #3
        tay
        lda Track40,y
        sta tmp
        lda Track5,y
        sta tmp+1
        lda frame
        lsr
        lsr
        sta tmp+2
        cpx #E_RAIN
        beq .rain
        cpx #E_WIND
        beq .wind
        lda tmp+2
        lsr
        and #15
        tay
        lda SnowSway,y
        jsr AddX
        sta bx
        ldy #$11
        lda frame
        lsr
        bcc .f1
        ldy #$51
.f1     sty tmp+4
        lda tmp+2
        cpx #E_FIRE
        bne .sn
        asl
        eor #$FF
        clc
        adc #1
        jmp EPBase
.sn     lsr
        jmp EPBase
.wind   jsr WindForce
        cmp #5
        bcc .rr
        lda frame
        and #31
        sta tmp+3
        asl
        asl
        adc tmp+3
        sta tmp+3
        lda mapPos
        lsr
        lda tmp+3
        bcc .wr
        eor #$FF
        adc #160
.wr     ldy #$31
        sty tmp+4
        jsr AddX
        sta bx
        lda tmp+2
        lsr
        lsr
        jmp EPBase
.rain   lda frame
        and #$E0
        lsr
        lsr
        jsr AddX
        sta bx
        lda tmp+2
        asl
        adc tmp+2
        ldy #$41
EPBase2 sty tmp+4
EPBase  clc
        adc tmp+1
        and #15
        clc
        adc #<RainTab
        sta blp
        lda #>RainTab
        sta blp+1
        lda tmp+4
        sta envHM
.r      rts

AddX:
        SUBROUTINE
        clc
        adc tmp
        bcs .w
        cmp #160
        bcc .ok
        sbc #160
        rts
.w      adc #95
.ok     rts

Track40 .byte 0, 40, 80, 120
Track5  .byte 0, 5, 10, 15
SnowSway .byte 8,10,12,13,14,13,12,10,8,6,4,3,2,3,4,6

EnvSound:
        SUBROUTINE
        lda #8
        sta AUDC1
        cpx #E_WIND
        bne .nw
        jsr WindForce
        sta tmp
        lda #28
        sec
        sbc tmp
        sta AUDF1
        lda tmp
        lsr
        lsr
        sta AUDV1
        rts
.nw     cpx #E_FIRE
        bne .nf
        jsr Rand6
        tay
        and #7
        ora #2
        sta AUDF1
        tya
        and #$1C
        beq .pop
        lda #0
        beq .v
.pop    lda #4
.v      sta AUDV1
        rts
.nf     cpx #E_RAIN
        bne .ni
        lda frame
        cmp #$80
        bne .r2
        jsr Rand6
        and #3
        beq .hiss
        lda #3
        sta flash
        SFX SFX_THUNDER
        jmp .hiss
.r2     cmp #$87
        bne .hiss
        lda sfx
        cmp #SFX_THUNDER
        bne .hiss
        lda #2
        sta flash
.hiss   lda #4
        sta AUDF1
        lda #2
        sta AUDV1
        rts
.ni     cpx #E_ICE
        bne .nwat
        lda #26
        sta AUDF1
        lda #1
        sta AUDV1
        rts
.nwat   lda #0
        sta AUDV1
        rts

Won:
        SUBROUTINE
        lda flash
        bne .r
        lda hstate
        cmp #HS_DEAD
        beq .r
        lda #HS_DEAD
        sta hstate
        lda #0
        sta htimer
        sta hvx
        sta hvy
        sta bttl
        lda hflags
        and #~HF_FLY
        sta hflags
.r      rts

WonWind:
        SUBROUTINE
        lda #0
        sta envHM
        ldx hstate
        cpx #HS_DEAD
        beq .on
        sta AUDV1
        rts
.on     lda htimer
        lsr
        lsr
        lsr
        lsr
        lsr
        eor #7
        lsr
        sta AUDV1
        lda #8
        sta AUDC1
        lda #14
        sta AUDF1
        lda frame
        and #3
        tay
        lda Track40,y
        sta tmp
        lda Track5,y
        sta tmp+1
        lda frame
        and #31
        sta tmp+3
        asl
        asl
        adc tmp+3
        jsr AddX
        sta bx
        lda frame
        lsr
        lsr
        ldy #$31
        jmp EPBase2

LOGO_LINES = 23 + 58 + 22
MENU_ROWS  = 12
CRED_ROW   = 12
ALL_ROWS   = 29
MENU_LINES = LOGO_LINES + 7 + 5*4 + 7 + 5*4
END_LINES  = LOGO_LINES + 7 + 5*4 + 7 + 5*4 + 2 + 5*4
MENU_TOP   = [192 - MENU_LINES] / 2
END_TOP    = [192 - END_LINES] / 2
LOGO_RED   = TVC_44
LOGO_HM0   = $40
LOGO_HM1   = $50
MENU_VB    = 43 + [TV_50HZ * 30]
MENU_OS    = 36 + [TV_50HZ * 29]
MenuWait   = sand
RowGrp     = sand+1
EndM       = sand+2
MenuCol    = EndM+3

        SUBROUTINE
MenuBoot:
        lda #$A5
        sta rng
        sta seed
        lda #2
        sta TIM64T
Menu:   lda #0
        .byte $2C
Ending: lda #$80
        sta mode
        cmp #$80
        ror
        sta MenuWait
        lda #0
        sta mapPos
        sta htimer
        sta AUDV0
        sta AUDV1
        sta sfx
        sta envHM
        sta hitstop
        sta GRP0
        sta GRP1
        sta ENAM0
        sta ENAM1
        sta ENABL
        sta COLUBK
        sta REFP0
        sta PF0
        sta PF1
        sta PF2
        sta btn
        tay
        lda #$FF
        sta joyPrev
        ldx #5
.mk     sta tmp,x
        sty EndM,x
        dex
        bpl .mk
.w0     bit TIMINT
        bpl .w0
.frame  VERTICAL_SYNC
        lda #MENU_VB
        sta TIM64T
        sta WSYNC
        lda #7
        sta NUSIZ0
        sta NUSIZ1
        lda #8
        sta REFP1
        lda #4
        sta CTRLPF
        lda #LOGO_HM0
        sta HMP0
        lda #LOGO_HM1
        sta HMP1
        lda #LOGO_RED
        and EndM+1
        sta COLUP0
        sta COLUP1
        sta RESP0
        sta RESP1
        sta WSYNC
        sta HMOVE
        inc frame
        lda MenuWait
        beq .nw
        dec MenuWait
        asl
        rol
        rol
        and #3
        sta AUDV1
.nw     lda MenuWait
        and #3
        bne .nr
        sec
        ror EndM
        ror EndM+1
        ror EndM+2
        ror MenuCol
        ror MenuCol+1
        ror MenuCol+2
.nr     bit mode
        bmi .wv
        lda SWCHA
        tax
        eor #$FF
        and joyPrev
        and #$30
        stx joyPrev
        beq .nc
        lda mapPos
        eor #1
        sta mapPos
        lda #10
        sta htimer
        lda #4
        sta AUDC0
        lda #13
        sta AUDF0
.nc     lda htimer
        beq .q
        dec htimer
        lsr
        sta AUDV0
.q      lda frame
        lsr
        lsr
        and #$06
        ora #TVC_18
        ldx mapPos
        sta MenuCol,x
        txa
        eor #1
        tax
        lda #TVC_04
        sta MenuCol,x
.wv     lda INTIM
        bne .wv
        sta WSYNC
        sta VBLANK
        ldx #MENU_TOP
        bit mode
        bpl .top
        ldx #END_TOP
.top    sta WSYNC
        dex
        bne .top
        lda #TVC_0E
        and EndM+2
        sta COLUPF
        ldy #0
.c1     jsr CapRow
        iny
        cpy #5
        bne .c1
        ldy #0
        ldx LogoH
.ll     sta WSYNC
        lda #0
        sta PF0
        lda LogoP1L,y
        sta PF1
        lda LogoP2L,y
        sta PF2
        lda LogoP0R,y
        nop
        nop
        sta PF0
        lda LogoP1R,y
        nop
        nop
        sta PF1
        lda LogoP2R,y
        nop
        sta.w PF2
        dex
        bne .ll
        iny
        ldx LogoH,y
        bne .ll
        ldy #4
.c2     jsr CapRow
        dey
        bpl .c2
        iny
        sty GRP0
        sty GRP1
        sty RowGrp
.row    lda TitleCol,y
        bne .c
        inc RowGrp
.c      ldx RowGrp
        and MenuCol-1,x
        sta COLUPF
        ldx TitleH,y
.line   sta WSYNC
        lda TPF0L,y
        and tmp
        sta PF0
        lda TPF1L,y
        and tmp+1
        sta PF1
        lda TPF2L,y
        and tmp+2
        sta PF2
        lda TPF0R,y
        and tmp+3
        sta PF0
        lda TPF1R,y
        and tmp+4
        sta PF1
        lda TPF2R,y
        and tmp+5
        sta PF2
        dex
        bne .line
        sta WSYNC
        lda #0
        sta PF0
        sta PF1
        sta PF2
        iny
        cpy #1
        bne .nj
        bit mode
        bpl .row
        ldy #CRED_ROW
        bne .row
.nj     cpy #MENU_ROWS
        beq .end
        cpy #ALL_ROWS
        bne .row
.end    ldx #192 - MENU_TOP - MENU_LINES
        bit mode
        bpl .bot
        ldx #192 - END_TOP - END_LINES
.bot    sta WSYNC
        dex
        bne .bot
        lda #2
        sta VBLANK
        lda #MENU_OS
        sta TIM64T
        lda INPT4
        bpl .press
        lda #$40
        sta btn
        bne .wo
.press  bit btn
        bvc .wo
        lda MenuWait
        bne .wo
        lda #$C0
        sta btn
        lda #0
        sta AUDV0
        bit mode
        bpl .m
        sta mode
        sta AUDV1
        sta form
        sta powers
        sta powers+1
        JMPBANK MAPBANK, MapRestart
.m      lda mapPos
        bne .vs
        sta score
        sta score+1
        JMPBANK MAPBANK, MapStart
.vs     lda zone
        cmp #ZONE_VS
        beq .keep
        lda #0
        sta score
        sta score+1
.keep   JMPBANK MAPBANK, VsStart
.wo     bit TIMINT
        bpl .wo
        jmp .frame

CapRow: lda CapG,y
        sta GRP0
        sta GRP1
        ldx CapH,y
.l      sta WSYNC
        dex
        bne .l
        rts

        MAC NOCROSS
        IF [[* & $FF] + {1}] > 256
        ALIGN 256
        ENDIF
        ENDM

LogoP1L .byte $0C,$0C,$0C,$0C,$1E,$1E,$12,$3F,$1E,$12,$12,$12,$12,$12,$00
LogoP2L .byte $82,$82,$82,$82,$C2,$C2,$42,$E2,$C2,$42,$42,$4E,$4E,$4E,$00
LogoP0R .byte $90,$10,$10,$10,$30,$30,$20,$70,$30,$20,$20,$20,$20,$A0,$00
LogoP1R .byte $F2,$F2,$FA,$9A,$9A,$8A,$8A,$8A,$8A,$8A,$9B,$FB,$F1,$F1,$00
LogoP2R .byte $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$06,$07,$03,$03,$00
LogoH   .byte 3,3,3,3,3,3,12,6,3,3,3,6,3,3,1, 0
CapG    .byte $38,$78,$F8,$E0,$C0
CapH    .byte 3,5,4,4,6

        NOCROSS ALL_ROWS
TPF0L   .byte $00, $00,$00,$00,$00,$00, $00, $00,$00,$00,$00,$00
        .byte $C0, $40, $40, $40, $C0,  $00,  $00, $00, $00, $00, $00,  $00,  $00, $00, $00, $00, $00
        NOCROSS ALL_ROWS
TPF1L   .byte $00, $AE,$A4,$E4,$A4,$AE, $00, $0A,$0A,$0A,$0A,$04
        .byte $B3, $2A, $33, $2A, $AB,  $00,  $14, $1D, $1D, $15, $15,  $00,  $CE, $A8, $AC, $A8, $CE
        NOCROSS ALL_ROWS
TPF2L   .byte $00, $77,$21,$27,$24,$27, $00, $37,$51,$33,$51,$57
        .byte $C9, $94, $9C, $94, $95,  $00,  $B9, $92, $93, $92, $92,  $00,  $DC, $44, $CC, $44, $44
        NOCROSS ALL_ROWS
TPF0R   .byte $00, $70,$50,$50,$50,$70, $00, $70,$10,$70,$40,$70
        .byte $D0, $40, $C0, $40, $C0,  $00,  $A0, $A0, $B0, $A0, $A0,  $00,  $80, $50, $C0, $50, $50
        NOCROSS ALL_ROWS
TPF1R   .byte $00, $CE,$A4,$C4,$A4,$AE, $00, $AE,$A8,$AE,$A2,$EE
        .byte $B0, $28, $28, $28, $B0,  $00,  $D5, $15, $95, $14, $DD,  $00,  $33, $AA, $AA, $AA, $AB
        NOCROSS ALL_ROWS
TPF2R   .byte $00, $02,$05,$07,$05,$05, $00, $00,$00,$00,$00,$00
        .byte $53, $55, $23, $25, $23,  $00,  $03, $00, $03, $02, $03,  $00,  $1D, $14, $14, $14, $1D
TitleCol .byte $00, TITLE_INK,TITLE_INK,TITLE_INK,TITLE_INK,TITLE_INK, $00, TITLE_INK,TITLE_INK,TITLE_INK,TITLE_INK,TITLE_INK
        .byte TVC_24, TVC_24, TVC_24, TVC_24, TVC_24,  $00,  TVC_1E, TVC_1C, TVC_2C, TVC_2A, TVC_28,  $00,  TVC_1E, TVC_1C, TVC_2C, TVC_2A, TVC_28
TitleH  .byte 6, 3,3,3,3,3, 6, 3,3,3,3,3
        .byte 3, 3, 3, 3, 3,  6,  3, 3, 3, 3, 3,  1,  3, 3, 3, 3, 3

MeterPF2 .byte $00,$80,$C0,$E0,$F0,$F8,$FC,$FE,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
MeterPF1 .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$01,$03,$07,$0F,$1F,$3F,$7F,$FF

Spread2L
        .byte $00,$01,$04,$05,$10,$11,$14,$15,$40,$41,$44,$45,$50,$51,$54,$55
Spread2R
        .byte $00,$40,$10,$50,$04,$44,$14,$54,$01,$41,$11,$51,$05,$45,$15,$55
SelPF1L .byte 0, $02, 0, 0, 0, 0, 0, 0, 0, 0, 0
SelPF2L .byte 0, 0, $01, $04, $10, $40, 0, 0, 0, 0, 0
SelPF2R .byte 0, 0, 0, 0, 0, 0, $40, $10, $04, $01, 0
Rand6:
        SUBROUTINE
        lda rng
        asl
        bcc .n
        eor #$1D
.n      sta rng
        eor frame
        rts
SelPF1R .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, $02
FormColor
        .byte TVC_42,TVC_0E,TVC_AA,TVC_66,TVC_F6,TVC_5A,TVC_86,TVC_36,TVC_C6,TVC_9E,TVC_1E

Bubbles:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        beq .off
        lda frame
        lsr
        bcc .k
        adc #BUB_GAP-1
.k      and #31
        sta tmp
        asl
        sta tmp+1
        lda hy
        sec
        sbc #BUB_DY
        bcc .off
        sbc tmp+1
        bcc .off
        cmp #SURF_Y
        bcc .off
        lsr
        clc
        adc #<[Run2Base-79]
        sta blp
        lda #>Run2Base
        sta blp+1
        lda tmp
        and #4
        lsr
        lsr
        bit hflags
        bmi .l
        adc #BUB_XR-BUB_XL
.l      adc #BUB_XL
        adc hx
        sta bx
        lda #$01
        .byte $2C
.off    lda #0
        sta envHM
        rts

HUD_END
        ECHO "Bank 6: code ends at", HUD_END

        MAC ONEPAGE
        IF ASM_DONE && [{1} >> 8] != [[{1}+{2}-1] >> 8]
        ECHO "Bank 6: table crosses a page:", {1}
        ERR
        ENDIF
        ENDM
        ONEPAGE TPF0L,ALL_ROWS
        ONEPAGE TPF1L,ALL_ROWS
        ONEPAGE TPF2L,ALL_ROWS
        ONEPAGE TPF0R,ALL_ROWS
        ONEPAGE TPF1R,ALL_ROWS
        ONEPAGE TPF2R,ALL_ROWS
        ONEPAGE MeterPF2,17
        ONEPAGE MeterPF1,17
        ONEPAGE Spread2L,16
        ONEPAGE Spread2R,16
        ONEPAGE SelPF1L,11
        ONEPAGE SelPF2L,11
        ONEPAGE SelPF2R,11
        ONEPAGE SelPF1R,11
        ONEPAGE FormColor,11
        ONEPAGE DigH,10
        ONEPAGE DigL,10
        ONEPAGE GoPF1L,5
        ONEPAGE GoPF2L,5
        ONEPAGE GoPF2R,5
        ONEPAGE GoPF1R,5
        ONEPAGE VsPipPF2,7
        ONEPAGE VsPipPF1,7

        BANKSTUB 6
