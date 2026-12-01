"""Reel definitions: EDL (source times), layout shots, titles and captions.

Caption markup (per segment): groups separated by '|', lines by '/', punch words wrapped in *stars*.
Tokens map one-to-one, in order, onto the transcript words of that source range (work/tr/clips.json);
'~' joins nothing, it only replaces a space inside one display token. TIMES overrides fix Whisper word starts.
"""

SRC = 'source/interview.mp4'
HANDLE = 'shelly_or_gisser'
NAME = 'שלי אור גיסר'
ROLE = 'מטמיעת בינה מלאכותית'
SHOW = 'חדשות הבוקר · קשת 12'

# layout modes: scale is relative to the 1280x720 source; cx/cy = source point that sits at the frame centre x / anchor
WIDE_SCALE, TIGHT_SCALE = 1.5, 2.4
WIDE_PANEL, TIGHT_PANEL = 800, 1135

# the broadcast cuts (source seconds) that matter
CUT_INTRO_TO_SHELLY = 23.40
CUT_HOSTS_TO_SHELLY_THREE = 38.9333
CUT_HOSTS_TO_SHELLY_STORY = 264.0333
CUT_SHELLY_TO_PAIR = 291.2667

INTRO_WORDS_AI = [  # hand-timed from the energy map (the anchor speaks without gaps, Whisper drifts here)
    ('איתנו', 21.20), ('שלי', 22.56), ('אור', 22.72), ('גיסר', 22.86),
    ('מטמיעה', 23.40), ('בינה', 23.81), ('מלאכותית', 23.99), ('ומומחית', 24.47), ('AI', 24.89),
]
INTRO_CAPS = 'איתנו / *שלי אור גיסר* | מטמיעה בינה מלאכותית / *ומומחית AI*'

REELS = {
    # ------------------------------------------------------------------ 15s
    'a15': dict(
        slug='shelly-keshet12-15s-mi-yuchlaf', duration=15.0,
        title=['מי באמת', '*יוחלף* ב-AI?'],
        segments=[
            dict(id='intro', a=21.1333, b=25.21, words=INTRO_WORDS_AI, caps=INTRO_CAPS,
                 shots=[dict(to=CUT_INTRO_TO_SHELLY, mode='wide', cx=650), dict(mode='tight', cx=674, jump=True, nametag=True)]),
            dict(id='golden', a=284.4333, b=293.57, hold_from=CUT_SHELLY_TO_PAIR, hold_at=291.20,
                 times={0: 284.48, 1: 284.96, 2: 285.36, 3: 285.90, 4: 286.40, 5: 286.90, 6: 287.56, 7: 287.78, 8: 289.09, 9: 289.22, 10: 289.47, 11: 289.74, 12: 290.32, 13: 290.44, 14: 290.58, 15: 290.96,
                        16: 291.42, 17: 291.52, 18: 291.89, 19: 292.19, 20: 292.34, 21: 292.48, 22: 292.58, 23: 292.93, 24: 293.06, 25: 293.22},
                 text='וכל אחד יכול להיות יותר ממה שהוא כיום. זה הדבר הכי חשוב: זה לא שאנשים יוחלפו, אבל אנשים שלא יהיו להם את היכולות הם אלה שיוחלפו',
                 caps='וכל אחד / יכול להיות | *יותר* ממה / שהוא כיום. | זה הדבר / *הכי חשוב:* | זה לא שאנשים / ~יוחלפו,~',
                 slam='אבל אנשים / שלא יהיו להם / את היכולות / הם אלה / *שיוחלפו.*', slam_from=16,
                 shots=[dict(to=291.40, mode='tight', cx=705), dict(mode='slam', cx=705)]),
        ],
    ),
    # ------------------------------------------------------------------ 20s
    'b20': dict(
        slug='shelly-keshet12-20s-3-miktzoot', duration=20.0,
        title=['איפה הכי מרגישים', 'את ה-*AI* בישראל?'],
        chips=dict(items=[('מזכירות', 14), ('שירות לקוחות', 18), ('מתכנתים', 20)], seg='three'),
        segments=[
            dict(id='intro', a=21.1333, b=25.21, words=INTRO_WORDS_AI, caps=INTRO_CAPS,
                 shots=[dict(to=CUT_INTRO_TO_SHELLY, mode='wide', cx=650), dict(mode='tight', cx=674, jump=True, nametag=True)]),
            dict(id='three', a=37.8667, b=52.00, clip='three',
                 times={0: 37.93, 15: 44.08},
                 text='קודם כל, אנחנו יכולים לראות את זה ב-3 מקומות נורא ברורים: יש לנו את המזכירות, אנשים שעובדים בעצם בשירות לקוחות, ומתכנתים. אלה 3 מקומות שאפשר לראות אותם מאוד, כי עובדים עם בינה מלאכותית.',
                 caps='קודם כל, / אנחנו יכולים | לראות את זה / *ב-3 מקומות* | נורא ברורים: | יש לנו את / *המזכירות,* | אנשים שעובדים / בעצם *בשירות לקוחות,* | *ומתכנתים.* | אלה 3 מקומות / שאפשר לראות אותם מאוד, | כי עובדים עם / *בינה מלאכותית.*',
                 shots=[dict(to=CUT_HOSTS_TO_SHELLY_THREE, mode='wide', cx=690), dict(mode='tight', cx=672, jump=True)]),
        ],
    ),
    # ------------------------------------------------------------------ 30s
    'c30': dict(
        slug='shelly-keshet12-30s-hasipur-sheli', duration=30.0,
        title=['ממעצבת גרפית', 'ל*מומחית AI*'],
        sting=dict(a=11.50, frames=26, cx=790),
        path=dict(items=[('מעצבת גרפית', 8), ('סטודיו קריאייטיב', 12), ('מטמיעת AI', 18)], seg='story'),
        segments=[
            dict(id='intro', a=21.1333, b=26.27,
                 words=INTRO_WORDS_AI + [('שלום.', 25.30), ('היי.', 25.93)],
                 caps=INTRO_CAPS + ' | שלום. / *היי.*',
                 shots=[dict(to=CUT_INTRO_TO_SHELLY, mode='wide', cx=650), dict(mode='tight', cx=674, jump=True, nametag=True)]),
            dict(id='story', a=262.0333, b=284.06, clip='story',
                 times={0: 262.04},
                 text='אני התחלתי לפני 20 שנה, פחות או יותר, כמעצבת גרפית, ומשם ניהול סטודיו קריאייטיב, והיום אני כבר באמת מטמיעה. כי לקחתי את כל היכולות, לפני 4 שנים למדתי אותן והתחלתי ללמד אותן, משהו שלא היה נפוץ אז. למדתי אותן ממש מאפס. אז אפשר להגיד שיש מקומות שהתפתחו עוד מקצועות חדשים.',
                 caps='אני התחלתי / לפני *20 שנה,* | פחות או יותר, / *כמעצבת גרפית,* | ומשם ניהול / *סטודיו קריאייטיב,* | והיום אני כבר / באמת *מטמיעה.* | כי לקחתי / את כל *היכולות,* | לפני 4 שנים / למדתי אותן | והתחלתי / *ללמד* אותן, | משהו שלא / היה נפוץ אז. | למדתי אותן / ממש *מאפס.* | אז אפשר להגיד / שיש מקומות | שהתפתחו עוד / *מקצועות חדשים.*',
                 shots=[dict(to=CUT_HOSTS_TO_SHELLY_STORY, mode='wide', cx=655), dict(mode='tight', cx=708, jump=True)]),
        ],
    ),
}


# ====================================================================== round 2
# Name only (the anchor's line is cut before the title), then a question to Shelly, then her full answer.
NAME_SEG = dict(id='name', a=21.1333, b=23.175,
                words=[('איתנו', 21.20), ('שלי', 22.56), ('אור', 22.80), ('גיסר', 22.96)],
                caps='איתנו / *שלי אור גיסר*',
                shots=[dict(mode='wide', cx=650)])
GOLDEN_TIMES = [284.48, 284.96, 285.36, 285.90, 286.40, 286.90, 287.56, 287.78, 289.09, 289.22, 289.47, 289.74, 290.32, 290.44, 290.58, 290.96,
                291.42, 291.52, 291.89, 292.19, 292.34, 292.48, 292.58, 292.93, 293.06, 293.22]

REELS['q20'] = dict(
    slug='shelly-keshet12-q1-3-miktzoot', duration=21.0,
    title=['3 המקצועות שהכי', 'מרגישים את ה-*AI*'],
    chips=dict(items=[('מזכירות', 14), ('שירות לקוחות', 18), ('מתכנתים', 20)], seg='three'),
    segments=[
        NAME_SEG,
        dict(id='q1', a=33.6333, b=37.05, question=True,
             words=[('איפה', 33.67), ('כבר', 34.42), ('כאן', 34.62), ('אצלנו', 34.84), ('בישראל', 35.25), ('הכי', 35.83), ('מרגישים', 36.13), ('את', 36.54), ('ה-AI?', 36.64)],
             caps='איפה כבר כאן / אצלנו בישראל | הכי מרגישים / את ה-AI?',
             shots=[dict(mode='tight', cx=655, jump=True)]),
        dict(id='three', a=37.8667, b=52.00, clip='three',
             times={0: 37.93, 15: 44.08},
             text='קודם כל, אנחנו יכולים לראות את זה ב-3 מקומות נורא ברורים: יש לנו את המזכירות, אנשים שעובדים בעצם בשירות לקוחות, ומתכנתים. אלה 3 מקומות שאפשר לראות אותם מאוד, כי עובדים עם בינה מלאכותית.',
             caps='קודם כל, / אנחנו יכולים | לראות את זה / *ב-3 מקומות* | נורא ברורים: | יש לנו את / *המזכירות,* | אנשים שעובדים / בעצם *בשירות לקוחות,* | *ומתכנתים.* | אלה 3 מקומות / שאפשר לראות אותם מאוד, | כי עובדים עם / *בינה מלאכותית.*',
             shots=[dict(to=CUT_HOSTS_TO_SHELLY_THREE, mode='wide', cx=690), dict(mode='tight', cx=672, jump=True)]),
    ],
)

REELS['q23'] = dict(
    slug='shelly-keshet12-q2-mi-yuchlaf', duration=23.0,
    title=['מי באמת', '*יוחלף* ב-AI?'],
    segments=[
        NAME_SEG,
        dict(id='q3', a=248.5333, b=253.895, question=True,
             words=[('תגידי,', 248.56), ('ה-AI', 248.83), ('גם', 249.07), ('מייצר...', 249.37),
                    ('מדובר', 250.11), ('תמיד', 250.87), ('על', 251.09), ('זה', 251.19), ('שהוא', 251.27), ('לוקח', 251.41), ('משרות,', 251.73),
                    ('אבל', 252.25), ('הוא', 252.41), ('גם', 252.49), ('מייצר', 252.57), ('משרות', 252.91), ('חדשות,', 253.21), ('לא?', 253.64)],
             caps='תגידי, ה-AI / גם מייצר... | מדובר תמיד על זה / שהוא לוקח משרות, | אבל הוא גם / מייצר משרות חדשות, לא?',
             shots=[dict(to=250.6667, mode='mid', cx=958, jump=True, tag=True), dict(mode='mid', cx=968, tag=False)]),
        dict(id='answer', a=279.3667, b=293.57, hold_from=CUT_SHELLY_TO_PAIR, hold_at=291.20,
             times=dict(enumerate([279.42, 279.63, 279.95, 280.27, 280.80, 281.82, 282.75, 283.05, 283.51] + GOLDEN_TIMES)),
             text='אז אפשר להגיד שיש מקומות שהתפתחו עוד מקצועות חדשים, וכל אחד יכול להיות יותר ממה שהוא כיום. זה הדבר הכי חשוב: זה לא שאנשים יוחלפו, אבל אנשים שלא יהיו להם את היכולות הם אלה שיוחלפו',
             caps='אז אפשר להגיד / שיש מקומות | שהתפתחו עוד / *מקצועות חדשים,* | וכל אחד / יכול להיות | *יותר* ממה / שהוא כיום. | זה הדבר / *הכי חשוב:* | זה לא שאנשים / ~יוחלפו,~',
             slam='אבל אנשים / שלא יהיו להם / את היכולות / הם אלה / *שיוחלפו.*', slam_from=25,
             shots=[dict(to=291.40, mode='tight', cx=706, jump=True), dict(mode='slam', cx=705)]),
    ],
)
