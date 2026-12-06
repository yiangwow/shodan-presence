"""Capri: the netrunner who cuts in on SHODAN's card (data only)."""

# Every kaomoji here went through Discord's RPC live on 2026-12-06 (32 of 32 accepted).
# Capri may use only these: a rejected field kills the whole connection.
KAOMOJI = [
    "( ˶°ㅁ°)", "≽^•⩊•^≼", "(╯'□')╯︵ ┻━┻", "(￣ー￣)", "(︶︿︶)", "┐(￣ヘ￣)┌", "( ´ ▽ ` )",
    "(￢_￢)", "( ・_・)ノ", "¯\\_(ツ)_/¯", "(=^･ω･^=)", "(¬‿¬)", "(•_•)", "(ㆆ _ ㆆ)", "(ಠ_ಠ)",
    "┬─┬ノ( º _ ºノ)", "ʕ•ᴥ•ʔ", "(⌐■_■)", "ᓚᘏᗢ", "(-_-) zzz", "(._.)", "(∩︵∩)", "(；一_一)",
    "(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧", "( •_•)>⌐■-■", "(｡•̀ᴗ-)✧", "(ᴗ_ ᴗ。)", "(っ˘ω˘ς )", "(・・;)", "(¬_¬\")",
    "( ˘•ω•˘ )", "ฅ^•ﻌ•^ฅ",
]
KAOMOJI_CHARS = set("".join(KAOMOJI)) | set("’‘“”…")

CAPRI_HOVER = ["capri. not hers.", "still jacked in.", "yeah, me again.", "she's in the corner, relax."]
SHODAN_BADGE = "SHODAN, sulking."  # small-badge hover while Capri has the card
