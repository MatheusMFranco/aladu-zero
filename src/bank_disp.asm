        ORG KBANK*$1000
        RORG $F000

        MAC LINEA
        lda {1}+0
        sta PF1
        lda {1}+1
        sta PF2
        ldx {1}+2
        lda (gfx0),y
        and (mask0),y
        sta GRP0
        lda (blp),y
        sta ENABL
        lda {1}+3
        sta PF1
        stx PF2
        lda (gfx1),y
        and (mask1),y
        tax
        lda (c0),y
        and (mask0),y
        sta HMOVE
        sta ENAM0
        ENDM

        MAC LINEB
        stx GRP1
        sta COLUP0
        lda {1}+0
        sta PF1
        lda {1}+1
        sta PF2
        ldx {1}+2
        lda (m1p),y
        sta ENAM1
        lda (hm0),y
        and (mask0),y
        eor #$80
        sta.w HMM0
        stx PF2
        lda {1}+3
        sta PF1
        lda ({3}),y
        sta {2}
        dey
        ENDM

        MAC LINEBE
        stx GRP1
        sta COLUP0
        lda {1}+0
        sta PF1
        lda {1}+1
        sta PF2
        ldx {1}+2
        lda (m1p),y
        sta ENAM1
        lda ({3}),y
        sta {2}
        lda envHM
        eor #$80
        sta HMBL
        stx PF2
        lda {1}+3
        sta PF1
        lda (hm0),y
        and (mask0),y
        eor #$80
        sta HMM0
        dey
        sta HMOVE
        ENDM

        MAC FILLB
        pha
        pla
        sta HMOVE
        PAD5
        ENDM

        MAC PAD5
        cmp (mask0),y
        ENDM

DispVblank:
        SUBROUTINE
        bit roomReq
        bpl .x
        jsr LoadRoom
        JMPBANK MAINBANK, SetupDraw
.x      JMPBANK HUDBANK, PreFrame

DispOverscan:
        SUBROUTINE
        lda hitstop
        bne .x
        jsr InvFlip
        lda hstate
        bmi .b
        cmp #HS_DEAD
        bcs .v
        jsr HeroPhysics
        jmp .v
.b      bit htimer
        bpl .v
        lda hx
        jsr WallCheck
        bcs .v
        lda hx
        adc #7
        jsr WallCheck
        bcs .v
        lda #HS_NORMAL
        sta hstate
        sta htimer
        inc hitstop
.v      jsr InvFlip
        IF KBANK == 2
        jsr P2Phys
        ELSE
        nop
        nop
        nop
        ENDIF
.x      JMPBANK MAINBANK, Overscan2

InvFlip:
        bit mode
        bvc .r
        lda #192
        sec
        sbc hy
        sta hy
.r      rts

Splat:
        SUBROUTINE
        lda mode
        and #MD_CATA
        beq .r
        lda mode
        ora #MD_SPLAT
        sta mode
.r      rts

Asr4:   cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        rts

KernelEntry:
        SUBROUTINE
        ldy #83
        lda (bp0),y
        sta setA+0
        dey
        lda (bp1),y
        sta setA+1
        dey
        lda (bp2),y
        sta setA+2
        dey
        lda (bp3),y
        sta setA+3
        lda roomReq
        beq .cb
        cmp #$40
        bcc .cs
.cb     lda #3
.cs     sta tmp
        ldx zone
        cpx #7
        bcc .z
        lda bp0
        and #3
        tax
        lda VsSkyT,x
        tax
.z      lda flash
        beq .nf
        ldx #7
.nf     txa
        clc
        adc #<[Grad-6]
        sta ptr
        lda #>Grad
        sta ptr+1
.wait   bit TIMINT
        bpl .wait
        sta WSYNC
        lda #0
        sta VBLANK
        ldy #79
        tax
        bit setA+0
        bpl .np
        ldx #$F0
.np     sta WSYNC
        stx PF0

KernelLoop:
        SUBROUTINE
        LINEA setA
        LINEB setA, setB+0, bp0
        lda (ptr),y
        nop
        sta HMOVE
        sta COLUBK
        nop
        LINEA setA
        LINEBE setA, setB+1, bp1
        PAD5
        LINEA setA
        LINEB setA, setB+2, bp2
        lda #$80
        nop
        sta HMBL
        sta HMOVE
        PAD5
        LINEA setA
        LINEB setA, setB+3, bp3
        cpy tmp
        beq .ts
.kb     lda #0
        sta HMOVE
        sta PF0
        nop
        LINEA setB
        LINEB setB, setA+0, bp0
        jmp .s1
.ts     sta.w HMOVE
        jmp .tosand
.s1     nop
        nop
        sta HMOVE
        PAD5
        IF ASM_DONE && [>.ts != >.kb]
        ECHO "ERROR: sand branch crosses a page (1 extra cycle)"
        ERR
        ENDIF
        LINEA setB
        LINEB setB, setA+1, bp1
        FILLB
        LINEA setB
        LINEB setB, setA+2, bp2
        FILLB
        LINEA setB
        LINEB setB, setA+3, bp3
        bmi .eu
        PAD5
        sta HMOVE
        nop
        jmp KernelLoop
.eu     jmp VsSky
.tosand nop
        LINEA sand+0
        LINEB sand+0, setB+0, bp0
        FILLB
        LINEA sand+4
        LINEB sand+4, setB+1, bp1
        FILLB
        LINEA sand+8
        LINEB sand+8, setB+2, bp2
        FILLB
        LINEA sand+12
        LINEB sand+12, setB+3, bp3
        lda #0
        sta GRP0
        nop
        nop
        sta ENAM1
        sta GRP1
        sta ENABL
        sta GRP1
        sta ENAM0
        lda #$F0
        sta PF0
        lda setB+0
        sta PF1
        lda setB+1
        sta PF2
        ldx setB+2
        lda setB+3
        nop
        nop
        nop
        nop
        nop
        stx PF2
        sta PF1
        ldy zone
        lda GroundCol,y
        ldy #15
        sta WSYNC
        sta COLUPF
        bne .f1
.floor  sta WSYNC
        nop
        nop
        nop
.f1     lda setB+0
        sta PF1
        lda setB+1
        sta PF2
        lda setB+3
        jsr Wait24
        stx PF2
        sta PF1
        dey
        bne .floor
        jmp KernelEnd

LoadRoom:
        SUBROUTINE
        IF KBANK == 2
        lda room
        sec
        sbc #18
        asl
        asl
        tay
        ldx #0
.la     lda RoomK,y
        sta bp0,x
        lda #ARENA_PAGE
        sta bp0+1,x
        iny
        inx
        inx
        cpx #8
        bne .la
        beq .sand
        include "arenatab.inc"
        ds LR_END - *, 0
        ELSE
        lda room
        and #$7F
        sec
        IF KBANK == 0
        sbc #0
        ENDIF
        IF KBANK == 1
        sbc #6
        ENDIF
        IF KBANK == 5
        sbc #12
        ENDIF
        tax
        lda RoomLo,x
        sta ptr
        lda RoomHi,x
        sta ptr+1
        ldx #0
        ldy #0
.lp     lda ptr
        bit room
        bpl .nm
        clc
        adc MirrorOff,y
.nm     sta bp0,x
        lda ptr+1
        sta bp0+1,x
        inx
        inx
        iny
        cpy #4
        bne .lp
LR_END
        ENDIF
.sand
        ldx #3
.sk     txa
        asl
        tay
        lda bp0,y
        sta ptr
        lda bp0+1,y
        sta ptr+1
        stx tmp
        lda #7
        sec
        sbc tmp
        tay
        lda (ptr),y
        sta sand,x
        sta sand+4,x
        sta sand+8,x
        sta sand+12,x
        dex
        bpl .sk
        lda #0
        sta roomReq
        rts

MirrorOff .byte $FD, $FF, $01, $03
VsSkyT  .byte 0, 6, 2, 4

TerrainAt:
        SUBROUTINE
        bit mode
        bvc .up
        pha
        txa
        eor #$FF
        clc
        adc #168
        tax
        pla
.up     sec
        sbc #16
        cmp #128
        bcc .in
        jmp TerrEdge
.in     lsr
        lsr
TerrCol sta tmp+4
        ldy roomReq
        bne .rom
        cpx #152
        bcc .rom
        cpx #160
        bcs .rom
        txa
        sbc #151
        and #6
        asl
        sta tmp+3
        lda tmp+4
        lsr
        lsr
        lsr
        ora tmp+3
        tay
        ldx tmp+4
        lda sand,y
        and ColMask,x
        rts
.rom    txa
        cmp #168
        bcc .b
        cmp #192
        lda #167
        bcc .b
        lda #0
.b      lsr
        and #$FC
        sta tmp+3
        lda tmp+4
        lsr
        lsr
        lsr
        tax
        eor #$FF
        sec
        adc #83
        sbc tmp+3
        tay
        txa
        asl
        tax
        lda bp0,x
        sta ptr
        lda bp0+1,x
        sta ptr+1
        ldx tmp+4
        lda (ptr),y
        and ColMask,x
        rts

HeroPhysics:
        SUBROUTINE
        lda hstate
        bne .nod
        lda hflags
        lsr
        bcc .nod
        asl
        sta hflags
        lda hy
        clc
        adc #9
        sta tmp+5
        tax
        lda hx
        adc #3
        jsr TerrainAt
        bne .nod
        lda tmp+5
        sta hy
        dec meter
        lda hflags
        and #~HF_GROUND
        sta hflags
.nod    lda hflags
        and #HF_FLY
        bne .nograv
        lda hstate
        cmp #HS_DASH
        beq .nograv
        lda hvy
        clc
        adc #GRAV
        bmi .gset
        cmp #FALL_MAX
        bcc .gset
        lda #FALL_MAX
.gset   sta hvy
.nograv
        lda hxf
        clc
        adc hvx
        tax
        and #$0F
        sta hxf
        txa
        jsr Asr4
        beq .xdone
        sta tmp
        clc
        adc hx
        sta tmp+5
        lda tmp
        bmi .goL
        lda tmp+5
        clc
        adc #7
        jsr WallCheck
        bcc .xok
        lda tmp+5
        clc
        adc #7
        and #$FC
        sec
        sbc #8
        sta tmp+5
        jmp .xstop
.goL    lda tmp+5
        jsr WallCheck
        bcc .xok
        lda tmp+5
        and #$FC
        clc
        adc #4
        sta tmp+5
.xstop  jsr Splat
        lda #0
        sta hvx
        sta hxf
.xok    lda tmp+5
        sta hx
.xdone
        bit hflags
        bvc .nostep
        lda mode
        and #MD_VS
        bne .s0
        bit wallp
        bmi .nostep
.s0     lda hy
        cmp #152
        bcc .nostep
        ldy #2
.step   sty tmp+1
        ldx hy
        lda hx
        clc
        adc #2
        jsr TerrainAt
        bne .up1
        ldx hy
        lda hx
        clc
        adc #5
        jsr TerrainAt
        beq .nostep
.up1    lda hy
        and #$FE
        sec
        sbc #1
        sta hy
        ldy tmp+1
        dey
        bne .step
.nostep
        lda hyf
        clc
        adc hvy
        tax
        and #$0F
        sta hyf
        txa
        jsr Asr4
        bne .ymove
        jmp Ride
.ymove  sta tmp
        clc
        adc hy
        sta tmp+5
        lda tmp
        bmi .up
        ldx tmp+5
        lda hx
        jsr Foot2
        bne .land
        lda hflags
        and #~HF_GROUND
        sta hflags
        jmp .yok
.land   lda tmp+5
        jsr Snap
        sta tmp+5
        lda #0
        sta hvy
        sta hyf
        lda hflags
        ora #HF_GROUND
        sta hflags
        jmp .yok
.up     lda tmp+5
        sec
        sbc #23
        tax
        jsr HeadHit
        beq .yok
        jsr Splat
        lda tmp+2
        ora #7
        clc
        adc #24
        sta tmp+5
        lda #0
        sta hvy
        sta hyf
.yok    lda tmp+5
        sta hy

        IF KBANK == 2
Ride:
        lda hflags
        and #~HF_RIDE
        sta hflags
        rts

P2Phys:
        SUBROUTINE
        lda mode
        and #MD_VS
        beq .x
        lda estate
        cmp #ES_DYING
        beq .x
        lda evx
        and #$5F
        bne .x
        ldx #0
        bit seed+1
        bvc .n
        ldx #ox-ex
.n      stx tmp+5
        lda evy
        clc
        adc #GRAV
        bmi .v
        cmp #FALL_MAX
        bcc .v
        lda #FALL_MAX
.v      sta evy
        clc
        adc seed
        tay
        and #$0F
        sta seed
        tya
        jsr Asr4
        beq .x
        clc
        adc ey,x
        sta ey,x
        ldy evy
        bmi .air
        ldy tmp+5
        tax
        lda ex,y
        jsr Foot2
        beq .air
        ldx tmp+5
        lda ey,x
        jsr Snap
        sta ey,x
        lda #0
        sta evy
        sta seed
        sta evx
        lda ewave
        ora #$80
        and #~$40
        sta ewave
.x      rts
.air    lda ewave
        and #$7F
        sta ewave
        rts
P2P_END
        ELSE
Ride:
        SUBROUTINE
        lda hflags
        and #~HF_RIDE
        sta hflags
        bit mode
        bvs .x
        lda etype
        cmp #3
        bcc .x
        cmp #6
        bcs .x
        lda estate
        cmp #ES_MOVE
        bcc .x
        lda hvy
        bmi .x
        lda hx
        clc
        adc #6
        sec
        sbc ex
        cmp #37
        bcs .x
        lda ey
        sec
        sbc #8
        sta tmp
        lda hy
        sec
        sbc tmp
        clc
        adc #3
        cmp #12
        bcs .x
        lda tmp
        sec
        sbc #23
        tax
        lda hx
        clc
        adc #3
        jsr TerrainAt
        bne .x
        lda tmp
        sta hy
        lda #0
        sta hvy
        sta hyf
        lda hflags
        ora #HF_RIDE|HF_GROUND
        sta hflags
.x      rts

        ds P2P_END - *, 0
        ENDIF
        include "roomtab.inc"

DISP_CODE_END
        IF KBANK == 0
        ECHO "Video banks: code ends at", DISP_CODE_END, "(limit", DISP_DATA, ")"
        ENDIF
        IF DISP_CODE_END > DISP_DATA
        ECHO "ERROR: video bank code overlaps its data"
        ERR
        ENDIF

        ORG KBANK*$1000 + DISP_DATA - $F000
        RORG DISP_DATA
        IF KBANK == 0
        include "kdata0.inc"
        ENDIF
        IF KBANK == 1
        include "kdata1.inc"
        ENDIF
        IF KBANK == 2
        include "kdata2.inc"
        ENDIF
        IF KBANK == 5
        include "kdata3.inc"
        ENDIF

        BANKSTUB KBANK
