        processor 6502
        include "vcs.h"
        include "macro.h"
        include "vars.asm"
        include "tv.inc"

MAINBANK    = 7
LOGICBANK   = 3
MAPBANK     = 4
HUDBANK     = 6
ITTAN_Y     = 144
TSURU_Y     = 31
BankSwitch  = $FFE0
OS_EXTRA    = TV_50HZ * 29
VBLANK_T    = 37 + [TV_50HZ * 30]
OVERSCAN_T  = 43 + OS_EXTRA
DISP_DATA   = $F800
HUD_COLOR   = TVC_42

WALK_ACC  = 3
WALK_MAX  = 20
RAGE_MAX  = 30
GRAV      = 3
JUMP_V    = 256-52
JUMP_V2   = 256-44
FALL_MAX  = 40
DASH_V    = 44
DASH_T    = 14
ORB_FLY   = 50
ORB_UP    = 59
REFL_V    = 5
SHIELD_T  = 44
SHIELD_OFF = 14
SPIKE_T   = 16
ULT_FLASH = 32
AURA_PUSH = 12
DOWN_HOLD = 8
DASH_INV  = DASH_T-6
BOOST_V   = 6
BOOST_L   = 4
BOOST_R   = 144
BOOST_COST = 8
DASH_COST = 1
FLY_V     = 16
CLIMB_HOP = 256-24
WALL_X    = 141
CATA_VX   = 80
CATA_VY   = 256-40
GEST_WIN  = 12

SFX_JUMP  = 1
SFX_DASH  = 2
SFX_SLASH = 3
SFX_KILL  = 4
SFX_DEATH = 5
SFX_GEST  = 6
SFX_WARN  = 7
SFX_SHOOT = 8
SFX_POUR  = 9
SFX_CHARGE = 10
SFX_THUNDER = 11
SFX_DENY  = 12
SFX_BOOST = 13

        MAC SFX
        lda #{1}
        sta sfx
        lda #0
        sta sfxT
        ENDM

        MAC JMPBANK
        lda #>[{2}-1]
        pha
        lda #<[{2}-1]
        pha
        ldx #{1}
        jmp BankSwitch
        ENDM

        MAC JMPKB
        jsr GetKB
        lda #>[{1}-1]
        pha
        lda #<[{1}-1]
        pha
        jmp BankSwitch
        ENDM

        MAC BANKSTUB
        ORG [{1}*$1000]+$0FE0
        RORG $FFE0
        lda $FFF4,x
        rts
        sei
        cld
        lda $FFF4+MAINBANK
        jmp Start
        ORG [{1}*$1000]+$0FFC
        RORG $FFFC
        .word $FFE4
        .word $FFE4
        ENDM

        SEG CODE

        include "kshared.inc"

KBANK   SET 0
        include "bank_disp.asm"
KBANK   SET 1
        include "bank_disp.asm"
KBANK   SET 2
        include "bank_disp.asm"

        include "bank_logic.asm"
        include "bank_map.asm"
KBANK   SET 5
        include "bank_disp.asm"
        include "bank_hud.asm"

        include "bank_main.asm"

ASM_DONE = 1
