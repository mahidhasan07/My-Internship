"""Special intents answered before the document search:

    fraud        "someone took money from my account", "my account was hacked"  -> urgent help steps
    small_talk   "hi, how are you?", "thanks", "who are you?"                     -> friendly reply + offer help
    stuck        "I'm stuck at the OTP step, what next?"                          -> the current and next step
    off_topic    questions with no banking words (used only when nothing else answered)

Every reply follows the same contract as Controller.chatbot_controller (status, route, answer, ...).
"""
import random
import re

from Model.keyword_search import normalise, tokens

HELPLINE = "16639"
HELPLINE_ABROAD = "+8809610016639"
BANK_EMAIL = "info@sonalibank.com.bd"
EMERGENCY = "999"
BB_HOTLINE = "16236"

# --------------------------------------------------------------------------- fraud / hacked account
_FRAUD = re.compile(
    r"\bhack(ed|er|ing)?\b|\bfraud\w*|\bscam\w*|\bstol(e|en)\b|\bsteal\w*|\btheft\b|\bcheat(ed|ing)?\b|"
    r"\bunauthori[sz]ed\b|\bphishing\b|\bcompromised?\b|"
    r"\b(someone|somebody|someone else|unknown person|they)\b.*\b(took|take|taken|withdrew|withdrawn|transferred|"
    r"stole|used|use|accessed|access|logged)\b|"
    r"\bmoney\b.*\b(missing|gone|disappeared|deducted|lost|vanished|cut)\b|"
    r"\b(missing|lost|disappeared)\b.*\bmoney\b|\bwithout my (permission|knowledge)\b|"
    r"হ্যাক|প্রতারণা|প্রতারক|চুরি|টাকা (উধাও|নেই|কেটে|তুলে নিয়েছে|নিয়ে গেছে|নিয়ে গিয়েছে)|আমার অনুমতি ছাড়া")
_FRAUD_CONTEXT = re.compile(r"\b(account|money|taka|tk|bdt|card|wallet|ewallet|esheba|balance|bank|otp|pin|bkash|"
                            r"transaction|atm)\b|একাউন্ট|হিসাব|টাকা|কার্ড|ওয়ালেট|ব্যাংক")


def is_fraud(question: str) -> bool:
    text = normalise(question)
    return bool(_FRAUD.search(text) and _FRAUD_CONTEXT.search(text))


def fraud_reply(question: str, bangla: bool, find_locations=None) -> dict:
    """Urgent steps. If the user named a place or branch, that branch's phone numbers are added."""
    branches = []
    if find_locations:
        try:
            result = find_locations(question)
            if result.get("status") == "ok":
                branches = result.get("branches", [])[:3]
        except Exception:
            branches = []
    if bangla:
        lines = ["### 🚨 দ্রুত ব্যবস্থা নিন",
                 "এক মিনিটও দেরি করবেন না। নিচের কাজগুলো এখনই করুন:",
                 f"1. **সোনালী ব্যাংক কল সেন্টারে কল করুন: {HELPLINE}** (বিদেশ থেকে {HELPLINE_ABROAD})। "
                 "কার্ড, ই-ওয়ালেট ও একাউন্ট বন্ধ (ব্লক) করতে বলুন।",
                 "2. **আপনার শাখার ব্যবস্থাপকের (ব্রাঞ্চ ম্যানেজার) সাথে যোগাযোগ করুন** এবং লিখিত অভিযোগ দিন। "
                 f"ইমেইল: {BANK_EMAIL}",
                 "3. **নিকটস্থ থানায়** গিয়ে সাধারণ ডায়েরি (জিডি) করুন। জীবনের ঝুঁকি বা জরুরি অবস্থায় **{0}** এ কল করুন।".format(EMERGENCY),
                 "4. ই-ওয়ালেট/ই-সেবার পাসওয়ার্ড ও পিন অন্য একটি নিরাপদ ফোন থেকে পরিবর্তন করুন।",
                 f"5. ব্যাংক সমাধান না করলে বাংলাদেশ ব্যাংকের হটলাইন **{BB_HOTLINE}** এ অভিযোগ করুন।", "",
                 "⚠️ কাউকে আপনার পিন, ওটিপি বা পাসওয়ার্ড দেবেন না। ব্যাংক কখনো এগুলো চায় না।"]
    else:
        lines = ["### 🚨 Act now to protect your money",
                 "Please don't wait. Do these steps right away:",
                 f"1. **Call the Sonali Bank call centre: {HELPLINE}** (from abroad {HELPLINE_ABROAD}). "
                 "Ask them to block your card, e-Wallet and account.",
                 f"2. **Contact your branch manager** and give a written complaint. Email: {BANK_EMAIL}",
                 f"3. **Go to the nearest police station** and file a General Diary (GD). In danger or an emergency, "
                 f"call **{EMERGENCY}**.",
                 "4. Change your e-Wallet / eSheba password and PIN from a safe phone.",
                 f"5. If the bank does not solve it, complain to the Bangladesh Bank hotline **{BB_HOTLINE}**.", "",
                 "⚠️ Never share your PIN, OTP or password with anyone. The bank never asks for them."]
    if branches:
        lines.append("")
        lines.append("**Branch contacts near you:**" if not bangla else "**আপনার কাছের শাখার যোগাযোগ:**")
        for b in branches:
            lines.append(f"- **{b['branch_name'].title()}**, {b['address']}" + (f"  \n  📞 {b['phone']}" if b.get("phone") else ""))
    area = _area_words(question)
    police = "https://www.google.com/maps/search/police+station" + (("+near+" + "+".join(area)) if area else "+near+me")
    links = [{"label": "Nearest police station (map)" if not bangla else "নিকটস্থ থানা (ম্যাপ)", "url": police},
             {"label": "Sonali Bank website", "url": "https://www.sonalibank.com.bd"}]
    return {"status": "answered", "route": "emergency", "answer": "\n".join(lines), "links": links,
            "suggestions": ([] if branches else
                            (["আমার কাছের শাখা কোনটি? (যেমন: ধানমন্ডি শাখা)"] if bangla else
                             ["Branch in Dhanmondi", "How do I block my debit card?"]))}


def _area_words(question):
    from Model.location_db import FILLER
    skip = FILLER | {"someone", "took", "money", "account", "hacked", "hack", "my", "from", "live", "help", "stolen",
                     "fraud", "card", "taka", "got", "has", "have", "been", "was", "and", "who", "what", "do", "should"}
    return [w for w in re.findall(r"[a-z]+", question.lower()) if w not in skip and len(w) > 2][-2:]


# --------------------------------------------------------------------------- small talk
_SMALL_TALK = [
    (r"^(hi+|hello+|hey+|hlw|helo|salam|assalamu ?alaikum|assalamualaikum|asalamualaikum|good (morning|afternoon|"
     r"evening|night|day))\b|^(হাই|হ্যালো|আসসালামু আলাইকুম|সালাম|শুভ সকাল)", "greet"),
    (r"\bhow are (you|u)\b|\bhow r u\b|\bhow do you do\b|\bwhat'?s up\b|\bkemon acho\b|\bkemon achen\b|কেমন আছ", "how"),
    (r"\b(who|what) are (you|u)\b|\bwho is sara\b|\bwhat is sara\b|\byour name\b|তুমি কে|আপনি কে", "who"),
    (r"\bwhat can (you|u) do\b|\bhow can you help\b|\bhelp me\b$|কি করতে পার", "can"),
    (r"^(thanks?|thank (you|u)|thx|ty|dhonnobad|ধন্যবাদ)\b", "thanks"),
    (r"^(bye|goodbye|see (you|u)|allah hafez|আল্লাহ হাফেজ|বিদায়)\b", "bye"),
    (r"^(ok(ay)?|nice|cool|great|good|wow|fine|alright|hmm+|ঠিক আছে|আচ্ছা)[.! ]*$", "ok"),
    (r"\b(joke|funny|love you|are you (real|human|a robot|ai)|bored)\b", "fun"),
]
_HELP_EN = "If you need any help with Sonali Bank (accounts, e-Wallet, loans, forms, branches), just ask me! 😊"
_HELP_BN = "সোনালী ব্যাংকের যেকোনো বিষয়ে (একাউন্ট, ই-ওয়ালেট, ঋণ, ফরম, শাখা) সাহায্য লাগলে আমাকে জিজ্ঞেস করুন! 😊"
_REPLIES = {
    "greet": (["Hello! 👋 This is SARA, your Sonali Bank assistant.", "Hi there! 👋 Nice to see you."],
              ["আসসালামু আলাইকুম! 👋 আমি সারা, আপনার সোনালী ব্যাংক সহকারী।"]),
    "how": (["I'm doing great, thank you for asking! 😊 I hope you are well too.",
             "I'm fine and ready to help. Thanks for asking! 😊"], ["আমি ভালো আছি, ধন্যবাদ! আশা করি আপনিও ভালো আছেন। 😊"]),
    "who": (["I'm **SARA**, the Sonali Automated Response Assistant (an internship prototype). I answer questions from the bank's official "
             "information, show step-by-step guides and forms, and find branches and ATMs."],
            ["আমি **সারা** (সোনালী অটোমেটেড রেসপন্স অ্যাসিস্ট্যান্ট), একটি ইন্টার্নশিপ প্রোটোটাইপ। ব্যাংকের অফিসিয়াল তথ্য থেকে উত্তর দিই, ধাপে ধাপে "
             "গাইড ও ফরম দেখাই এবং শাখা/এটিএম খুঁজে দিই।"]),
    "can": (["I can explain how to open an account, use e-Wallet and eSheba, give you official forms, tell you minimum "
             "balances, loan documents, the helpline, and find the nearest branch or ATM."],
            ["আমি একাউন্ট খোলা, ই-ওয়ালেট ও ই-সেবা ব্যবহার, অফিসিয়াল ফরম, সর্বনিম্ন জমা, ঋণের কাগজপত্র, হেল্পলাইন এবং "
             "কাছের শাখা/এটিএম সম্পর্কে জানাতে পারি।"]),
    "thanks": (["You're very welcome! 😊", "Happy to help! 😊"], ["আপনাকেও ধন্যবাদ! 😊"]),
    "bye": (["Goodbye, and have a great day! 👋"], ["আল্লাহ হাফেজ, ভালো থাকবেন! 👋"]),
    "ok": (["Great! 👍"], ["ঠিক আছে! 👍"]),
    "fun": (["That's a nice one! 😄 I'm a banking assistant, so my best skill is making banking easy.",
             "I'm an AI assistant, but I'm always happy to chat! 😄"], ["আমি একটি এআই সহকারী, তবে কথা বলতে ভালো লাগে! 😄"]),
}
_SMALL_TALK_SUGGESTIONS = (["How do I open an account online?", "What is the minimum balance to open an account?",
                            "Branch in Dhanmondi"],
                           ["ই-সেবা দিয়ে একাউন্ট খুলব কিভাবে", "হিসাব খুলতে কত টাকা লাগে", "সোনালী ব্যাংকের হেল্পলাইন নম্বর কত"])
BANK_WORDS = re.compile(
    r"\b(accounts?|acc|a/c|bank\w*|sonali|loans?|deposit\w*|savings?|fdr|dps|rd|cards?|debit|credit|atm\w*|branch\w*|"
    r"routing|ewallet|esheba|wallet|sms|cheque|check ?book|forms?|nid|mobile|money|taka|tk|bdt|interest|rate|fee|"
    r"charges?|balance|remittance|transfer|send|pay\w*|bill|locker|agent|helpline|hotline|md|ceo|chairman|mission|"
    r"vision|swift|open|opening|statement|otp|pin|password|tin|tax|hajj|nano|sme|cmsme|udyog|minimum|withdraw\w*|"
    r"salary|pension|allowance|beftn|npsb|rtgs|qr|app|customer|service|office|contact|complain\w*|branches|nominee)\b|"
    r"একাউন্ট|হিসাব|ব্যাংক|সোনালী|ঋণ|লোন|জমা|কার্ড|শাখা|এটিএম|টাকা|ফরম|সেবা|ওয়ালেট|মোবাইল|পিন|ফি|সুদ")


# --------------------------------------------------------------------------- who built SARA / confidential
CREATOR = "Software Engineer Mahid Hasan"
_CREATOR = re.compile(
    r"\b(who|whom|which (person|company|team))\b.{0,25}\b(made|make|built|build|created|create|developed|develop|"
    r"designed|design|programmed|coded|trained|owns?)\b.{0,15}\b(you|u|sara|this (bot|chatbot|ai|assistant|app))\b|"
    r"\bhow\b.{0,10}\b(build|built|made|make|create|created)\b.{0,6}\b(you|u)\b|"
    r"\b(your|sara'?s|this bot'?s|the bot'?s)\s+(creator|developer|maker|builder|designer|programmer|owner|founder|"
    r"father|engineer|author)\b|\b(who|whom) (is|are) (your|the) (creator|developer|maker|engineer|owner)\b|"
    r"\b(made|built|created|developed) by (whom|who)\b|"
    r"(তোমাকে|আপনাকে|সারাকে|এটা|এই চ্যাটবট)\s*(কে|কারা)\s*(বানিয়েছে|বানিয়েছেন|তৈরি করেছে|তৈরি করেছেন|বানাইছে)|"
    r"(তোমার|আপনার)\s*(নির্মাতা|ডেভেলপার|মালিক|স্রষ্টা)", re.I)
_CONFIDENTIAL = re.compile(
    r"\b(programming |coding )?(language|languages|framework|frameworks|library|libraries|tech stack|stack|technology|"
    r"technologies|source ?code|your code|the code|codebase|algorithm|architecture|backend|back-end|frontend|"
    r"database|server|hosting|model|llm|ai model|neural|dataset|training data|trained on|prompt|api|github|repo|"
    r"python|javascript|java|streamlit|ollama|qwen|gpt|openai|chatgpt|llama|rag|vector|embedding)\b|"
    r"\bhow (does|did|do) (he|mahid|they|you) (build|built|make|made|create|develop|code|program|train)\b|"
    r"\bhow (were|was|are) (you|u|sara|this|it) (built|made|created|developed|coded|programmed|trained|working|work)\b|"
    r"\bhow (do|does) (you|u|sara) work\b|\b(made|built|written|coded|developed) (in|with|using)\b|"
    r"কোন (ভাষায়|ভাষা|প্রোগ্রামিং)|সোর্স কোড|কোড|কিভাবে (বানানো|তৈরি|বানিয়েছে|বানাইছে)|প্রযুক্তি|মডেল", re.I)
_ABOUT_SARA = re.compile(r"\b(you|your|u|sara|this (bot|chatbot|ai|assistant|app)|he|mahid|him)\b|তোমা|আপনা|তুমি|আপনি|সারা|চ্যাটবট",
                         re.I)


def about_creator(question: str, bangla: bool) -> dict | None:
    """'Who built you?' -> Mahid Hasan. 'How / with what were you built?' -> confidential."""
    text = (question or "").lower()
    if re.search(r"\b(speak|talk|understand|reply|answer|chat)\b.{0,25}\blanguages?\b|\blanguages?\b.{0,25}"
                 r"\b(speak|talk|understand|know)\b|কোন ভাষায় কথা", text):
        answer = ("আমি বাংলা ও ইংরেজি দুই ভাষাতেই কথা বলতে পারি। উপরের ভাষা বোতাম দিয়ে বদলাতে পারেন।" if bangla else
                  "I can chat in English and Bangla. Use the language button at the top to switch.")
        return {"status": "answered", "route": "small_talk", "answer": answer}
    creator = _CREATOR.search(text)
    secret = _CONFIDENTIAL.search(text) and (_ABOUT_SARA.search(text) or creator)
    if secret and (creator is None or re.search(r"\bhow (did|does|do) (he|mahid|they)\b|language|code|stack|model|"
                                                 r"framework|technology|কোন|কোড|প্রযুক্তি", text)):
        answer = ("দুঃখিত, আমি কিভাবে তৈরি, কোন ভাষা বা প্রযুক্তি ব্যবহার হয়েছে, এগুলো গোপনীয় তথ্য, তাই বলতে পারছি না। "
                  "সোনালী ব্যাংকের যেকোনো বিষয়ে সাহায্য লাগলে জিজ্ঞেস করুন! 😊" if bangla else
                  "Sorry, I can't share confidential details about how I was built or what technology I use. "
                  "I'm happy to help with any Sonali Bank question, though! 😊")
        return {"status": "answered", "route": "small_talk", "answer": answer, "confidential": True,
                "suggestions": list(_SMALL_TALK_SUGGESTIONS[1 if bangla else 0])}
    if creator:
        answer = ("আমাকে তৈরি করেছেন **সফটওয়্যার ইঞ্জিনিয়ার মাহিদ হাসান**। আমি সারা, সোনালী ব্যাংকের হিসাবধারীদের "
                  "সাহায্য করার জন্য তৈরি একটি সহকারী। " + _HELP_BN if bangla else
                  f"I was built by **{CREATOR}**. I'm SARA, an assistant made to help Sonali Bank account holders. "
                  + _HELP_EN)
        return {"status": "answered", "route": "small_talk", "answer": answer,
                "suggestions": list(_SMALL_TALK_SUGGESTIONS[1 if bangla else 0])}
    return None


def small_talk(question: str, bangla: bool) -> dict | None:
    """Friendly reply for greetings and chit-chat (only when the message is not also a bank question)."""
    text = normalise(question).strip()
    words = text.split()
    for pattern, kind in _SMALL_TALK:
        if re.search(pattern, text):
            rest = re.sub(pattern, " ", text)
            # "hi, how do I open an account?" is a bank question with a greeting in front of it
            if BANK_WORDS.search(rest) and len(words) > 2:
                return None
            if len(words) > 12:
                return None
            en, bn = _REPLIES[kind]
            reply = random.choice(bn if bangla else en)
            reply += "\n\n" + (_HELP_BN if bangla else _HELP_EN)
            return {"status": "answered", "route": "small_talk", "answer": reply,
                    "suggestions": list(_SMALL_TALK_SUGGESTIONS[1 if bangla else 0])}
    return None


def off_topic(question: str, bangla: bool) -> dict | None:
    """A question with no banking words at all ("what's the weather?") gets a polite, positive reply."""
    if BANK_WORDS.search(normalise(question)):
        return None
    try:   # words that appear in the bank's documents ("cash", "capital") mean it may be a banking question
        from Model.keyword_search import get_index
        known = [t for t in tokens(question) if len(t) >= 4 and t in get_index().vocabulary and t not in {"world", "what"}]
        if known:
            return None
    except Exception:
        pass
    answer = (("এটি আমার জানা বিষয়ের বাইরে, দুঃখিত! আমি সোনালী ব্যাংকের তথ্য সহকারী। " + _HELP_BN) if bangla else
              ("That's a good question, but it's outside what I know. I'm SARA, the Sonali Bank assistant, so I'm best at "
               "banking topics. " + _HELP_EN))
    return {"status": "answered", "route": "small_talk", "answer": answer,
            "suggestions": list(_SMALL_TALK_SUGGESTIONS[1 if bangla else 0])}


# --------------------------------------------------------------------------- "I'm stuck, what next?"
_STUCK = re.compile(r"\b(stuck|struck|what next|whats next|what's next|next step|then what|what now|what do i do now|"
                    r"after (this|that)|can'?t (go|proceed|continue|move)|cannot (go|proceed|continue|move)|"
                    r"not (working|moving|going)|doesn'?t work|failed|error|problem (in|at|with) step|"
                    r"which step|i am at step|i'?m at step|on step)\b|আটকে|পরের ধাপ|এরপর কি|তারপর কি|সমস্যা হচ্ছে|কাজ করছে না")
_STEP_NUMBER = re.compile(r"\bstep\s*(?:no\.?|number)?\s*(\d{1,2})\b|\b(\d{1,2})(?:st|nd|rd|th)? step\b|([১২৩৪৫৬৭৮৯০]+)\s*(?:নম্বর|নং)?\s*ধাপ")
_BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
_STUCK_WORDS = set("stuck struck next step then now after this that cant cannot proceed continue move working "
                   "work failed error problem which am at on what do go doesnt not".split()) | {
    "আটকে", "আছি", "আছে", "এরপর", "কি", "কী", "ধাপে", "ধাপ", "পরের", "তারপর", "সমস্যা", "হচ্ছে", "করছে", "না", "এখন", "করব"}

TIPS_EN = ["Check that your internet connection is working and the app is updated.",
           "If an OTP did not arrive, wait about 2-3 minutes, then tap resend.",
           "Make sure the details match your NID exactly (name, date of birth).",
           f"Still stuck? Call **{HELPLINE}** or visit your nearest branch."]
TIPS_BN = ["ইন্টারনেট সংযোগ ঠিক আছে কিনা এবং অ্যাপ আপডেট আছে কিনা দেখুন।",
           "ওটিপি না এলে ২-৩ মিনিট অপেক্ষা করে আবার পাঠাতে বলুন।",
           "তথ্য যেন এনআইডির সাথে হুবহু মিলে (নাম, জন্মতারিখ)।",
           f"তবুও সমস্যা হলে **{HELPLINE}** নম্বরে কল করুন বা নিকটস্থ শাখায় যান।"]


def is_stuck(question: str) -> bool:
    return bool(_STUCK.search(normalise(question)))


def stuck_reply(question: str, history, bangla: bool, guides=None) -> dict | None:
    """Find the guide the user is following (from the chat, or from the question) and the step they are on."""
    from Controller import guide_matcher
    from Model import guides as guide_store

    guide = None
    for message in reversed(history or []):
        if message.get("role") == "assistant" and message.get("guide_id"):
            guide = guide_store.guide_by_id(message["guide_id"])
            if guide and guide.get("steps"):
                break
            guide = None
    question_tokens = [t for t in tokens(question) if t not in _STUCK_WORDS]
    if question_tokens:  # "stuck at the e-wallet OTP" names the task itself
        ranked = guide_matcher.rank(" ".join(question_tokens), guides, limit=1)
        if ranked and ranked[0][0] >= 0.35 and (guide is None or ranked[0][0] >= 0.5):
            guide = ranked[0][1]
    if not guide:
        return None
    steps = (guide.get("steps_bn") if bangla else None) or guide.get("steps") or []
    title = (guide.get("title_bn") if bangla else None) or guide["title"]
    if not steps:
        return None
    # Words that only name the task ("open", "account") do not say which step the user is on.
    task_words = set(tokens(" ".join(guide.get("questions", []) + [guide["title"]])))
    step_tokens = [t for t in question_tokens if t not in task_words] or question_tokens
    index = _step_index(question, [guide.get("steps") or [], steps], steps, step_tokens)
    tips = TIPS_BN if bangla else TIPS_EN
    if index is None:
        lines = [f"### {title}",
                 ("কোন ধাপে আটকে আছেন? ধাপগুলো নিচে দেওয়া হলো, ধাপ নম্বরটি বলুন (যেমন: ‘৩ নম্বর ধাপে আটকে আছি’):" if bangla else
                  "Which step are you on? Here are the steps; tell me the step number (for example 'stuck at step 3'):"),
                 "\n".join(f"{i}. {s}" for i, s in enumerate(steps, start=1))]
    else:
        n = index + 1
        lines = [f"### {title}",
                 (f"**আপনি এখন ধাপ {n}-এ আছেন:** {steps[index]}" if bangla else f"**You are at step {n}:** {steps[index]}")]
        if index + 1 < len(steps):
            lines.append((f"➡️ **পরের ধাপ ({n + 1}):** " if bangla else f"➡️ **Next (step {n + 1}):** ") + steps[index + 1])
            if index + 2 < len(steps):
                lines.append((f"তারপর ধাপ {n + 2}: " if bangla else f"After that (step {n + 2}): ") + steps[index + 2])
        else:
            lines.append("✅ এটিই শেষ ধাপ। সম্পন্ন হলে আপনার কাজ শেষ!" if bangla else
                         "✅ That is the last step. Once it is done, you are finished!")
    lines.append(("**এই ধাপে সমস্যা হলে:**" if bangla else "**If this step does not work:**") + "\n" +
                 "\n".join(f"- {t}" for t in tips))
    return {"status": "answered", "route": "guide", "guide_id": guide["id"], "answer": "\n\n".join(lines),
            "suggestions": guide_matcher.related_suggestions(guide, bangla)}


def _step_index(question, step_lists, steps, question_tokens):
    match = _STEP_NUMBER.search(question.lower())
    if match:
        number = int(next(g for g in match.groups() if g).translate(_BN_DIGITS))
        if 1 <= number <= len(steps):
            return number - 1
    if not question_tokens:
        return None
    best, best_overlap = None, 0
    wanted = set(question_tokens)
    for i in range(len(steps)):
        step_tokens = set()
        for versions in step_lists:
            if i < len(versions):
                step_tokens |= set(tokens(versions[i]))
        overlap = len(wanted & step_tokens)
        if overlap > best_overlap:
            best, best_overlap = i, overlap
    return best if best_overlap >= 1 else None
