VERSION_VCS         = 105

			IFNCONST TIA_BASE_ADDRESS
TIA_BASE_ADDRESS	= 0
			ENDIF

     IFNCONST TIA_BASE_READ_ADDRESS
TIA_BASE_READ_ADDRESS = TIA_BASE_ADDRESS
     ENDIF

     IFNCONST TIA_BASE_WRITE_ADDRESS
TIA_BASE_WRITE_ADDRESS = TIA_BASE_ADDRESS
     ENDIF

			SEG.U TIA_REGISTERS_WRITE
			ORG TIA_BASE_WRITE_ADDRESS

VSYNC       ds 1
VBLANK		ds 1
WSYNC		ds 1
RSYNC		ds 1
NUSIZ0		ds 1
NUSIZ1		ds 1
COLUP0		ds 1
COLUP1      ds 1
COLUPF      ds 1
COLUBK      ds 1
CTRLPF      ds 1
REFP0       ds 1
REFP1       ds 1
PF0         ds 1
PF1         ds 1
PF2         ds 1
RESP0       ds 1
RESP1       ds 1
RESM0       ds 1
RESM1       ds 1
RESBL       ds 1
AUDC0       ds 1
AUDC1       ds 1
AUDF0       ds 1
AUDF1       ds 1
AUDV0       ds 1
AUDV1       ds 1
GRP0        ds 1
GRP1        ds 1
ENAM0       ds 1
ENAM1       ds 1
ENABL       ds 1
HMP0        ds 1
HMP1        ds 1
HMM0        ds 1
HMM1        ds 1
HMBL        ds 1
VDELP0      ds 1
VDELP1      ds 1
VDELBL      ds 1
RESMP0      ds 1
RESMP1      ds 1
HMOVE       ds 1
HMCLR       ds 1
CXCLR       ds 1

			SEG.U TIA_REGISTERS_READ
			ORG TIA_BASE_READ_ADDRESS

CXM0P       ds 1
CXM1P       ds 1
CXP0FB      ds 1
CXP1FB      ds 1
CXM0FB      ds 1
CXM1FB      ds 1
CXBLPF      ds 1
CXPPMM      ds 1
INPT0       ds 1
INPT1       ds 1
INPT2       ds 1
INPT3       ds 1
INPT4       ds 1
INPT5       ds 1

			SEG.U RIOT
			ORG $280

SWCHA       ds 1

SWACNT      ds 1
SWCHB       ds 1
SWBCNT      ds 1
INTIM       ds 1

TIMINT  	ds 1

			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1
			ds 1

TIM1T       ds 1
TIM8T       ds 1
TIM64T      ds 1
T1024T      ds 1

            SEG
