        ORG $4000
        RORG $F000

ZONE_UMBRAL   = 5
DOOR_POS    = 11
SECRET_POS  = 14
ZONE_SHRINE = 6
ZONE_VS     = 7
ETYPE_DEATH = $1A
DEATH_HP    = 9
END_T       = 112

MapStart:
        jsr NewRun
        JMPBANK MAINBANK, EndFrame

MapRestart:
        jsr NewRun
        JMPBANK MAINBANK, EndFrame

BankRide:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        bcs .x
        bit mode
        bvs .x
        lda hvy
        bmi .x
        lda form
        cmp #F_POLTER
        bne .x
        lda bttl
        and #$3F
        beq .x
        cmp #ORB_FLY
        bcs .o2
        lda #13
        sta tmp+1
        ldx by
        dex
        dex
        dex
        lda bx
        jsr RideOn
.o2     lda mode
        and #MD_VS
        bne .x
        lda oy
        beq .x
        lda #13
        sta tmp+1
        ldx oy
        dex
        dex
        dex
        lda ox
        jmp RideOn
.x      rts

RideOn:
        SUBROUTINE
        stx tmp+2
        sta tmp+3
        lda hx
        clc
        adc #6
        sec
        sbc tmp+3
        cmp tmp+1
        bcs .x
        lda hy
        sec
        sbc tmp+2
        clc
        adc #3
        cmp #12
        bcs .x
        lda tmp+2
        sta hy
        lda #0
        sta hvy
        sta hyf
        lda hflags
        ora #HF_GROUND
        sta hflags
.x      rts

MapUpdate:
        SUBROUTINE
        lda mode
        and #MD_VS
        beq .story
        jmp VsUpdate
.story  bit roomReq
        bvc .nr
        lda roomReq
        and #3
        tax
        cpx #2
        bcs .vy
        lda DirX,x
        sta hx
        bcc .ec
.vy     lda DirY-2,x
        sta hy
.ec     jsr EnterCell
        jmp .done
.nr     lda hstate
        cmp #HS_DEAD
        bne .alive
        lda htimer
        cmp #100
        bcc .done
        bit mode
        bpl .new
        cmp #END_T
        bcc .done
        JMPBANK HUDBANK, Ending
.new    jsr NewRun
        jmp .done
.alive  lda mode
        and #MD_SPLAT
        beq .al2
        jsr KillHero
        lda #6
        sta flash
        jmp .done
.al2    lda hitstop
        bne .nl
        jsr BankRide
        jsr LadderUpdate
        jsr AngelFly
.nl
        jsr Locked
        bcc .free
        lda hx
        cmp #4
        bcs .l1
        lda #4
.l1     cmp #146
        bcc .l2
        lda #145
.l2     sta hx
        jmp .vert
.free   lda hx
        cmp #4
        bcs .nw
        jsr GoWest
        jmp .done
.nw     cmp #146
        bcc .vert
        jsr GoEast
        jmp .done
.vert   lda hy
        cmp #172
        bcc .nd
        jsr GoDown
        jmp .done
.nd     cmp #16
        bcs .done
        lda mode
        asl
        eor hvy
        bpl .done
        jsr GoUp
.done   JMPBANK LOGICBANK, Logic

AngelFly:
        SUBROUTINE
        lda form
        cmp #F_ANGEL
        bne .o
        lda meter
        beq .x
        lda hstate
        cmp #HS_DEAD
        bcs .x
        lda mode
        and #MD_CATA
        bne .x
        lda hflags
        ora #HF_FLY
        sta hflags
        lda frame
        and #15
        bne .x
        lda meter
        cmp #16
        bcs .x
        inc meter
.x      rts
.o      bit hflags
        bvc .x
        lda hflags
        and #~HF_FLY
        sta hflags
        rts

LadderUpdate:
        SUBROUTINE
        lda hstate
        beq .go
        cmp #HS_CLIMB
        bne .rx
.go     ldx #NLAD-1
.lr     lda room
        and #$7F
        cmp #18
        bcs .e
.l      cmp LadR,x
        bne .nx
        lda LadX,x
        bit room
        bpl .n
        eor #$FF
        sec
        adc #148
.n      sta tmp
        lda hstate
        bne .c
        bit mode
        bvs .rx
        jsr LadGrab
        lda hstate
        bne .rx
        beq .nr
.c      lda tmp
        clc
        adc #2
        cmp hx
        beq LadClimb
.nr     dex
        bpl .lr
        bmi .e
.nx     dex
        bpl .l
.e
        lda hstate
        beq .rx
        jmp LadFree
.rx     rts

LadGrab:
        SUBROUTINE
        lda joy
        and #$10
        bne .down
        lda hx
        sec
        sbc tmp
        clc
        adc #10
        cmp #25
        bcs .x
        lda hy
        cmp LadT,x
        bcc .x
        beq .x
        lda #LAD_B+16
        cmp hy
        bcc .x
        lda #LAD_B
        cmp hy
        bcs .grab
        sta hy
        bcc .grab
.down   lda joy
        and #$20
        bne .x
        lda hy
        cmp LadT,x
        bne .x
        lda hx
        sec
        sbc tmp
        clc
        adc #2
        cmp #9
        bcs .x
.grab   lda #HS_CLIMB
        sta hstate
        lda tmp
        clc
        adc #2
        sta hx
        lda #0
        sta hvx
        sta hvy
        sta hxf
        sta hyf
        sta htimer
        lda hflags
        and #HF_LEFT
        sta hflags
.x      rts

LadClimb:
        SUBROUTINE
        lda joy
        and #$C0
        cmp #$C0
        bne LadHop
        lda frame
        and #1
        clc
        adc #1
        sta tmp
        lda joy
        and #$10
        bne .nu
        lda hy
        sec
        sbc tmp
        cmp LadT,x
        beq .top
        bcc .top
        sta hy
        rts
.top    lda LadT,x
        sta hy
        lda #HF_GROUND
        ora hflags
        sta hflags
        bne LadFree
.nu     lda joy
        and #$20
        bne .x
        lda hy
        clc
        adc tmp
        cmp #LAD_B
        bcs .bot
        sta hy
.x      rts
.bot    lda #LAD_B
        sta hy
LadFree:
        lda #HS_NORMAL
        sta hstate
        rts
LadHop:
        ldy #WALK_MAX
        and #$40
        bne .r
        ldy #256-WALK_MAX
.r      sty hvx
        tya
        and #HF_LEFT
        sta tmp
        lda hflags
        and #~HF_LEFT
        ora tmp
        sta hflags
        lda #CLIMB_HOP
        sta hvy
        bne LadFree

Locked:
        SUBROUTINE
        lda etype
        cmp #$10
        bcc .no
        lda ewave
        beq .no
        sec
        rts
.no     clc
        rts

GoWest:
        SUBROUTINE
        lda mapPos
        cmp #SECRET_POS
        bne .ns
        lda #DOOR_POS
        sta mapPos
        bne .enter
.ns     lda zone
        cmp #ZONE_SHRINE
        bne .z
        lda mapPos
        bne .move
        lda #0
        sta zone
        beq .zone
.z      cmp #ZONE_UMBRAL
        beq .block
        lda mapPos
        and #3
        bne .move
        lda mapPos
        cmp #8
        bne .block
        inc zone
.zone   lda #0
        sta cleared
        sta cleared+1
        lda #3
        sta mapPos
        bne .enter
.move   dec mapPos
.enter  lda #0
        jmp DeferCell
.block  lda #4
        sta hx
        rts

GoEast:
        SUBROUTINE
        lda zone
        cmp #ZONE_SHRINE
        bne .nsh
        lda mapPos
        jmp .nd
.nsh    cmp #ZONE_UMBRAL
        bcs .block
        lda mapPos
        cmp #DOOR_POS
        bne .nd
        bit wallp
        bmi .sec
        jsr IsCleared
        beq .block
.sec
        lda #SECRET_POS
        sta mapPos
        bne .go
.nd     and #3
        cmp #3
        beq .block
        cmp #2
        bne .in
        lda mapPos
        cmp #SECRET_POS
        beq .block
.in     inc mapPos
.go     lda #1
        jmp DeferCell
.block  lda #145
        sta hx
        rts

GoDown:
        SUBROUTINE
        lda zone
        cmp #ZONE_UMBRAL
        bcs .die
        lda mapPos
        cmp #8
        bcs .die
        adc #4
        sta mapPos
        lda #2
        jmp DeferCell
.die    lda #164
        sta hy
        jmp KillHero

GoUp:
        SUBROUTINE
        lda mapPos
        cmp #4
        bcc .x
        cmp #12
        bcs .x
        sbc #3
        sta mapPos
        lda #4
        cmp meter
        bcc .m
        sta meter
.m
        lda #3
        jmp DeferCell
.x      rts

KillHero:
        SUBROUTINE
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
        lda #5
        sta hitstop
        SFX SFX_DEATH
        rts

NewRun:
        SUBROUTINE
        lda rng
        sta seed
        eor frame
        sta seed+1
        lda score+1
        ora #1
        sta score+1
        lda #ZONE_SHRINE
        sta zone
        lda #0
        sta cleared
        sta cleared+1
        sta mapPos
        sta hstate
        sta htimer
        sta hvx
        sta hvy
        sta boostT
        lda #100
        sta hx
        lda #159
        sta hy
        lda #HF_GROUND|HF_LEFT
        sta hflags
        lda #8
        sta meter
        jsr ClearRoom
        lda #L_SHRINE
        sta room
        rts

DeferCell:
        ora #$40
        sta roomReq
        lda hitstop
        cmp #2
        bcs .r
        lda #2
        sta hitstop
.r      rts
DirX    .byte 142, 6
DirY    .byte 10, 160

ClearRoom:
        SUBROUTINE
        lda #$80
        sta roomReq
        lda #ES_NONE
        sta estate
        lda #0
        sta my
        sta pourN
        sta grains
        sta grains+1
        sta grains+2
        sta bttl
        sta oy
        sta ewave
        sta etype
        sta epat
        lda #90
        sta etimer
        rts

EnterCell:
        SUBROUTINE
        jsr ClearRoom
        lda zone
        cmp #ZONE_UMBRAL
        bne .z
        lda #L_UMBRAL
        sta room
        lda #ETYPE_DEATH
        sta etype
        lda #1
        sta ewave
        lda #DEATH_HP
        sta ehp
        lda #120
        sta etimer
        rts
.z      cmp #ZONE_SHRINE
        bne .z2
        lda mapPos
        bne .east
        lda #L_SHRINE
        sta room
        rts
.east   tax
        lda EastGroup,x
        tax
        jmp .kind
.z2     jsr Masks
        lda mapPos
        cmp #SECRET_POS
        bne .nsec
        lda #L_SHRINE
        sta room
        lda #16
        sta meter
        lda #$FF
        sta cleared
        sta cleared+1
        lda #20
        sta flash
        SFX SFX_GEST
        rts
.nsec   cmp tmp+2
        beq .gA
        lda tmp+3
        clc
        adc #8
        cmp mapPos
        beq .gB
        lda tmp+4
        clc
        adc #4
        cmp mapPos
        bne .regular
        lda #L_SHRINE
        sta room
        lda #16
        sta meter
        SFX SFX_GEST
        rts
.gA     lda #0
        beq .guard
.gB     lda #1
.guard  sta tmp+5
        lda zone
        asl
        ora tmp+5
        jsr GuardOf
        sta tmp+5
        and #1
        clc
        adc #L_ARENA1
        sta room
        ldx tmp+5
        inx
        jsr MHasPower
        bne .x
        lda tmp+5
        ora #$10
        sta etype
        lda #1
        sta ewave
        ldx tmp+5
        lda GHp,x
        sta ehp
        lda #60
        sta etimer
.x      rts
.regular
        lda mapPos
        and #3
        tax
        lda mapPos
        lsr
        lsr
        tay
        lda #0
        sta tmp+5
        cpy #2
        bcs .nod
        lda tmp,y
        and Bit4,x
        beq .nod
        inc tmp+5
.nod    cpy #0
        beq .nou
        lda tmp-1,y
        and Bit4,x
        beq .nou
        lda tmp+5
        ora #2
        sta tmp+5
.nou    ldx zone
        lda ZoneGroup4,x
        ora tmp+5
        tax
.kind   lda KindCount,x
        sta tmp+4
        lda KindStart,x
        sta tmp+3
        lda mapPos
        jsr Hash
        sta tmp+2
        and #7
.mod    cmp tmp+4
        bcc .md
        sbc tmp+4
        bcs .mod
.md     clc
        adc tmp+3
        tax
        lda KindList,x
        bit tmp+2
        bpl .nm
        ora #$80
.nm     sta room
        lda mapPos
        cmp #3
        beq .x2
        jsr IsCleared
        bne .x2
        lda mapPos
        cmp #DOOR_POS
        bne .nw
        lda #6
        sta etype
        lda #1
        sta ewave
        sta etimer
        rts
.nw
        lda tmp+2
        lsr
        lsr
        and #7
        ldx zone
        cmp TrapOdds,x
        bcs .foes
        ldx #3
        lda tmp+2
        lsr
        bcc .t1
        ldx #5
        bne .tt
.t1     bit tmp+2
        bvc .tt
        ldx #4
.tt     stx etype
        lda #1
        sta ewave
        sta etimer
        rts
.foes   lda zone
        cmp #ZONE_SHRINE
        bne .f2
        lda #0
.f2     clc
        adc #2
        lsr
        sta ewave
        lda tmp+2
        and #$20
        beq .x2
        inc ewave
.x2     rts

Masks:
        SUBROUTINE
        lda #$50
        jsr Hash
        and #3
        cmp #3
        bne .a
        lda #1
.a      sta tmp+2
        lda #$51
        jsr Hash
        and #3
        cmp #3
        bne .b
        lda #0
.b      clc
        adc #1
        sta tmp+3
        lda #$52
        jsr Hash
        and #3
        sta tmp+4
        lda #15
        ldx tmp+2
        and NotBit4,x
        ldx tmp+4
        and NotBit4,x
        sta tmp+5
        lda #$40
        jsr Hash
        and tmp+5
        bne .m0
        lda tmp+5
        eor #$FF
        clc
        adc #1
        and tmp+5
.m0     sta tmp
        lda #15
        ldx tmp+4
        and NotBit4,x
        ldx tmp+3
        and NotBit4,x
        sta tmp+5
        lda #$41
        jsr Hash
        and tmp+5
        bne .m1
        lda tmp+5
        eor #$FF
        clc
        adc #1
        and tmp+5
.m1     sta tmp+1
        rts

Hash:
        SUBROUTINE
        eor seed
        jsr .mix
        eor seed+1
        clc
        adc zone
.mix    sta ptr
        and #$3F
        tax
        lda ptr
        lsr
        lsr
        lsr
        eor HashT,x
        rts

GuardOf:
        SUBROUTINE
        sta tmp+5
        lda seed
        and #3
        tax
        lda #0
        ldy tmp+5
        beq .add
.mul    clc
        adc GMul,x
        dey
        bne .mul
.add    sta tmp+5
        lda seed
        lsr
        lsr
        and #7
        clc
        adc tmp+5
.m10    cmp #10
        bcc .x
        sbc #10
        bcs .m10
.x      rts
GMul    .byte 1, 3, 7, 9

MHasPower:
        SUBROUTINE
        lda PowBit4,x
        cpx #9
        bcs .hi
        and powers
        rts
.hi     and powers+1
        rts
PowBit4 .byte $00,$01,$02,$04,$08,$10,$20,$40,$80,$01,$02

IsCleared:
        SUBROUTINE
        lda mapPos
        and #7
        tax
        lda Bit8,x
        ldx mapPos
        cpx #8
        bcs .hi
        and cleared
        rts
.hi     and cleared+1
        rts

Bit4    .byte 1, 2, 4, 8
NotBit4 .byte $FE, $FD, $FB, $F7
Bit8    .byte 1, 2, 4, 8, 16, 32, 64, 128
TrapOdds .byte 2, 3, 3, 4, 4, 0, 1
EastGroup .byte 0, 0, 8, 4
GHp     .byte 3, 3, 3, 3, 3, 4, 4, 3, 4, 4

        include "versus.asm"
        include "maptab.inc"

MAP_END
        ECHO "Bank 4: code ends at", MAP_END

        BANKSTUB 4
