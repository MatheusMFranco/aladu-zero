        IF GAP == 0
WallCheck:
        SUBROUTINE
        sta tmp+2
        lda mode
        and #MD_VS
        ora wallp
        bne .ok
        ldy #3
.wl     lda hy
        sec
        sbc WallOffs,y
        tax
        lda tmp+2
        sty tmp+1
        jsr TerrainAt
        bne .blk
        ldy tmp+1
        dey
        bpl .wl
.ok     clc
        rts
.blk    sec
        rts
WallOffs .byte 5, 10, 15, 22

Snap:
        SUBROUTINE
        cmp #152
        bcc .l8
        cmp #160
        bcs .l8
        and #$FE
        bne .l2
.l8     and #$F8
.l2     sec
        sbc #1
        rts
        ENDIF

        IF GAP == 1
HeadHit:
        SUBROUTINE
        stx tmp+2
        lda mode
        and #MD_VS
        eor #MD_VS
        beq .r
        lda hx
Foot2:  stx tmp+2
        sta tmp+1
        clc
        adc #1
        jsr TerrainAt
        bne .r
        ldx tmp+2
        lda tmp+1
        clc
        adc #6
        jmp TerrainAt
.r      rts

TerrEdge:
        SUBROUTINE
        cmp #192
        lda #0
        bcs .l
        lda #31
.l      cpx #152
        bcc .j
        cpx #160
        bcs .j
        lda #0
        rts
.j      jmp TerrCol
        ENDIF

        IF GAP == 2
KernelEnd:
        sta WSYNC
        lda #0
        sta PF0
        sta PF1
        sta PF2
        sta COLUBK
        JMPBANK HUDBANK, Hud

Wait24: nop
        nop
        nop
        nop
        nop
        nop
        rts

        IF KBANK == 2
VsSky:
        SUBROUTINE
        lda #0
        sta PF1
        sta PF2
        sta GRP0
        sta ENABL
        sta GRP1
        sta ENAM0
        sta ENAM1
        ldy #15
.l      sta WSYNC
        dey
        bne .l
        jmp KernelEnd
        ENDIF
        ENDIF
