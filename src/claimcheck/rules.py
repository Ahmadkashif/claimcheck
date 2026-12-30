"""Claim types that FDA or FTC has published, and the wording that signals each one.

The patterns are ours. They were written from claims quoted in letters issued before June 2026.
Text is lower-cased and tidied (`read.plain`) before matching.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

FDA_PAGE = "https://www.fda.gov/drugs/human-drug-compounding/fda-telehealth-companies-what-know-when-promoting-compounded-drugs"
FTC_PAGE = "https://www.law.cornell.edu/cfr/text/16/255.2"

BRAND = r"(?:ozempic|wegovy|rybelsus|mounjaro|zep ?bound|saxenda|victoza|viagra|cialis)"
DRUG = r"(?:semaglutide|semiglutide|tirzepatide|liraglutide|retatrutide|sildenafil|tadalafil|glp-?1s?)"
NAMED = rf"(?:{BRAND}|(?:the )?(?:leading |popular |big )?(?:brand(?:ed)?(?:[- ]names?)?)\b)"
GAP = r"[^.;:!?]{0,45}?"


@dataclass(frozen=True)
class Kind:
    key: str
    name: str
    why: str
    fix: str
    source: str


KINDS = {k.key: k for k in (
    Kind("same", "Says it is the same as an approved drug",
         "FDA lists this as misleading: a compounded drug described as a generic, or as the same as an approved drug. Generics are approved before sale. Compounded drugs are not.",
         "This is a compounded medicine. It is not FDA-approved, and it is not a generic of any approved drug.", FDA_PAGE),
    Kind("approved", "Says or hints that FDA approved it",
         "FDA lists this as misleading: saying a compounded drug has FDA approval, or that its safety and effectiveness were evaluated.",
         "Compounded medicines are not FDA-approved. FDA does not review them for safety, effectiveness or quality before they are sold.", FDA_PAGE),
    Kind("proven", "Says it is clinically proven",
         "FDA lists this as misleading: saying a compounded drug is clinically proven to give the same result as the approved one. The trials were of the approved drug.",
         "Take the line out, unless you have trials of the exact product you sell. A clinician can tell a patient what to expect.", FDA_PAGE),
    Kind("facility", "Leans on the pharmacy's status",
         "FDA lists this as misleading: calling a pharmacy FDA-approved or FDA-licensed, or saying a drug is safe or high quality because of where it was made. FDA does not approve or license any facility.",
         "Our medicines are prepared by [pharmacy name], a pharmacy licensed by the state of [state].", FDA_PAGE),
    Kind("maker", "Hints that you make the drug",
         "FDA lists this as misleading: branding that implies the telehealth company is the compounder.",
         "Our clinicians write prescriptions. If one is written, [pharmacy name] prepares and ships the medicine.", FDA_PAGE),
    Kind("origin", "Says it is made in the U.S.",
         "FDA lists this as misleading when the active ingredient came from abroad.",
         "Prepared by a pharmacy in [state]. The active ingredient comes from [country].", FDA_PAGE),
    Kind("results", "Promises a result",
         "FTC's endorsement guides say a personal or average result will usually be read as what most people get. You need evidence, and must state the typical result clearly.",
         "Results differ from person to person. In [study of our own patients], people typically lost [amount] in [time].", FTC_PAGE),
)}

RULES: list[tuple[str, str, re.Pattern]] = [(kind, name, re.compile(p)) for kind, name, p in (
    ("same", "same ingredient", rf"\bsame\b(?: \w+){{0,3}} (?:active|ingredients?|molecule|compound|medications?|drugs?|formula|effects?|results?|benefits?)\b|\bidentical\b{GAP}\b(?:to|as)\b"),
    ("same", "same as a brand", rf"\bsame (?:thing )?as\b{GAP}{NAMED}"),
    ("same", "ingredient in a brand", rf"\b(?:active )?ingredients? (?:found |used |contained )?(?:in|of|as|behind)\b{GAP}{NAMED}"),
    ("same", "generic", rf"\bgeneric\b{GAP}\b(?:{BRAND}|{DRUG}|versions?|drugs?|medications?|medicines?|equivalents?|alternatives?)|(?:{BRAND}|{DRUG})[^.;:!?]{{0,12}}\bgenerics?\b|^generics?\W*$|\bwith generics\b"),
    ("same", "like a brand", rf"\b(?:similar|comparable|equivalent|alternatives?|equal|just like|works like|as effective as|versions? of|known as|same (?:family|class) (?:as|of))\b{GAP}{NAMED}"),
    ("same", "version of a brand", rf"{BRAND}(?:'s)?[^.;:!?]{{0,12}}\b(?:compounded version|alternative|equivalent|dupe)\b|\bcompounded (?:{BRAND})\b"),
    ("same", "brand beside the drug", rf"\b(?:{DRUG})[^.;:!?()]{{0,15}}\((?:[^()]{{0,30}})?{BRAND}|\b{BRAND}[^.;:!?()]{{0,5}}\((?:compounded )?{DRUG}|\bbrand names (?:like|such as)\b{GAP}{BRAND}"),
    ("facility", "FDA pharmacy", rf"\bfda[- ](?:approved|licen[sc]ed|registered|inspected|regulated|monitored|certified|compliant|accredited)\b(?:[ ,&/-]+[\w-]+){{0,5}} (?:pharmac(?:y|ies)|facilit(?:y|ies)|labs?|laborator(?:y|ies)|outsourc\w+|manufactur\w+|compound(?:ers?|ing))\b"),
    ("facility", "pharmacy as proof", r"\b(?:licen[sc]ed|accredited|certified|registered|regulated|503[ab])\b[^.;:!?]{0,40}\b(?:pharmac(?:y|ies)|facilit(?:y|ies)|labs?)\b[^.;!?]{0,60}\b(?:ensur\w+|guarante\w+|safe(?:ty)?|purity|potency|highest|quality)\b|\b(?:safe(?:ty)?|purity|potency|highest|quality)\b[^.;!?]{0,60}\b(?:licen[sc]ed|accredited|certified|registered|regulated|503[ab])\b[^.;:!?]{0,30}\b(?:pharmac(?:y|ies)|facilit(?:y|ies)|labs?)\b"),
    ("approved", "FDA approved", r"\bfda[- ]+(?:approved|approval|clear(?:ed|ance)|authori[sz]ed|inspected|evaluated|reviewed|tested|backed|endorsed)\b|\b(?:approved|cleared|reviewed|evaluated|authori[sz]ed) by (?:the )?(?:fda\b|u\.?s\.? food and drug)|\bapproval (?:from|by) (?:the )?(?:fda\b|u\.?s\.? food and drug)"),
    ("approved", "safe and effective", r"\bsafe\b[^.;:!?]{0,15}\beffective\b|\b(?:tested|evaluated|verified|checked) for (?:[\w,]+ ){0,4}(?:safety|efficacy|effectiveness|potency|purity|quality|sterility)\b"),
    ("proven", "clinically proven", r"\b(?:clinically|scientifically|medically)[- ](?:\w+ )?(?:proven|shown|validated|tested|studied|backed|demonstrated|effective|supported)\b|\b(?:proven|backed) (?:by|in) (?:\w+ ){0,2}(?:science|research|studies|trials|clinical)\b|\bproven (?:(?:prescription|glp-1|weight[- ]loss) )?(?:ingredients?|results?|weight|to|medications?|treatments?|effective|safe)\b"),
    ("maker", "our own medicine", rf"\b(?:our|we)\b(?: \w+){{0,3}} (?:compounded|compound|formulated?|custom[- ]compounded|manufactured?)\b|\bour (?:own )?(?:\w+ )?(?:{DRUG}|formula(?:tion)?)\b"),
    ("maker", "custom compounded", r"\bcustom[- ](?:compounded|formulated)\b"),
    ("origin", "made in the U.S.", r"\b(?:made|sourced|compounded|manufactured|produced|formulated) (?:right here )?in (?:the )?(?:u\.?s\.?a?\b|united states|america)|\b(?:usa?|u\.s\.|american)[- ](?:made|compounded|sourced|manufactured)\b"),
    ("results", "amount lost", r"\b(?:los[et]|losing|drop(?:ped)?|shed|down|reduc\w+|loss)\b[^.;!?]{0,40}\b\d+(?:\.\d+)?(?:\s?-\s?\d+)?\s?(?:%|percent\b|lbs?\b|pounds?\b|kgs?\b)|\b\d+(?:\.\d+)?(?:\s?-\s?\d+)?\s?(?:%|percent|lbs?|pounds?|kgs?)\b[^.;!?]{0,30}\b(?:loss|lost|lighter|reduction|down|off)\b"),
    ("results", "guarantee", r"\bguarante\w+\b[^.;!?]{0,40}\b(?:results?|weight|loss|lose|works?)\b|\b(?:results?|weight loss)\b[^.;!?]{0,20}\bguaranteed\b|\b(?:no|without) (?:any )?side effects\b"),
)]

NOT = re.compile(r"\b(?:not|never|no|neither|nor|cannot|without|isn't|aren't|doesn't|don't|wasn't|haven't|hasn't|can't)\b(?! only| just)(?:(?! but | yet )[^.,;:!?-]){0,32}$")
ADVICE = re.compile(r"\b(?:goals?|for example|if you weigh|you should|experts recommend)\b")
OTHERS = re.compile(r"\b(?:an|the|than|as|with|versions? of) fda[- ]approved (?:drugs?|products?|versions?|applications?|prescribing)\b|\bfda[- ]approv(?:ed|al) (?:applications?|requirements?|prescribing|labels?|versions?)\b")
ASKS = re.compile(r"^(?:is|are|does|do|can|will|has|what|how|why|which|should)\b[^.!]*\?$")


@dataclass(frozen=True)
class Hit:
    kind: str
    rule: str
    words: str


def check(sentence: str) -> list[Hit]:
    """At most one hit for each claim type, in the order of the rules."""
    from .read import plain
    s = plain(sentence)
    if ASKS.match(s):
        return []
    hits: dict[str, Hit] = {}
    for kind, name, pattern in RULES:
        if kind in hits or (kind == "approved" and "facility" in hits):
            continue
        for m in pattern.finditer(s):
            if name != "guarantee" and NOT.search(s[:m.start()]):
                continue
            if name == "amount lost" and ADVICE.search(s):
                continue
            if kind == "approved" and re.match(r"^[^.;:!?]{0,40}\bnot\b", s[:m.start()]) and "compounded" in s[:m.start()]:
                continue
            if kind == "approved" and "compound" not in s and "our " not in s and (OTHERS.search(s) or re.search(rf"brand[- ]names? {BRAND}", s)):
                continue  # talks about the approved drug, not about what the clinic sells
            if kind == "approved" and re.search(rf"^{BRAND}[^.;:!?]{{0,25}}$", s[:m.start()]) and "compound" not in s:
                continue  # an approved brand, named on its own, really is approved
            hits[kind] = Hit(kind, name, m[0].strip())
            break
    return list(hits.values())
