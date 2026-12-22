VERSION_MACRO         = 105

            MAC SLEEP
.CYCLES     SET {1}

                IF .CYCLES < 2
                    ECHO "MACRO ERROR: 'SLEEP': Duration must be > 1"
                    ERR
                ENDIF

                IF .CYCLES & 1
                    IFNCONST NO_ILLEGAL_OPCODES
                        nop 0
                    ELSE
                        bit VSYNC
                    ENDIF
.CYCLES             SET .CYCLES - 3
                ENDIF

                REPEAT .CYCLES / 2
                    nop
                REPEND
            ENDM

            MAC VERTICAL_SYNC
                LDA #$02
                STA WSYNC
                STA VSYNC
                STA WSYNC
                STA WSYNC
                LSR
                STA WSYNC
                STA VSYNC
            ENDM

            MAC CLEAN_START
                sei
                cld

                ldx #0
                txa
                tay
.CLEAR_STACK    dex
                txs
                pha
                bne .CLEAR_STACK

            ENDM

            MAC SET_POINTER
.POINTER    SET {1}
.ADDRESS    SET {2}

                LDA #<.ADDRESS
                STA .POINTER
                LDA #>.ADDRESS
                STA .POINTER+1

            ENDM
