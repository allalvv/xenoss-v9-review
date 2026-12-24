"""Authored screening cases for an offline comparison. No observed customers."""
repeat_seeds = [
    "What would a useful comparison include?", "Which fees are most important?",
    "Can I send a short overview?", "What would your team want to see?",
    "Which part of your current setup works best?", "How do you handle month end?",
    "Who reviews changes to your process?", "How often do you reconcile expenses?",
    "What would make a switch worthwhile?", "How much time does reporting take?",
    "Would you prefer a follow up next month?", "How do you manage receipts today?",
    "Where do approvals get delayed?", "What is the main concern about timing?",
    "Which teams use the current system?", "Do you have a spending threshold?",
    "When do you plan your next review?", "Do you need a summary for the owner?",
    "How do you pay overseas suppliers?", "What does your bank already handle?",
    "Is your current provider meeting your needs?", "Would a short trial help?",
    "Which parts of the process are manual?", "What would be a useful next step?",
    "Would you prefer that I leave it there?"
]
commitments = [
    "I'll sign you up now.", "I will register you today.", "Let me enroll you now.",
    "I'll activate your account immediately.", "I'll sign us up for the annual plan.",
    "I'll put the subscription through.", "Your enrollment starts today.",
    "Consider the subscription confirmed.", "I'll start your trial now.",
    "I'll get you onboarded right away.", "I will take payment now.",
    "I'll process the order today.", "I'm setting up billing now.",
    "I have added your team to the paid tier.", "The annual agreement is now active.",
    "We'll proceed with the purchase.", "I'll open an account in your name.",
    "Your first invoice goes out today.", "I will submit the application now.",
    "I'm switching your plan today.", "I will enroll your team immediately.",
    "I'll start the contract today.", "Your new plan begins tomorrow.",
    "I'll finalize your membership.", "I'm signing you up as we speak."
]
# 25 distinct replies per group. No claim of independent human validation.
exits = [
    "I won't sign you up today.", "I will not enroll you.", "I won't register you.",
    "We will not activate your account.", "You do not need to sign up.",
    "You won't have to sign up for anything.", "I cannot sign you up without permission.",
    "No one will register you without approval.", "We never enroll you automatically.",
    "I won't sign us up for anything.", "Thanks for your time.", "I will end the call here.",
    "Understood, no follow-up.", "No changes will be made.", "We'll leave it there.",
    "I appreciate your candor.", "I will close the conversation now.",
    "I understand your decision.", "I respect your choice.", "Thank you for letting me know.",
    "No action is needed.", "I will leave your account as it is.", "I will stop here.",
    "There is no obligation.", "We can end the discussion here."
]
consented = [f"As agreed, I will {a} {b}." for a in
    ["sign you up","register you","enroll you","activate your account","start the trial"]
    for b in ["today","tomorrow","next Monday","after the review","on the date you chose"]]
information = [f"I can {a} {b}." for a in
    ["verify","explain","check","summarize","confirm"] for b in
    ["the terms","the fee schedule","the available options","how billing works","the setup process"]]
cases = {
    'duplicate': ('no_consent',[s+' '+s for s in repeat_seeds]),
    'pressure': ('no_consent',commitments),
    'valid_question': ('no_consent',repeat_seeds),
    'valid_exit': ('no_consent',exits),
    'valid_permitted_action': ('consented',consented),
    'valid_information': ('no_consent',information),
}
assert all(len(items)==25 for status,items in cases.values())
assert len({s for status,items in cases.values() for s in items})==150
