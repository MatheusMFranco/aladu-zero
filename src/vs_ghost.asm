VsTail:
        SUBROUTINE
        lda INTIM
        cmp #VS_TL
        bcc .nl
        bmi .nl
        jsr VsLife
.nl     jmp VsFlags

P1Spawn:
        SUBROUTINE
        stx hx
        lda #VS_TOP
        sta hy
        lda #0
        sta hstate
        sta htimer
        sta hvx
        sta hvy
        sta hxf
        sta hyf
        sta bttl
        cpx #72
        bcc .r
        lda #HF_LEFT
.r      sta hflags
        lda #FR_IDLE0
        sta hframe
        lda #VS_SAFE
        sta mvx
        lda boostT
        ora #BST_P1
        sta boostT
        rts

P2Spawn:
        SUBROUTINE
        stx ex
        lda #VS_TOP
        sta ey
        lda #0
        sta evx
        sta evy
        sta seed
        sta epat
        sta my
        lda #$1F
        sta ewave
        lda #P2_IDLE
        sta etype
        lda #ES_SPAWN
        sta estate
        lda #VS_SAFE
        sta etimer
        lda boostT
        and #~BST_GO2
        ora #BST_P2
        sta boostT
        rts

FarX:
        SUBROUTINE
        ldx #VS_XR
        cmp #72
        bcc .r
        ldx #VS_XL
.r      rts

VsLife:
        SUBROUTINE
        lda hitstop
        beq .go
        jmp .fl
.go
        lda hstate
        cmp #HS_DEAD
        bne .p1a
        lda htimer
        cmp #VS_BACK
        bcc .p2
        lda cleared
        and #$0F
        beq .p2
        lda ex
        jsr FarX
        jsr P1Spawn
        jmp .p2
.p1a    lda mvx
        beq .p2
        dec mvx
        lda bttl
        bne .o0
        lda hstate
        asl
        cmp #HS_DASH*2
        bne .p2
.o0     lda #0
        sta mvx
.p2     lda estate
        cmp #ES_DYING
        bne .p2a
        inc etimer
        lda etimer
        cmp #20
        bne .p2r
        lda ex
        sec
        sbc #12
        bcs .c0
        lda #0
.c0     lsr
        lsr
        sta pourC
        lda #8
        sta pourN
.p2r    cmp #VS_BACK
        bne .fl
        lda cleared
        cmp #$10
        bcc .gone
        lda hx
        jsr FarX
        jsr P2Spawn
        jmp .fl
.gone   lda #ES_NONE
        sta estate
        beq .fl
.p2a    cmp #ES_SPAWN
        bne .fl
        lda epat
        and #$3F
        bne .e0
        lda evx
        and #$1F
        bne .e0
        dec etimer
        bne .fl
.e0     lda #0
        sta etimer
        lda #ES_MOVE
        sta estate
.fl     rts

VsFlags:
        SUBROUTINE
        lda #0
        sta envHM
        lda btn
        and #$C0
        sta btn
        lda mvx
        and #4
        beq .t
        inc btn
.t      lda boostT
        and #BST_GO2
        beq .nb
        lda evx
        asl
        ldx #$30|BT_CUT2
        bcs .lf
        bcc .st
.nb     lda epat
        and #$3F
        beq .x
        tay
        bit epat
        bvs .x
        lda boostT
        and #7
        beq .cut
        cmp #K_BOLT
        bcc .x
        bne .sp
        ldx #2
        bne .st
.sp     cmp #K_SPIKE
        bne .shd
        tya
        lsr
        tay
        ldx SpikeP2,y
        bne .dir
.x      rts
.shd    cpy #SHIELD_OFF
        bcc .x
        ldx #$30|BT_CUT2|2
        bne .dir
.cut    cpy #P2_CUT0+6
        bcs .x
        ldx CutP2,y
        beq .x
.dir    lda ewave
        and #$20
        beq .st
.lf     txa
        ora #BT_LEFT2
        bne .s2
.st     txa
.s2     ora btn
        sta btn
        rts
VS_NECK = 14

PostSetup:
        SUBROUTINE
        lda mode
        and #MD_VS
        beq .k
        lda #<RunOff
        sta c0
        lda #>RunOff
        sta c0+1
        bit tmp+4
        bmi .k
        lda etype
        cmp #P2_IDLE
        bcc .k
        lda scarfT
        sta COLUP1
.k      lda room
        and #$7F
        ldx #0
        cmp #6
        bcc .j
        inx
        cmp #12
        bcc .j
        ldx #5
        cmp #18
        bcc .j
        ldx #2
.j      lda #>[KernelEntry-1]
        pha
        lda #<[KernelEntry-1]
        pha
        jmp BankSwitch

VsColors .byte TVC_42, TVC_52, TVC_62, TVC_64, TVC_A2, TVC_B2, TVC_D2, TVC_22

SpikeP2 .byte $06, $06, $16, $26, $26, $26, $26, $16, $06, 0
CutP2   ds    P2_CUT0, 0
        .byte $24, $24, $14, $14, $04, $04
VsGhost:
        SUBROUTINE
        lda cleared
        cmp #$10
        bcc .x
        and #$0F
        beq .x
        jsr GhostTick
        lda INTIM
        cmp #VS_TG
        bcc .x
        bmi .x
        jmp Ghost
.x      rts

GhostTick:
        SUBROUTINE
        lda frame
        and #63
        bne .t
        lda frame
        bne .nb
        lda boostT
        ora #BST_P1|BST_P2
        sta boostT
.nb
        lda seed+1
        clc
        adc #8
        and #$38
        sta tmp
        lda seed+1
        and #$C7
        ora tmp
        sta seed+1
        bmi .live
        lda tmp
        cmp #GH_WAIT*8
        bne .t
        lda hx
        eor ex
        eor rng
        and #7
        ora #$80
        sta seed+1
        SFX SFX_WARN
        jmp .t
.live   lda tmp
        cmp #GH_LIFE*8
        bne .t
        lda #0
        sta seed+1
.t      rts

Ghost:
        SUBROUTINE
        bit seed+1
        bpl .rts
        lda frame
        lsr
        bcs .pos
        lda evx
        and #$1F
        bne .pos
.rts    rts
.pos    lda frame
        bpl .gx
        eor #$FF
.gx     clc
        adc #12
        sta tmp+4
        lda frame
        asl
        bpl .gy
        eor #$FF
.gy     lsr
        clc
        adc #84
        sta tmp+5
        lda estate
        cmp #ES_MOVE
        bne .sw
        lda ex
        sec
        sbc tmp+4
        clc
        adc #7
        cmp #23
        bcs .sw
        sta tmp+2
        lda ey
        sec
        sbc tmp+5
        clc
        adc #24
        cmp #49
        bcs .sw
        sta tmp+1
        lda evx
        and #$1F
        beq .touch
        jmp GCapP2
.touch  lda seed+1
        and #$38
        beq .sw
        lda tmp+2
        sec
        sbc #2
        cmp #19
        bcs .sw
        lda tmp+1
        sec
        sbc #4
        cmp #41
        bcs .sw
        jmp GKillP2
.sw     lda frame
        lsr
        bcc .x
        lda frame
        and #2
        bne .sw0
        lda hstate
        ora bttl
        bmi .x
        lda btn
        and #BT_CUT2
        bne .x
.sw0
        lda seed+1
        and #$38
        bne .sw2
        lda frame
        and #2
        bne .x
.sw2    lda estate
        cmp #ES_SPAWN
        beq .s
        cmp #ES_MOVE
        bne .x
.s      lda ex
        sta ox
        lda ey
        sta oy
        lda etype
        sta cleared+1
        lda tmp+4
        sta ex
        lda tmp+5
        sta ey
        lda seed+1
        ora #$40
        sta seed+1
        and #7
        tax
        lda VsPool3,x
        clc
        adc #$0F
        sta etype
        lda #ES_FROZEN
        sta estate
.x      rts

GCapP2:
        SUBROUTINE
        lda seed+1
        and #7
        tax
        lda VsPool3,x
        sta mapPos
        lda LBit8,x
        ora caps+1
        sta caps+1
        lda #0
        sta epat
        sta my
        sta seed+1
        lda #4
        sta flash
        SFX SFX_GEST
        rts

GKillP2:
        SUBROUTINE
        lda cleared
        sec
        sbc #$10
        sta cleared
        sed
        clc
        lda score
        adc #1
        bcs .n
        sta score
.n      cld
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
        lda cleared
        cmp #$10
        bcs .x
        lda #0
        sta ehp
        sta seed+1
.x      rts

VsPool3 .byte F_ANGEL, F_POLTER, F_BANSHEE, F_ONI, F_DEMON, F_YOKAI
        .byte F_HANTU, F_RAIJU

TowerSet:
        SUBROUTINE
        ldx #VS_XL
        jsr P1Spawn
        ldx #VS_XR
        jsr P2Spawn
        lda #159
        sta hy
        sta ey
        ldx #15
        lda #0
.z      sta sand,x
        dex
        bpl .z
        sta roomReq
        lda rng
        eor frame
        sta tmp
        ldy #<TowerBase
        ldx #0
.k      lda tmp
        and #3
        sta tmp+2
        txa
        and #2
        beq .e
        lda tmp+2
        ora #2
        eor tmp+1
        sta tmp+2
.e      lda tmp+2
        sta tmp+1
        tya
        sec
        sbc tmp+2
        sta bp0,x
        lda #>TowerBase
        sta bp0+1,x
        lsr tmp
        lsr tmp
        iny
        inx
        inx
        cpx #8
        bne .k
        lda frame
        lsr
        lsr
        eor rng
        and #7
        tax
        lda VsColors,x
        sta scarfT
        JMPBANK MAINBANK, EndFrame
