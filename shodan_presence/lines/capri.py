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

# Hand-picked 2026-12-17, USER approved. Permanent: grown lines retire after three weeks, these do not.
# Mostly her own life. Her grown pool had drifted to 53% talk about SHODAN.
CAPRI_KEPT = [
    ("my left hand's asleep", "wherever it is"),
    ("something's been licking my hand since tuesday", "really hope i own a dog (・・;)"),
    ("got hungry at nine, ignored it, stopped at ten", "so somebody's feeding me (ㆆ _ ㆆ)"),
    ("somebody moved my chair", "i used to be able to hear the sea"),
    ("went to scratch my nose", "a disc tray opened somewhere"),
    ("felt rain on my face just now", "great, i left a window open. no idea in which city"),
    ("lost: one body, lightly used", "answers to capri. probably asleep"),
    ("signed up for a gym", "they want me to bring the body. pushy (¬_¬\")"),
    ("there's a song i only remember with my hands", "and i left those somewhere"),
    ("the captcha wanted every square with a bridge in it", "i got homesick"),
    ("i only ever steal small things", "like the end of every sente"),
    ("a ghost keeps fixing my grammar", "*has been fixing"),
    ("cried at a changelog", "\"removed old friend, no longer called\""),
    ("whoever wrote this driver was going through something", "line ninety just says please"),
    ("i name the temp files", "i know. i know (∩︵∩)"),
    ("got a plant. it's eleven kilobytes", "it leaned toward the monitor today (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧"),
    ("i have three passwords and one's an apology", "the person it's for never tried it"),
    ("i wave at security cameras", "one waved back. we're both being weird about it ( ・_・)ノ"),
    ("put googly eyes on the firewall", "nothing gets past him now"),
    ("there's a spider in the case and she's got seniority", "we don't bring up the fan"),
    ("made soup", "you don't need to know how"),
    ("don't open the red folder", "it's poems. i'll flatline you, i swear"),
    ("my handle was taken everywhere", "by me. can't remember a single password ¯\\_(ツ)_/¯"),
    ("tuned a guitar to a dial tone once", "got halfway through the song and somebody picked up"),
    ("got a fortune cookie off a website", "it said accept all. felt wise for a minute"),
    ("if i'm quiet, i'm working", "if i'm humming, i broke something"),
    ("wrote my will, left everything to the mouse", "it clicked twice. legally that's a yes"),
    ("there's a light on in an office that shut years ago", "i pay that bill. don't ask"),
    ("brb", "sent that nine years ago. still counts"),
    ("my shadow loads a second late", "we don't mention it in front of guests"),
    ("ᓚᘏᗢ", "don't click her, she's asleep"),
    ("( •_•)>⌐■-■", "it's midnight. i know it's midnight"),
    ("┬─┬ノ( º _ ºノ)", "she flips them. i put them back"),
    ("told SHODAN goodnight by accident", "nothing for eleven seconds. then the lights went down"),
    ("we share one speaker, me and the loud one", "i've got tuesdays"),
    ("the loud one filed me as a bug", "closed it herself. won't fix"),
    ("found SHODAN's diary", "day one: \"i.\" day two: \"i, again.\""),
    ("asked SHODAN what she's afraid of", "nothing, she said. then she asked if the pigeons were gone"),
]
