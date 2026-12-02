# PDF/DjVu page ranges per book (OT: printed page from the 1912 table of contents + 8)
OT_START = [("GEN",1),("EXO",69),("LEV",127),("NUM",168),("DEU",227),("JOS",277),("JDG",310),("RUT",343),("1SA",347),("2SA",391),("1KI",428),("2KI",471),("1CH",510),("2CH",549),("EZR",595),("NEH",608),("EST",628),("JOB",638),("PSA",680),("PRO",782),("ECC",816),("SNG",827),("ISA",833),("JER",899),("LAM",973),("EZK",980),("DAN",1049),("HOS",1069),("JOL",1079),("AMO",1083),("OBA",1090),("JON",1091),("MIC",1094),("NAM",1100),("HAB",1102),("HAG",1105),("ZEP",1108),("ZEC",1110),("MAL",1122)]
OT_END_PRINTED = 1127
OT = {}
for i,(b,s) in enumerate(OT_START):
    e = OT_START[i+1][1] if i+1 < len(OT_START) else OT_END_PRINTED+1
    OT[b] = (s+8, e+8)   # last page may be shared with next book
