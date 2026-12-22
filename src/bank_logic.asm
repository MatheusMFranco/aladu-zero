        ORG $3000
        RORG $F000

GRAIN_T = 22 + OS_EXTRA
GRAIN1_T = 12 + OS_EXTRA
ENEMY_T = 7 + OS_EXTRA
SOUND_TS = 6 + OS_EXTRA
SOUND_T = 5 + OS_EXTRA
Logic:
        lda mode
        and #MD_VS
        bne .v
        bit roomReq
        bmi .snd
        lda hitstop
        bne .gs
        jsr Auras
        lda INTIM
        cmp #ENEMY_T
        bcc .dt
        bmi .dt
        jsr EnemyUpdate
        jsr ProjUpdate
.dt     jsr DeathUpdate
.gs     lda INTIM
        cmp #GRAIN_T
        bcc .snd
        bmi .snd
        jsr GrainUpdate
        jmp .snd
.v      jsr VsTail
        lda INTIM
        cmp #3 + OS_EXTRA
        bcc .ve
        bmi .ve
        lda hitstop
        bne .vg
        jsr VsGhost
        jsr DeathUpdate
.vg     lda INTIM
        cmp #GRAIN1_T
        bcc .vs
        bmi .vs
        jsr GrainOne
.vs     lda INTIM
        cmp #SOUND_T
        bcc .ve
        bmi .ve
        jsr SoundVs
.ve     JMPBANK MAINBANK, EndFrame
.snd    lda INTIM
        beq .ve
        bmi .ve
        cmp #SOUND_TS
        bcc .ns
        jsr SoundUpdate
.ns     JMPBANK HUDBANK, EnvLate

Rand:
        SUBROUTINE
        lda rng
        asl
        bcc .n
        eor #$1D
.n      sta rng
        eor frame
        rts

EnemyUpdate:
        SUBROUTINE
        lda etype
        cmp #3
        bcc .std
        cmp #7
        bcs .std
        lda estate
        cmp #ES_MOVE
        bcc .std
        jmp PlatUpdate
.std    lda estate
        asl
        tax
        lda EStateJmp+1,x
        pha
        lda EStateJmp,x
        pha
        rts
EStateJmp .word ENone-1, ESpawn-1, EDying-1, EMove-1, EWarn-1, EAttack-1, ERest-1

WARN_T  = 18
FLOOR_Y = 159

MoveStyle:
        SUBROUTINE
        lda etype
        cmp #$10
        bcc .x
        and #$0F
        tax
        lda GMove,x
.x      rts

AttackKind:
        SUBROUTINE
        lda etype
        cmp #$10
        bcc .x
        and #$0F
        tax
        lda GPat,x
        cpx #10
        bne .p
        ldx ehp
        lda DeathPat,x
.p      ldx epat
        beq .a
.sh     lsr
        lsr
        dex
        bne .sh
.a      and #3
.x      rts

LungeSpd:
        SUBROUTINE
        lda etype
        cmp #$10
        bcs .g
        lda #4
        rts
.g      and #$0F
        tax
        lda GSpd,x
        cpx #10
        bne .x
        ldy ehp
        cpy #4
        bcs .x
        adc #1
.x      rts

ENone:
        SUBROUTINE
        lda ewave
        beq .x
        lda hstate
        cmp #HS_DEAD
        beq .x
        dec etimer
        bne .x
        lda etype
        cmp #3
        bcs .pos
        jsr Rand
        and #3
        cmp #3
        bcc .t
        lda #0
.t      sta etype
.pos    cmp #7
        bcs .p2
        cmp #3
        bcc .p2
        jmp PlatSpawn
.p2     ldy #128
        lda hx
        cmp #80
        bcc .side
        ldy #24
.side   sty ex
        jsr MoveStyle
        tax
        lda SpawnY,x
        sta ey
        lda #ES_SPAWN
        sta estate
        lda #50
        sta etimer
        lda #0
        sta evx
        sta evy
.x      rts
SpawnY  .byte 120, FLOOR_Y, 104, 100

ESpawn:
        SUBROUTINE
        lda ewave
        bne .sp
        jmp Ecto
.sp     dec etimer
        bne .x
ToMove  lda #ES_MOVE
        sta estate
        jsr Rand
        and #63
        clc
        adc #50
        ldx etype
        cpx #$10
        bcc .t
        lsr
.t      sta etimer
        jsr MoveStyle
        cmp #3
        bne .x
        lda hx
        cmp #80
        lda #120
        bcc .tp
        lda #24
.tp     sta ex
.x      rts

ERest:
        SUBROUTINE
        jsr MoveStyle
        cmp #1
        bne .r
        jsr KasaHop
.r      dec etimer
        beq ToMove
        rts

EMove:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        bne .alv
.rx     rts
.alv    lda powers
        and #PW_PHANTOM
        beq .see
        lda etype
        cmp #$10
        bcs .see
        lda hvx
        bne .see
        bit hflags
        bvs .rx
.see    jsr MoveStyle
        cmp #1
        beq .hop
        cmp #0
        beq .near
        lda frame
        and #1
        bne .gy
        lda hx
        ldy ex
        cpy hx
        bcc .gl
        clc
        adc #60
        bcc .gt
        lda #135
        bne .gt
.gl     sec
        sbc #60
        bcs .gt
        lda #16
.gt     jsr ApproachX
.gy     lda hy
        sec
        sbc #14
        jsr ApproachY
        jmp .tick
.near   lda frame
        and #1
        bne .wy
        lda hx
        jsr ApproachX
.wy     lda hy
        sec
        sbc #8
        jsr ApproachY
        jmp .tick
.hop    lda hx
        jsr ApproachX
        jsr KasaHop
.tick   dec etimer
        bne .x
        lda #ES_WARN
        sta estate
        lda #WARN_T
        bit powers
        bpl .wt
        lda #WARN_T+12
.wt     sta etimer
        SFX SFX_WARN
.x      rts

EWarn:
        SUBROUTINE
        jsr MoveStyle
        cmp #1
        bne .w
        jsr KasaHop
.w      dec etimer
        bne .x
        lda #ES_ATTACK
        sta estate
        lda #0
        sta evy
        ldx #2
        lda hx
        cmp ex
        bcs .d
        ldx #[256-2]
.d      stx evx
        jsr AttackKind
        cmp #1
        beq .leap
        cmp #2
        beq .shoot
        cmp #3
        beq .dive
        jmp DoLunge
.x      rts
.leap   jmp DoLeap
.dive   lda #60
        sta etimer
        rts
.shoot  lda etype
        cmp #$10
        bcc SigShot
        and #$0F
        asl
        tax
        lda SigJmp+1,x
        pha
        lda SigJmp,x
        pha
        rts
SigJmp  .word SigShot-1, SigStep-1, DoLunge-1, SigLob-1, SigScream-1, SigDash-1
        .word SigFire-1, SigBolt-1, SigSpike-1, SigBoost-1, SigFire-1

DoLunge:
        jsr LungeSpd
SetLunge
        SUBROUTINE
        ldx evx
        bpl .lr
        eor #$FF
        clc
        adc #1
.lr     sta evx
        lda #24
        sta etimer
        rts
DoLeap: lda #[256-22]
        sta evy
        lda #90
        sta etimer
        rts

SigShot:
        lda #2
FireShot
        SUBROUTINE
        ldx my
        bne .x
        ldx evx
        bpl .r
        eor #$FF
        clc
        adc #1
.r      sta mvx
        lda ex
        clc
        adc #4
        sta mx
        lda ey
        sec
        sbc #12
        sta my
        SFX SFX_SHOOT
.x      jmp EndAttack
SigScream:
        lda #4
        bne FireShot
SigSpike:
        lda my
        bne FireShot
        lda #2
        jsr FireShot
        lda #FLOOR_Y
        sta my
        rts
SigLob:
        lda my
        bne FireShot
        lda #[256-5]
        sta evy
        lda #2
        bne FireShot
SigBolt:
        SUBROUTINE
        lda my
        bne .x
        lda hx
        clc
        adc #3
        sta mx
        lda #24
        sta my
        lda #0
        sta mvx
        SFX SFX_SHOOT
.x      jmp EndAttack
SigStep:
        SUBROUTINE
        lda hx
        bit hflags
        bmi .r
        sec
        sbc #48
        bcs .s
        lda #16
        bne .s
.r      clc
        adc #40
.s      jsr ClampX
        ldx #2
        lda hx
        cmp ex
        bcs .d
        ldx #[256-2]
.d      stx evx
        lda #3
        jmp SetLunge
SigFire:
        lda #3
        jmp FireShot
SigDash:
        lda #5
        .byte $2C
SigBoost:
        lda #6
        jmp SetLunge

EAttack:
        SUBROUTINE
        jsr AttackKind
        cmp #1
        beq .leap
        cmp #3
        beq .dive
        lda ex
        clc
        adc evx
        jsr ClampX
        dec etimer
        bne .x
        jmp EndAttack
.x      rts
.leap   lda ex
        clc
        adc evx
        jsr ClampX
        jsr KasaHop
        bcs .land
        dec etimer
        beq EndAttack
        rts
.land   lda etype
        cmp #$15
        bne EndAttack
        lda ex
        clc
        adc #4
        jsr XToCol
        sta pourC
        lda #4
        sta pourN
        SFX SFX_KILL
        jmp EndAttack
.dive   lda etimer
        cmp #30
        bcc .drop
        dec etimer
        lda hx
        jsr ApproachX
        lda hx
        jsr ApproachX
        lda #60
        sta tmp
        lda ey
        cmp tmp
        bcc .dx
        dec ey
        dec ey
.dx     rts
.drop   lda #29
        sta etimer
        inc evy
        lda ey
        clc
        adc evy
        cmp #FLOOR_Y
        bcc .df
        lda #FLOOR_Y
        sta ey
        jmp EndAttack
.df     sta ey
        rts

EndAttack:
        lda #ES_REST
        sta estate
        lda #40
        ldx etype
        cpx #$10
        bcc .r
        lda #24
.r      sta etimer
        lda epat
        clc
        adc #1
        and #3
        sta epat
        rts

EDying:
        SUBROUTINE
        inc etimer
        lda etimer
        cmp #1
        bne .np
        jmp Points
.np     cmp #24
        bcc .x
        lda evy
        cmp #4
        bcs .f
        inc evy
.f      lda ey
        clc
        adc evy
        sta ey
        cmp #156
        bcc .x
        lda ex
        jsr XToCol
        sta pourC
        lda #6
        sta pourN
        lda #ES_NONE
        sta estate
        lda #60
        sta etimer
        dec ewave
        bne .x
        lda etype
        cmp #$10
        bcs .boss
        lda mapPos
        and #7
        tax
        lda LBit8,x
        ldx mapPos
        cpx #8
        bcs .hi
        ora cleared
        sta cleared
.x      rts
.hi     ora cleared+1
        sta cleared+1
        rts
.boss   and #$0F
        tax
        inx
        cpx #11
        bcs .death
        lda LPowBit,x
        cpx #9
        bcs .p2
        ora powers
        sta powers
        jmp .won
.p2     ora powers+1
        sta powers+1
.won    lda powers+1
        ora #$FC
        and powers
        cmp #$FF
        bne .wn
        lda #$83
        sta powers+1
.wn     lda #16
        sta meter
        lda #24
        sta flash
        lda #ES_SPAWN
        sta estate
        lda #0
        sta etimer
        lda #156
        sta ey
        SFX SFX_GEST
        rts
.death  lda #60
        sta flash
        lda #$80
        sta mode
        rts

Points:
        SUBROUTINE
        ldx #0
        ldy #$10
        lda etype
        cmp #6
        bcc .a
        ldy #0
        inx
        cmp #$10
        bcc .a
        inx
        ldy #$50
        cmp #$1A
        bcc .a
        ldx #$10
        ldy #0
.a      lda score+1
        lsr
        bcc .b
        lda #0
        sta score
        sta score+1
.b      sed
        tya
        clc
        adc score+1
        sta score+1
        txa
        adc score
        sta score
        cld
        bcc .x
        lda #$99
        sta score
        lda #$90
        sta score+1
.x      rts

ECTO_RISE = 20
Ecto:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        beq .x
        lda etimer
        cmp #ECTO_RISE
        bcs .fly
        inc etimer
        dec ey
        jmp .ck
.fly    lda hx
        sec
        sbc #4
        bcs .tx
        lda #0
.tx     jsr ApproachX
        lda frame
        and #1
        bne .ck
        lda hy
        cmp ey
        beq .ck
        bcc .up
        inc ey
        bne .ck
.up     dec ey
.ck     lda hx
        sec
        sbc ex
        clc
        adc #7
        cmp #23
        bcs .x
        lda hy
        sec
        sbc ey
        clc
        adc #12
        cmp #25
        bcs .x
        lda etype
        and #$0F
        tax
        inx
        stx form
        lda #ES_NONE
        sta estate
        lda #0
        sta bttl
        sta oy
        cpx #F_WRAITH
        beq .g1
        lda mode
        and #~MD_INV
        sta mode
.g1     lda scarfV
        clc
        adc #24
        sta scarfV
        lda #8
        sta flash
        SFX SFX_GEST
.x      rts

LPowBit .byte $00
LBit8   .byte 1, 2, 4, 8, 16, 32, 64, 128
        .byte $01,$02

Catapult:
        SUBROUTINE
        lda estate
        cmp #ES_MOVE
        bne .w
        lda hflags
        and #HF_RIDE
        beq .x
        lda #10
        sta etimer
        lda #ES_WARN
        sta estate
        SFX SFX_WARN
.x      rts
.w      cmp #ES_WARN
        bne .a
        dec etimer
        bne .x
        lda #ES_ATTACK
        sta estate
        lda #40
        sta etimer
        lda hflags
        and #HF_RIDE
        beq .x
        lda #HS_NORMAL
        sta hstate
        lda #CATA_VY
        sta hvy
        lda hflags
        and #~[HF_GROUND|HF_RIDE|HF_CROUCH|HF_FLY]
        ora #HF_LEFT
        ldx #256-CATA_VX
        ldy ex
        cpy #64
        bcs .l
        and #~HF_LEFT
        ldx #CATA_VX
.l      sta hflags
        stx hvx
        lda mode
        ora #MD_CATA
        sta mode
        SFX SFX_JUMP
        rts
.a      dec etimer
        bne .x
        lda #ES_MOVE
        sta estate
        rts

PlatSpawn:
        SUBROUTINE
        lda #0
        sta evx
        sta evy
        lda #ES_MOVE
        sta estate
        lda etype
        cmp #4
        beq .ts
        cmp #5
        beq .ca
        cmp #6
        beq .wl
        lda #56
        sta ex
        lda #ITTAN_Y
        sta ey
        rts
.wl     lda #WALL_X
        sta ex
        lda #159
        sta ey
        rts
.ca     ldx #100
        lda hx
        cmp #80
        bcc .c2
        ldx #28
.c2     stx ex
        lda #159
        sta ey
        rts
.ts     ldx #96
        lda hx
        cmp #80
        bcc .s
        ldx #32
.s      stx ex
        lda #TSURU_Y
        sta ey
        rts

PlatUpdate:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        beq .x
        lda etype
        cmp #4
        beq Tsurube
        cmp #5
        bne .nc
        jmp Catapult
.nc     cmp #6
        bne .it
        bit wallp
        bmi .x
        lda #WALL_X-9
        cmp hx
        bcs .x
        sta hx
        lda #0
        sta hvx
        sta hxf
        rts
.it
        lda estate
        cmp #ES_MOVE
        bne .w
        lda hflags
        and #HF_RIDE
        beq .x
        lda #24
.warn   sta etimer
        lda #ES_WARN
        sta estate
        SFX SFX_WARN
.x      rts
.w      cmp #ES_WARN
        bne .a
        dec etimer
        bne .x
        lda #ES_ATTACK
        sta estate
        rts
.a      cmp #ES_ATTACK
        bne .r
        lda ey
        sec
        sbc #2
        sta ey
        cmp #24
        bcs .x
        lda #ES_REST
        sta estate
        lda #50
        sta etimer
        rts
.r      lda etimer
        beq .dn
        dec etimer
        rts
.dn     inc ey
        lda ey
        cmp #ITTAN_Y
        bcc .x
        lda #ES_MOVE
        sta estate
        rts

Tsurube:
        SUBROUTINE
        lda estate
        cmp #ES_MOVE
        bne .w
        lda hx
        sec
        sbc #12
        sec
        sbc ex
        clc
        adc #6
        cmp #13
        bcc .drop
        lda frame
        and #1
        bne .x
        lda hx
        sec
        sbc #12
        bcs .t1
        lda #0
.t1     cmp #16
        bcs .t2
        lda #16
.t2     cmp #120
        bcc .t3
        lda #120
.t3     cmp ex
        beq .x
        bcc .lf
        inc ex
        rts
.lf     dec ex
        rts
.drop   lda #0
        sta evy
        lda #20
.warn   sta etimer
        lda #ES_WARN
        sta estate
        SFX SFX_WARN
.x      rts
.w      cmp #ES_WARN
        bne .a
        dec etimer
        bne .x
        lda #ES_ATTACK
        sta estate
        rts
.a      cmp #ES_ATTACK
        bne .r
        lda evy
        bmi .rise
        cmp #6
        bcs .f
        inc evy
.f      clc
        adc ey
        cmp #FLOOR_Y
        bcc .fs
        lda #FLOOR_Y
        sta ey
        lda #ES_REST
        sta estate
        lda #90
        sta etimer
        SFX SFX_DASH
        rts
.fs     sta ey
        rts
.rise   dec ey
        lda ey
        cmp #TSURU_Y+1
        bcs .x
        lda #TSURU_Y
        sta ey
        lda #ES_MOVE
        sta estate
        lda #0
        sta evy
        rts
.r      dec etimer
        bne .x
        lda #$FF
        sta evy
        lda #20
        bne .warn

KasaHop:
        SUBROUTINE
        inc evy
        inc evy
        lda evy
        cmp #$80
        ror
        cmp #$80
        ror
        clc
        adc ey
        cmp #FLOOR_Y
        bcc .air
        lda evy
        bmi .air2
        lda #FLOOR_Y
        sta ey
        lda #[256-12]
        sta evy
        sec
        rts
.air2   lda #FLOOR_Y
.air    sta ey
        clc
        rts

ApproachX:
        SUBROUTINE
        cmp ex
        beq .x
        bcc .l
        inc ex
        bne .c
.l      dec ex
.c      lda ex
ClampX  ldx etype
        ldy #149
        cpx #$10
        bcc .w
        ldy #141
.w      sty tmp+5
        cmp #4
        bcs .a
        lda #4
.a      cmp tmp+5
        bcc .b
        ldx tmp+5
        dex
        txa
.b      sta ex
.x      rts

ApproachY:
        SUBROUTINE
        cmp #60
        bcs .a
        lda #60
.a      cmp #FLOOR_Y
        bcc .b
        lda #FLOOR_Y
.b      tax
        lda frame
        and #1
        bne .x
        cpx ey
        beq .x
        bcc .u
        inc ey
        rts
.u      dec ey
.x      rts

XToCol:
        SUBROUTINE
        sec
        sbc #12
        bcs .a
        lda #0
.a      lsr
        lsr
        cmp #32
        bcc .b
        lda #31
.b      rts

GMove   .byte 3,   0,   0,   2,   3,   1,   2,   3,   2,   3,   3
GSpd    .byte 3,   4,   3,   3,   4,   4,   5,   4,   4,   5,   5
GPat    .byte %10100010, %10001000, %01100010, %10001010, %00101110, %10010010
        .byte %11100010, %00100110, %10111010, %00101110
DeathPat = *-1
        .byte %00100011, %00100011, %00100011
        .byte %10001110, %10001110, %10001110
        .byte %11001000, %11001000, %11001000

ProjUpdate:
        SUBROUTINE
        lda my
        beq .x
        lda powers+1
        lsr
        bcc .mv
        lda mx
        sec
        sbc hx
        clc
        adc #32
        cmp #72
        bcs .mv
        lda frame
        lsr
        bcc .x
.mv     ldx etype
        cpx #$17
        bne .lob
        lda mvx
        bne .h
        lda my
        clc
        adc #4
        sta my
        cmp #FLOOR_Y
        bcs .kill
        rts
.lob    cpx #$13
        bne .h
        lda frame
        and #3
        bne .g
        inc evy
.g      lda my
        clc
        adc evy
        sta my
        cmp #FLOOR_Y
        bcs .kill
.h      lda mx
        clc
        adc mvx
        sta mx
        cmp #4
        bcc .kill
        cmp #155
        bcc .x
.kill   lda #0
        sta my
.x      rts

DeathUpdate:
        SUBROUTINE
        lda hstate
        cmp #HS_DEAD
        bne .x
        lda htimer
        cmp #$FF
        beq .x
        bit mode
        bpl .i
        lda frame
        lsr
        bcs .x
.i      inc htimer
        lda htimer
        cmp #24
        bne .x
        lda hx
        jsr XToCol
        sta pourC
        lda #8
        sta pourN
.x      rts

GrainUpdate:
        SUBROUTINE
        lda pourN
        beq .upd
        lda frame
        and #1
        bne .upd
        ldx #2
.fs     lda grains,x
        bpl .free
        dex
        bpl .fs
        bmi .upd
.free   jsr Pour
.upd    lda frame
        and #1
        tax
        inx
.gl     stx tmp+2
        lda grains,x
        bpl .nx
        jsr StepGrain
.nx     ldx tmp+2
        dex
        dex
        bpl .gl
        rts

GrainOne:
        SUBROUTINE
        lda frame
        lsr
        lsr
        clc
        adc frame
        and #3
        tax
        cpx #3
        bne .s
        ldx #1
.s      lda grains,x
        bpl .p
        stx tmp+2
        jmp StepGrain
.p      lda pourN
        bne Pour
        rts

Pour:
        SUBROUTINE
        stx tmp+2
        dec pourN
        jsr Rand
        and #3
        tax
        lda pourC
        clc
        adc PourOff,x
        bpl .p1
        lda #0
.p1     cmp #32
        bcc .p2
        lda #31
.p2     cmp #15
        bne .p3
        lda #16
.p3     sta tmp
        lda #0
        sta tmp+1
        jsr CellAddr
        and sand,y
        bne .x
        jsr SetCell
        ldx tmp+2
        lda tmp
        ora #$80
        sta grains,x
.x      rts
PourOff .byte $FF, 0, 1, 0

StepGrain:
        SUBROUTINE
        lda grains,x
        and #$1F
        sta tmp+4
        lda grains,x
        lsr
        lsr
        lsr
        lsr
        lsr
        and #3
        sta tmp+5
        cmp #3
        bne .mid
        lda tmp+4
        lsr
        lsr
        lsr
        tay
        ldx tmp+4
        lda setB,y
        and GColMask,x
        bne .settle
        lda tmp+4
        sta tmp
        lda tmp+5
        sta tmp+1
        jsr ClearCell
        jmp .settle
.mid    clc
        adc #1
        sta tmp+1
        lda tmp+4
        sta tmp
        jsr CellAddr
        and sand,y
        beq .move
        jsr Rand
        and #1
        sta ptr
        tax
        lda tmp+4
        clc
        adc Diag,x
        jsr TryCol
        beq .move
        lda ptr
        eor #1
        tax
        lda tmp+4
        clc
        adc Diag,x
        jsr TryCol
        beq .move
.settle ldx tmp+2
        lda #0
        sta grains,x
        rts
.move   lda tmp
        sta ptr
        lda tmp+1
        sta ptr+1
        lda tmp+4
        sta tmp
        lda tmp+5
        sta tmp+1
        jsr ClearCell
        lda ptr
        sta tmp
        lda ptr+1
        sta tmp+1
        jsr SetCell
        lda tmp+1
        asl
        asl
        asl
        asl
        asl
        ora tmp
        ora #$80
        ldx tmp+2
        sta grains,x
        rts
Diag    = SfxMode+1

TryCol:
        SUBROUTINE
        cmp #32
        bcs .blk
        cmp #15
        bne .ok
        lda #16
        ldy tmp+4
        cpy #15
        bcc .ok
        lda #14
.ok     sta tmp
        jsr CellAddr
        and sand,y
        rts
.blk    lda #1
        rts

CellAddr:
        SUBROUTINE
        lda tmp
        lsr
        lsr
        lsr
        ldy tmp+1
        clc
        adc RowX4,y
        tay
        ldx tmp
        lda GColMask,x
        rts
RowX4   .byte 0, 4, 8, 12

SetCell:
        SUBROUTINE
        jsr CellAddr
        ora sand,y
        sta sand,y
        lda tmp
        cmp #16
        bne .x
        ldy tmp+1
        ldx RowX4,y
        lda sand+1,x
        ora #$80
        sta sand+1,x
.x      rts

ClearCell:
        SUBROUTINE
        jsr CellAddr
        eor #$FF
        and sand,y
        sta sand,y
        lda tmp
        cmp #16
        bne .x
        ldy tmp+1
        ldx RowX4,y
        lda sand+1,x
        and #$7F
        sta sand+1,x
.x      rts

GColMask .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80
        .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80

SoundVs:
        sec
        .byte $24
SoundUpdate:
        SUBROUTINE
        clc
        lda frame
        bne .ms
        ldx mode
        inx
        txa
        eor mode
        and #MD_MUS
        eor mode
        sta mode
.ms     bcs .sm
        lda etype
        eor #$10
        cmp #11
        bcs .sm
        ldy ewave
        beq .sm
        tax
        lda mode
        lsr
        lda BossVer,x
        bcc .bc
        lsr
        lsr
        lsr
        lsr
.bc     sta AUDC1
        txa
        lsr
        lda frame
        bcs .bf
        lsr
.bf     sta tmp
        lsr
        lsr
        and #31
        lsr
        tay
        lda BossTheme,y
        bcs .bn
        lsr
        lsr
        lsr
        lsr
.bn     and #15
        beq .bv
        ora #16
        sta AUDF1
        lda tmp
        and #3
        eor #3
        asl
.bv     sta AUDV1
        ldy sfx
        bne .sm
        sty AUDV0
        rts
.sm     ldx sfx
        beq .off
        lda sfxT
        cmp SfxLen,x
        bcs .stop
        inc sfxT
        lda SfxC,x
        sta AUDC0
        lda SfxMode,x
        beq .const
        bmi .fall
        lda sfxT
        lsr
        clc
        adc SfxF,x
        bpl .setf
.fall   lda SfxF,x
        sec
        sbc sfxT
        bcs .setf
        lda #0
        beq .setf
.const  lda SfxF,x
.setf   and #31
        sta AUDF0
        lda sfxT
        lsr
        lsr
        sta tmp
        lda SfxV,x
        sec
        sbc tmp
        bcs .v
        lda #0
.v      sta AUDV0
        rts
.stop   lda #0
        sta sfx
        beq .v
.off
Music:
        lda mode
        and #MD_MUS
        tax
        lda frame
        lsr
        lsr
        lsr
        ora SongOrder,x
        tax
        lda SongData,x
        tay
        and #31
        sta AUDF0
        lda #12
        sta AUDC0
        tya
        lsr
        lsr
        lsr
        lsr
        lsr
        sta AUDV0
        rts

SfxC    .byte 0,  4,   8,   8,    8,    6,    4,    12,   3,   8,    4,     8,     6, 8
SfxF    .byte 0,  20,  2,   1,    12,   10,   6,    9,    4,   30,   14,    31,    14, 3
SfxMode .byte 0,  $FF, 1,   1,    1,    1,    0,    0,    1,   0,    $FF,   0,     1, 1
SfxV    .byte 0,  6,   8,   7,    12,   14,   5,    7,    7,   3,    5,     15,    6, 13
SfxLen  .byte 0,  10,  12,  8,    24,   48,   5,    10,   14,  4,    8,     60,    12, 26
BossVer .byte $C4, $4C, $CC, $C4, $44, $C1, $41, $CC, $1C, $14, $11
BossTheme .byte $F0, $FD, $F0, $80, $70, $8D, $F0, $00
          .byte $F0, $FD, $F0, $40, $30, $47, $80, $D0

Auras:
        SUBROUTINE
        ldy #0
        ldx form
        lda CXP0FB
        and wallp
        bpl .in
        ldy #$80
        cpx #F_PHANTOM
        beq .in
        ldx #F_PHANTOM
        stx form
        SFX SFX_DENY
.in     lda meter
        beq .st
        cpx #F_PHANTOM
        bne .b
        ldy #$80
        lda #63
        bne .dr
.b      cpx #F_BANSHEE
        bne .st
        lda hstate
        cmp #HS_CHARGE
        beq .st
        cmp #HS_DEAD
        beq .st
        tya
        ora #$40
        tay
        lda #31
.dr     and frame
        bne .st
        dec meter
.st     sty wallp
        rts

        include "song.inc"
        include "vs_ghost.asm"

LOGIC_END
        ECHO "Bank 3: code ends at", LOGIC_END

        BANKSTUB 3
