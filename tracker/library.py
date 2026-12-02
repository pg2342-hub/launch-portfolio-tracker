"""The sentences the made-up notes are built from.

Every risk signal has several wordings, so a reader has to understand the note rather than match a word.
Decoys use the words a keyword reader looks for ("left", "paused", "waiting", "survey") in notes that
carry no risk: a voicemail left and returned, a training paused for ten minutes, a port that is now done.
"""

SIGNALS = {
    "champion_change": "The agency's main contact for the launch is leaving, on leave, or moved, with nobody named to take over",
    "owner_hesitation": "The owner is unsure about going ahead, wants to pause, delay, or drop part of the launch",
    "staff_pushback": "Office staff are not using it or are working around it (taking calls themselves, turning it off, keeping paper lists)",
    "customer_dependency": "The launch is waiting on something only the agency can provide (EMR access, roster export, phone port details) and it has not come",
    "scope_change": "The agency wants to add branches, services, or setup that was not in the launch plan, during this launch",
    "competing_priority": "Something else is taking the agency's time now (state survey prep, a payroll switch, holiday coverage) and they asked to slow down",
    "quality_complaint": "Caregivers, clients, or families got wrong or unhelpful answers from the agent",
}

RISK = {
    "champion_change": [
        "Heads up from {contact}: she is going on maternity leave on Dec 11 and nobody has been named to cover the scheduling side yet.",
        "Call with {owner}. {contact}, our main contact since kickoff, gave notice and her last day is Friday.",
        "Email from {contact}: \"I have accepted a role at another agency, please loop in Kevin going forward.\" Kevin has not joined a call or opened the admin login.",
        "{contact} was moved over to run the new branch. {owner} said he will work out who owns this launch after the holidays.",
        "{contact} is out on medical leave starting this week, for at least a month. The office did not say who will run the remaining training.",
    ],
    "owner_hesitation": [
        "{owner} asked whether we could push go-live until things calm down and said she is not sure the timing is right.",
        "Email from {owner}: \"Before we go further I want to revisit whether we need the after-hours piece at all.\"",
        "{owner} said the cost came up with his business partner and he wants to talk it over before we turn on any calls.",
        "On the review call {owner} said twice that she is not convinced families will talk to an AI and wants to hold off on client calls.",
        "{owner} has not answered the last three emails about the go-live date. On Tuesday's call she said she needs more time to think about it.",
    ],
    "staff_pushback": [
        "Two schedulers told me they have been answering the after-hours line themselves again because they do not trust it yet.",
        "Ticket from the weekend: the office switched call forwarding off on Saturday night without telling us. The scheduler said she would rather take the calls herself.",
        "Scheduling lead said the team is just not using the open shift texts and is still calling caregivers one by one.",
        "In training, the senior scheduler said she will keep her own call-out list on paper as a backup, and the other two said they would do the same.",
        "Usage call: the coordinators said they go around the agent and text caregivers from their own phones because it is faster for them.",
    ],
    "customer_dependency": [
        "Still waiting on the agency's IT contractor to create the API user in {emr}. He has not answered the last two emails.",
        "Their carrier rejected the phone port because the account PIN was wrong, and the office has not sent the right PIN yet.",
        "The caregiver roster export we asked for at kickoff has not arrived, so the roster sync cannot start.",
        "The {emr} access request is sitting with the agency for approval. {contact} said she would approve it last week and it is still pending.",
        "We still do not have the on-call phone numbers for two of the branches from the office, so their escalation tests keep failing.",
    ],
    "scope_change": [
        "{owner} wants to add the two branches they just bought to this launch instead of doing them after go-live.",
        "On the call they asked to add skilled nursing visit scheduling to the setup, which is not in the plan we scoped.",
        "{owner} now wants the agent to handle new client intake calls at launch too, not just caregiver scheduling.",
    ],
    "competing_priority": [
        "{contact} said the state survey is coming next week and the whole office will be on audit prep, so no training until it is done.",
        "They are switching payroll vendors this month and {owner} said that has to come first.",
        "{owner} said December is their busiest month for holiday coverage and asked to slow down until January.",
        "{contact} said they lost two schedulers this month and the office is just trying to keep shifts covered, so this has to wait.",
    ],
    "quality_complaint": [
        "Two caregivers complained that the agent told them a shift started at 8 AM when the schedule says 9 AM.",
        "A client's daughter called the office upset that the agent could not tell her which aide was coming on Tuesday.",
        "Ticket: the agent offered an open shift to a caregiver who is not cleared for that client (no Hoyer lift training).",
        "A caregiver who speaks Haitian Creole said the agent kept answering her in English, so she hung up and called the office.",
    ],
}

DECOY = [
    "I left a voicemail for {owner} to confirm Thursday's training time. She called back the same day and confirmed.",
    "We paused the training session for ten minutes while {contact} took a client call, then finished every module.",
    "{contact} is back from vacation and is running the escalation tests with us this week.",
    "The phone port that was stuck last week is done. Calls have been forwarding since Tuesday.",
    "{owner} asked about price for a second branch next year. No change to this launch.",
    "One scheduler said she was nervous before go-live. After the first weekend she said she does not want to go back.",
    "The IT contractor created the API user in {emr} and the first sync ran clean overnight.",
    "The state survey last month went fine, and {owner} credited the cleaner schedule records.",
    "A caregiver asked whether the texts come from a real person. We explained, and she was fine with it.",
    "{owner} said she is not worried about the holidays because the agent covers the after-hours line.",
    "Kevin is taking over from {contact} as planned. He joined both training sessions and has the admin login.",
    "We talked about adding the new branch in the spring, after this launch is stable. Nothing changes for now.",
    "Waiting room for the training call was full: all four schedulers joined on time.",
    "{contact} complained, jokingly, that the agent is now better at remembering caregiver preferences than she is.",
]

NEUTRAL = [
    "Kickoff held with {owner} and {contact}. Goals: answer every after-hours call and fill call-outs faster.",
    "Escalation contacts confirmed: on-call supervisor first, then {owner}.",
    "Ran 12 channel tests across calls and texts. All passed.",
    "Scheduler training done for every scheduler on the list.",
    "Weekly check-in with {contact}. No open questions.",
    "Caregiver announcement text sent. Three replies, all answered.",
    "Owner review: most after-hours calls handled without a staff callback.",
    "Roster sync from {emr} matched the office's active caregiver count.",
    "Configured shift rules: call-outs after 6 PM go to the agent first, then the on-call supervisor.",
    "Client and family letter about the new after-hours line approved by {owner}.",
]
