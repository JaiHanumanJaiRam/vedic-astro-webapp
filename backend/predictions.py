"""
Vedic Astrology Predictions Engine
Based on: Crux of Vedic Astrology - Timing of Events by Sanjay Rath
          Brihat Parashara Hora Shastra (BPHS)
          Phaladeepika by Mantreswara
          Saravali by Kalyana Varma
          Uttara Kalamrita by Kalidasa
"""

from datetime import datetime
from calculations import (
    SIGNS, SIGN_LORDS, SIGN_NATURE, SIGN_ELEMENT,
    NATURAL_BENEFICS, NATURAL_MALEFICS,
    OWN_SIGNS, EXALTATION, DEBILITATION,
    get_house_sign, houses_with_occupants
)
from dasa import DASA_YEARS, DASA_ORDER, PLANET_SYMBOLS

# ─────────────────────────────────────────────────────────────
#  Planet natural significations
# ─────────────────────────────────────────────────────────────
PLANET_SIGNIFICATIONS = {
    'Sun':     'Soul, ego, father, authority, government, vitality, leadership, confidence',
    'Moon':    'Mind, emotions, mother, public, comfort, intuition, imagination, adaptability',
    'Mars':    'Energy, courage, siblings, property, accidents, surgery, sports, ambition, drive',
    'Mercury': 'Intellect, communication, business, education, logic, adaptability, trade, writing',
    'Jupiter': 'Wisdom, expansion, wealth, children, religion, law, higher learning, optimism',
    'Venus':   'Love, beauty, relationships, arts, luxury, pleasures, spouse (for men), creativity',
    'Saturn':  'Discipline, karma, delays, longevity, service, hardship, perseverance, wisdom through suffering',
    'Rahu':    'Worldly desires, foreign connections, technology, illusion, ambition, unconventional paths',
    'Ketu':    'Spirituality, liberation, past life karma, detachment, occult, sudden events, inner wisdom',
}

# ─────────────────────────────────────────────────────────────
#  Planetary Relationships (Naisargika Sambandha)
# ─────────────────────────────────────────────────────────────
PLANET_FRIENDS = {
    'Sun':     ['Moon', 'Mars', 'Jupiter'],
    'Moon':    ['Sun', 'Mercury'],
    'Mars':    ['Sun', 'Moon', 'Jupiter'],
    'Mercury': ['Sun', 'Venus'],
    'Jupiter': ['Sun', 'Moon', 'Mars'],
    'Venus':   ['Mercury', 'Saturn'],
    'Saturn':  ['Mercury', 'Venus'],
    'Rahu':    ['Venus', 'Saturn'],
    'Ketu':    ['Mars', 'Venus'],
}

PLANET_ENEMIES = {
    'Sun':     ['Venus', 'Saturn'],
    'Moon':    [],
    'Mars':    ['Mercury'],
    'Mercury': ['Moon'],
    'Jupiter': ['Mercury', 'Venus'],
    'Venus':   ['Sun', 'Moon'],
    'Saturn':  ['Sun', 'Moon', 'Mars'],
    'Rahu':    ['Sun', 'Moon'],
    'Ketu':    ['Sun', 'Moon'],
}


def get_planet_relationship(p1: str, p2: str) -> str:
    """Returns 'Friend', 'Enemy', or 'Neutral' between two planets."""
    if p1 == p2:
        return 'Same'
    if p2 in PLANET_FRIENDS.get(p1, []):
        return 'Friend'
    if p2 in PLANET_ENEMIES.get(p1, []):
        return 'Enemy'
    return 'Neutral'


# ─────────────────────────────────────────────────────────────
#  House significations
# ─────────────────────────────────────────────────────────────
HOUSE_SIGNIFICATIONS = {
    1:  ('Self & Personality', 'Physical body, personality, appearance, health, vitality, general life prospects'),
    2:  ('Wealth & Family', 'Accumulated wealth, family, speech, food, early education, face, right eye'),
    3:  ('Courage & Siblings', 'Courage, younger siblings, short travels, communication, skills, effort, hands'),
    4:  ('Home & Mother', 'Home, mother, land, vehicles, formal education, happiness, inner peace, heart'),
    5:  ('Intelligence & Children', 'Intelligence, children, speculation, past life merits, creativity, romance, mantras'),
    6:  ('Enemies & Debts', 'Enemies, debts, diseases, obstacles, service, litigation, maternal uncle, daily routine'),
    7:  ('Marriage & Partnerships', 'Spouse, business partners, foreign travel, open enemies, public dealings'),
    8:  ('Longevity & Transformation', 'Longevity, transformation, hidden matters, inheritance, occult, sudden changes, research'),
    9:  ('Fortune & Dharma', 'Higher wisdom, father, religion, long journeys, luck, philosophy, law, gurus'),
    10: ('Career & Status', 'Career, profession, social status, fame, authority, public recognition, achievements'),
    11: ('Gains & Aspirations', 'Income, gains, elder siblings, social circle, fulfillment of desires, networking'),
    12: ('Loss & Liberation', 'Expenditure, foreign lands, liberation, bed pleasures, hidden enemies, hospital, spirituality'),
}

# ─────────────────────────────────────────────────────────────
#  Planet-in-House Dasa Results  (108 combinations)
#  Sources: BPHS Ch.46, Phaladeepika, Saravali, Uttara Kalamrita
# ─────────────────────────────────────────────────────────────
PLANET_IN_HOUSE_DASA = {
    'Sun': {
        1:  ("Authority & Vitality",
             "Sun in the 1st during its dasa brings personal empowerment, leadership visibility, and natural authority. Career advancement through direct effort and governmental connections is highlighted. Health is robust and you attract powerful patrons. Father's blessings or a father-figure's support plays a key role. Guard against arrogance."),
        2:  ("Speech, Family & Wealth",
             "Sun in the 2nd activates family dynamics, accumulated wealth, and the power of speech. Financial fluctuations occur — gains through authority but expenditure on family. Eye and dental health deserve attention. Your words carry weight; conflicts within the family circle are possible if speech is not measured."),
        3:  ("Courage & Communication",
             "Sun in the 3rd gives courage, communication authority, and professional drive. Siblings (especially brothers) become prominent. Short travels for professional advancement succeed. Media, administrative writing, or government communication roles bring recognition. Competitive victories are won through boldness."),
        4:  ("Property & Mother",
             "Sun in the 4th brings real estate transactions, property acquisition or change, and a heightened focus on the home. Mother's health or relationship with her requires attention. Vehicles may change. Change of residence is likely. There is a pull toward building a secure domestic base as a foundation for outer success."),
        5:  ("Intelligence, Children & Politics",
             "Sun in the 5th favours creativity, political involvement, and intellectual achievement. Speculation brings gains when guided by clarity. Children's accomplishments become a source of pride. Romantic interests involve prominent people. Academic or creative pursuits are highly rewarded and publicly recognised."),
        6:  ("Victory Over Enemies",
             "Sun in the 6th delivers victory over adversaries, competitors, and legal opponents. Service in healthcare, law enforcement, government administration, or military thrives. However, conflicts with authority figures and heart or eye-related health concerns should not be ignored. Discipline over diet and lifestyle is necessary."),
        7:  ("Partnerships & Public Life",
             "Sun in the 7th highlights marriage, business partnerships, and public dealings. An authoritative or government-connected spouse or partner may feature. Professional travel is frequent. Ego clashes in relationships require conscious management; success comes through balance rather than dominance. Legal matters may arise."),
        8:  ("Transformation & Hidden Matters",
             "Sun in the 8th is a period of karmic reckoning — longevity concerns, hidden power dynamics, and research come to the fore. Investigation, occult study, or legacy matters occupy the mind. Inheritance or a partner's finances may become significant. Chronic health issues (especially vitality and heart) require proactive care."),
        9:  ("Fortune, Dharma & Father",
             "Sun in the 9th is one of its finest placements. Father's blessings flow strongly. Higher learning, legal success, religious study, and long journeys bring rewards. Fortune works naturally in your favour and you align with dharmic paths. Teaching, law, or spiritual leadership roles bring recognition and inner satisfaction."),
        10: ("Career Peak & Public Recognition",
             "Sun in the 10th during Sun dasa is the classic combination for worldly achievement. Career reaches a definitive peak — promotions, public recognition, and government appointments. Your name becomes known in your field and authority roles expand significantly. This is the period to pursue your most ambitious professional goals."),
        11: ("Gains & Powerful Connections",
             "Sun in the 11th brings financial gains, fulfillment of long-cherished ambitions, and support from influential elders and authority figures. Your social circle expands to include powerful patrons. Business income improves. Networking with government or corporate elites opens significant doors. Ambitions begin manifesting concretely."),
        12: ("Foreign & Spiritual Pursuits",
             "Sun in the 12th turns energy toward foreign travel, spiritual retreat, and inner realisation. Expenditure on health or institutional matters is possible. Hidden adversaries may surface briefly. Eye health requires monitoring. For those on a spiritual path, this can be a period of genuine inner awakening and liberation from ego."),
    },
    'Moon': {
        1:  ("Public Recognition & Emotional Warmth",
             "Moon in the 1st during its dasa brings public visibility, natural popularity, and emotional intelligence that draws people in. Travel, changes of residence, and fluid life circumstances characterise this period. The bond with mother is central and supportive. Domestic life is emotionally fulfilling and your reputation grows organically."),
        2:  ("Family Harmony & Emotional Wealth",
             "Moon in the 2nd brings emotional investment in family, accumulation through nurturing fields, and enhanced family harmony. Speech becomes empathetic and persuasive. Financial gains occur through the public, female clients, or mother. The home environment improves and a spirit of comfort and abundance pervades the household."),
        3:  ("Emotional Communication & Siblings",
             "Moon in the 3rd activates intuitive communication, writing with emotional resonance, and bonding with siblings. Short journeys for nurturing or creative purposes bring rewards. Media, publishing, or care-related communication is favoured. Mental agility is strong but emotional restlessness must be channelled productively."),
        4:  ("Domestic Bliss & Mother",
             "Moon in its natural 4th house during Moon dasa brings deep emotional satisfaction. Mother's health and relationship take centre stage. Focus on property, home, and inner peace is strong. Vehicle purchases and home environment changes are prominent. Formal education may resume or complete. Inner contentment is the hallmark."),
        5:  ("Creativity, Romance & Children",
             "Moon in the 5th activates the heart through children, romance, and creative expression. Birth of children or significant events concerning existing children are common. Romantic life becomes emotionally rich. Speculation yields results when intuition guides. Artistic or nurturing creative expression flows naturally and gains appreciation."),
        6:  ("Health Management & Service",
             "Moon in the 6th calls for careful management of digestive, fluid, and lymphatic health. Service work — nursing, social work, food service, counselling — brings career rewards. There may be conflicts with maternal figures or female co-workers. Debt repayment and resolution of long-standing disputes proceed with effort."),
        7:  ("Partnerships & Public Dealings",
             "Moon in the 7th highlights marriage, committed partnerships, and public interaction. The spouse becomes emotionally central in your life. Business partnerships in public or caring fields flourish. Travel for partnership reasons is common. Emotional maturity in relationships is the key to success during this period."),
        8:  ("Emotional Transformation",
             "Moon in the 8th brings emotional depth, psychological sensitivity, and transformative experiences. Hidden matters surface. Mental fluctuations may accompany deep inner growth. Research into psychological or metaphysical fields is favoured. Mother's health may require attention. Finances connected to the spouse emerge as a theme."),
        9:  ("Fortune, Pilgrimage & Blessings",
             "Moon in the 9th is deeply fortunate — luck flows naturally, pilgrimages and long journeys are rewarding, and wise teachers or mentors influence your path. Mother's blessings are especially strong. A growing appreciation for philosophy, spirituality, or humanitarian learning marks this as one of the most blessed periods."),
        10: ("Public Career & Recognition",
             "Moon in the 10th brings career in public-facing roles — hospitality, healthcare, education, public service, or creative fields. Recognition and public respect grow. Your reputation is associated with warmth and trustworthiness. Mother's influence shapes career direction. Emotional intelligence becomes your greatest professional asset."),
        11: ("Social Gains & Desires Fulfilled",
             "Moon in the 11th brings financial gains, social expansion, and the fulfillment of emotional aspirations. Elder sisters or female friends play supportive roles. Gains through public activities or nurturing ventures. Social networks grow and bring tangible benefits. Long-cherished desires — particularly around home and family — begin to manifest."),
        12: ("Spiritual Depth & Foreign Experiences",
             "Moon in the 12th turns energy toward spiritual practice, foreign experiences, and introspective retreat. Sleep quality and emotional drainage from hidden sources may need attention. However, meditation, healing work, and inner reflection are powerfully supported. Foreign residence brings unexpected emotional insights and spiritual growth."),
    },
    'Mars': {
        1:  ("Energy, Drive & Bold Action",
             "Mars in the 1st during its dasa gives exceptional physical energy, competitive drive, and bold ambition. Physical achievements — in sports, construction, law enforcement, or surgery — are highlighted. The tendency toward accidents, conflicts, and surgeries must be carefully managed. Your courage will be tested and decisively rewarded."),
        2:  ("Property, Finance & Family",
             "Mars in the 2nd activates property transactions, family conflicts around finances or land, and bold speech. Financial aggression can lead to gains but also to disputes. Real estate is the primary wealth driver. Guard against harsh speech causing family rifts. Dental health and dietary discipline both need attention."),
        3:  ("Courage, Siblings & Technical Skills",
             "Mars in its natural 3rd house during Mars dasa is highly energising. Siblings (especially brothers) play key roles. Courage leads to breakthroughs. Military, police, sports, technical trades, or engineering are extremely favoured. Short journeys for competitive or professional purposes bring decisive success and recognition."),
        4:  ("Property Acquisition & Home",
             "Mars in the 4th activates real estate, property acquisition or disputes, vehicles, and the home environment. Construction, renovation, and land matters are the primary themes. Mother's health may be a concern. Changes in the home — building, buying, or relocating — are common. Guard against domestic conflicts arising from impatience."),
        5:  ("Competitive Intellect & Romance",
             "Mars in the 5th brings passionate romance, competitive academic performance, and daring speculation. Events around children, particularly sons, are prominent. Love affairs are intense. Speculation in stocks, land, or ventures can yield gains with discipline. The mind is sharp and competitive — channel it into productive achievement."),
        6:  ("Victory Over Enemies",
             "Mars in the 6th — a powerful upachaya position — during Mars dasa delivers decisive victory over enemies, competitors, and obstacles. Legal battles are won. Career in service, military, police, healthcare, or litigation thrives. Physical strength is paramount. Guard against infections, wounds, and impulsive actions that invite conflict."),
        7:  ("Partnerships & Competition",
             "Mars in the 7th creates dynamic and competitive partnership scenarios. Business partnerships thrive where both parties pursue an ambitious goal together. Marriage may involve an assertive or driven spouse. Legal battles or public competitions are likely. Travel for business brings active, energetic results."),
        8:  ("Transformation & Surgery",
             "Mars in the 8th requires careful health management — surgeries, sudden accidents, or transformative crises are possible. However, this placement gives powerful investigative, research, and detective abilities. Dramatic personal transformation is possible through disciplined inner work. Inheritance matters and hidden finances emerge."),
        9:  ("Dharmic Action & Long Journeys",
             "Mars in the 9th brings courageous action in the realm of dharma — competitive academic pursuits, adventures in foreign lands, and father's health requiring attention. Long purposeful journeys are common. A fighter's approach to religion or philosophy may emerge. Legal ventures undertaken with courage eventually succeed."),
        10: ("Career Peak Through Effort",
             "Mars in the 10th — one of the strongest career placements — during Mars dasa brings a decisive career peak through technical mastery, physical excellence, or competitive performance. Military, police, surgery, engineering, sports management, and construction leadership thrive. Hard-won recognition and professional dominance are the rewards."),
        11: ("Gains Through Property & Effort",
             "Mars in the 11th brings gains through real estate, technical ventures, competitive business, and bold strategy. Elder siblings may support or compete with you. Fulfillment of professional goals comes through sustained effort. Financial gains accelerate in the latter part of the period. Your social circle includes achievers and builders."),
        12: ("Foreign Adventure & Spiritual Discipline",
             "Mars in the 12th spends energy on foreign ventures, spiritual austerities, or hidden battles. Expenditure on property or litigation in distant places. A pull toward solitary discipline — martial arts, fitness, or retreat — is strong. Hidden enemies are overcome through indirect means. Manage anger to avoid self-sabotage."),
    },
    'Mercury': {
        1:  ("Intellect, Versatility & Communication",
             "Mercury in the 1st during its dasa brings exceptional analytical sharpness, communicative brilliance, and youthful versatility. Business opportunities, writing projects, and educational achievements emerge prominently. Your intellect commands respect and admiration. Multiple roles or projects may be pursued simultaneously — channel this energy well."),
        2:  ("Business, Speech & Wealth",
             "Mercury in the 2nd gives gains through trade, business, financial analysis, and persuasive speech. Articulate communication brings opportunities. Family discussions around finance or education are common. Multiple income streams emerge. Skills in language, mathematics, accounting, or data are monetized effectively during this period."),
        3:  ("Communication Excellence",
             "Mercury in its natural 3rd house during Mercury dasa is the combination for communication mastery. Writing, publishing, journalism, sales, and trade excel. Short journeys for business or education succeed. Siblings — particularly sisters — play important roles. Skills in craft, technology, or vocal arts achieve professional recognition."),
        4:  ("Education & Real Estate Analysis",
             "Mercury in the 4th brings intellectual investment in the home, real estate dealings through analytical research, and formal educational pursuits. Vehicles or technology for the home may be acquired. Certification or a degree completes. Mother's intellectual guidance proves valuable. Working from home in analytical or communication roles thrives."),
        5:  ("Academic Excellence & Creative Analysis",
             "Mercury in the 5th sharpens intellect for academic, creative, and speculative pursuits. Children's education becomes a priority. Analytical speculation in markets, technology, or investments yields gains. Romance through intellectual connection. Writing, teaching, or problem-solving creativity is highly rewarded and publicly appreciated."),
        6:  ("Analytical Problem-Solving & Service",
             "Mercury in the 6th brings intellectual engagement with health, litigation, and service industries. Medical analysis, legal reasoning, or data-driven service work is favoured. Nervous system and digestive health need monitoring. Enemies are outmanoeuvred through wit and careful strategy. Debt resolution through intelligent financial planning."),
        7:  ("Business Partnerships & Trade",
             "Mercury in the 7th activates business partnerships, contractual agreements, and travel for trade. A communicative, analytical spouse or business partner features prominently. Multiple partnerships or deals may run simultaneously. Public dealings through writing, consulting, or analytical services flourish. Contracts require careful review before signing."),
        8:  ("Research, Investigation & Hidden Knowledge",
             "Mercury in the 8th brings deep research capability, interest in hidden knowledge, psychology, or investigation. Tax, insurance, and joint financial matters require careful analytical attention. Psychological studies, investigative writing, or forensic analysis are highlighted. Health of the nervous system and intestinal tract needs monitoring."),
        9:  ("Higher Learning & Philosophical Writing",
             "Mercury in the 9th brings opportunities for higher education, philosophical study, legal pursuits, and foreign language mastery. Long journeys for intellectual purposes succeed. A wise teacher or guru influences your path through clear reasoning. Religious texts, law, or linguistic study bring recognition and significant intellectual fulfillment."),
        10: ("Career in Communication & Technology",
             "Mercury in the 10th brings career advancement through communication, technology, business, education, or analytical roles. Writing, teaching, consulting, IT, finance, and trading roles excel. Your analytical reputation brings significant professional recognition and income. Multiple career streams may run simultaneously — maintain focus."),
        11: ("Business Gains & Intellectual Networking",
             "Mercury in the 11th activates financial gains through business, networking, and intellectual pursuits. Social circles expand to include traders, technologists, and intellectuals. Elder siblings support in business matters. Multiple income streams and business profits accelerate. Communication-based ventures and digital platforms succeed."),
        12: ("Foreign Business & Spiritual Writing",
             "Mercury in the 12th brings intellectual pursuits in foreign lands, spiritual or psychological writing, and introspective analysis. Expenses on education or travel abroad. Hidden intellectual work — deep research, writing in solitude — can produce significant results. Guard against mental scattered energy by establishing creative discipline."),
    },
    'Jupiter': {
        1:  ("Wisdom, Expansion & Abundance",
             "Jupiter in the 1st during its dasa is one of the most auspicious combinations possible. Wisdom, spiritual depth, and natural generosity characterise this period. You attract teachers, mentors, and benevolent connections. Health improves, fortune flows, and your philosophical outlook deepens. Weight gain is a common side effect of Jupiter's expansion."),
        2:  ("Wealth, Family Harmony & Wise Speech",
             "Jupiter in the 2nd brings financial prosperity, accumulation of wealth and knowledge, and remarkable family harmony. Your speech is wise and beneficial, attracting trust and respect. Investment in education, gold, or real estate yields long-term gains. Family members prosper and a spirit of genuine abundance pervades the household."),
        3:  ("Wise Communication & Sibling Blessings",
             "Jupiter in the 3rd brings a philosophical and optimistic quality to communication and short journeys. Younger siblings benefit from your wisdom or receive blessings through you. Writing educational or philosophical content flourishes. Short journeys for spiritual or educational purposes are rewarding. Voice and hands are used in service of others."),
        4:  ("Domestic Blessings & Property Gains",
             "Jupiter in the 4th brings great blessings to home life — property acquisition, vehicles, and a genuinely harmonious household. Mother's wellbeing is positive. Formal education may complete or resume productively. Inner peace is the hallmark of this period. Real estate investments for long-term benefit are favoured and generally prosper."),
        5:  ("Children, Wisdom & Prosperity",
             "Jupiter in its Moolatrikona 5th house during Jupiter dasa is exceptionally auspicious. Children are born or bring great joy. Creative intelligence peaks. Speculation and investment guided by wisdom yield substantial returns. Romantic life is fulfilling and often leads to commitment. Political success through benevolent and principled leadership."),
        6:  ("Victory Through Wisdom & Service",
             "Jupiter in the 6th brings wisdom to the resolution of enemies, debts, and health issues. Service in educational, legal, medical, or spiritual fields flourishes. Legal battles are eventually won through patience and principle. Liver health needs attention with Jupiter here. A philosophical approach transforms challenges into genuine wisdom."),
        7:  ("Marriage Blessings & Partnership",
             "Jupiter in the 7th brings blessings to marriage and committed partnerships. For unmarried individuals, Jupiter's dasa with the 7th house often coincides with marriage. A wise, generous, or spiritually inclined partner is indicated. Legal matters resolve favourably. Foreign travels for dharmic or educational purposes are rewarding."),
        8:  ("Spiritual Transformation & Protected Longevity",
             "Jupiter in the 8th protects longevity and brings philosophical depth to life's transformations. Inheritance, occult research, and metaphysical study are highlighted. While challenges of the 8th house are present, Jupiter ensures wisdom is extracted from every trial and that no transformation leads to permanent ruin."),
        9:  ("Peak Fortune & Dharma",
             "Jupiter in the 9th — one of its finest placements — during Jupiter dasa represents the zenith of fortune and dharmic alignment. Father's blessings or a profound guru shapes your path. Long journeys to sacred destinations. Legal and academic success. This combination often marks the most fortunate and spiritually meaningful years of a lifetime."),
        10: ("Career Leadership, Dharma & Fame",
             "Jupiter in the 10th brings career leadership, public recognition, and fame through dharmic work. Teaching, counselling, law, philosophy, finance, or management roles excel. Your professional reputation for wisdom and integrity grows significantly. Public respect and institutional recognition mark this period as a career high-water point."),
        11: ("Maximum Gains & Desires Fulfilled",
             "Jupiter in the 11th is the classic placement for maximum material gains and fulfillment of desires. Income expands, social networks bring abundant opportunities, and elder siblings prosper. All types of gains — financial, intellectual, social — are elevated. Long-cherished aspirations begin to manifest with remarkable and sometimes surprising ease."),
        12: ("Spiritual Liberation & Charitable Wisdom",
             "Jupiter in the 12th brings a deeply spiritual period — retreat, foreign residence for learning, charitable giving, and inner liberation. Expenses are on wisdom, education, or spiritual pursuits, making them investments in the highest sense. Contact with gurus, ashrams, or foreign spiritual traditions is transformatively common."),
    },
    'Venus': {
        1:  ("Beauty, Charm & Relationship Harmony",
             "Venus in the 1st during its long dasa brings beauty, physical charm, artistic recognition, and harmonious relationships. Material comforts come naturally and pleasures are abundant. Romantic and creative pursuits flourish. You attract admirers and partners with ease. Aesthetic refinement, artistic expression, and appreciation of life's finer things define this era."),
        2:  ("Wealth, Luxury & Family Harmony",
             "Venus in the 2nd accumulates wealth through artistic, beauty, luxury, or hospitality industries. Family life is harmonious and comfortable. Speech is melodious and persuasive. Luxurious items, jewellery, and quality possessions enter the home. Financial security through creative work, relationships, or artistic talent is a hallmark of this period."),
        3:  ("Creative Skills & Artistic Communication",
             "Venus in the 3rd brings artistic skills, musical or vocal talents, creative communication, and pleasurable short journeys. Relationships with sisters and female companions are enriching. The hands are used in art, beauty, or craft. Short travel for pleasure or creative collaboration consistently brings joyful and productive experiences."),
        4:  ("Domestic Beauty & Deep Comfort",
             "Venus in the 4th brings a beautiful and comfortable home, vehicles of quality, and a harmonious mother relationship. Property acquisitions with aesthetic value are common. The domestic environment is refined, pleasing, and socially welcoming. A deep sense of inner contentment and emotional security pervades this entire period."),
        5:  ("Romance, Arts & Children",
             "Venus in the 5th during Venus dasa is the finest combination for romantic fulfillment, creative self-expression, and the joy of children. Love affairs are beautiful and potentially leading to long-term partnership. Children bring profound joy. Artistic or entertainment career reaches new heights. Speculative gains through creative ventures are possible."),
        6:  ("Health Awareness & Service Arts",
             "Venus in the 6th calls for careful attention to reproductive and kidney health. However, this placement also brings success in healing arts — beauty therapy, nursing, aesthetic medicine, or creative healthcare. Relationship conflicts may arise over fairness and reciprocity. Service in creative or caring industries is well rewarded."),
        7:  ("Marriage & Partnership Peak",
             "Venus in its natural 7th house during Venus dasa is the classic indicator of marriage or deeply fulfilling partnership. A beautiful, artistic, or refined partner enters or the existing bond deepens significantly. Business partnerships in creative, luxury, or artistic fields excel. Public charm and relational diplomacy are at their absolute peak."),
        8:  ("Hidden Pleasures & Transformation",
             "Venus in the 8th brings sensual transformation, inherited wealth or assets from partners, and an interest in hidden arts. Relationships undergo deep metamorphosis. A partner's financial situation improves. Creative work with psychological or transformative themes is deeply rewarding. Beauty and comfort in private settings become important sanctuaries."),
        9:  ("Dharmic Pleasures & Foreign Beauty",
             "Venus in the 9th brings beautifully fortunate circumstances — aesthetic philosophy, encounter with foreign art forms, religious or spiritual creativity, and the blessings of beautiful wisdom. Luck flows through creative pursuits. A spiritually inclined or artistic partner may come from a foreign culture or distinctly different background."),
        10: ("Artistic Career & Public Charm",
             "Venus in the 10th brings career success through art, entertainment, fashion, hospitality, beauty, diplomacy, or luxury industries. Public charm and aesthetic reputation attract high-profile professional opportunities. Social status rises through creative achievement. This period marks major career recognition and public acclaim in Venus-ruled fields."),
        11: ("Luxury Gains & Social Pleasures",
             "Venus in the 11th brings gains of luxury items, financial profits from creative or beauty ventures, and a rich social circle of artists, creative professionals, and refined individuals. Romantic relationships with socially prominent individuals are possible. Long-cherished romantic or material desires begin to manifest with pleasing regularity."),
        12: ("Foreign Pleasures & Spiritual Arts",
             "Venus in the 12th brings pleasures in secluded, foreign, or spiritual settings. Significant relationships formed in private or abroad may be complex but deeply meaningful. Creative retreat and solitary artistic work are deeply productive. Expenses on luxury, beauty, or pleasure — while high — are often genuinely fulfilling and restorative."),
    },
    'Saturn': {
        1:  ("Karmic Discipline & Life Restructuring",
             "Saturn in the 1st during its long dasa demands a fundamental restructuring of identity, health, and life foundations. Early in the period, physical limitations or health challenges may test you. Over time, discipline, perseverance, and systematic effort build enduring foundations. Longevity is generally protected despite the initial hardships."),
        2:  ("Financial Discipline & Family Duties",
             "Saturn in the 2nd brings financial caution, heavy family responsibilities, and the need for disciplined resource management. Initial restrictions give way to steady long-term accumulation through consistent effort. Speech becomes measured and authoritative. Obligations to elderly family members or family structures demand significant time and resources."),
        3:  ("Hard Work in Communication & Trade",
             "Saturn in the 3rd brings delayed but eventually rewarding results through sustained effort in communication, writing, technical work, or trade. Siblings may face hardships requiring your support. Short journeys are taken for serious, duty-bound purposes. The hands and voice develop real mastery through years of disciplined practice."),
        4:  ("Property Burdens & Mother's Care",
             "Saturn in the 4th brings property-related burdens, obligations to the home environment, and mother's health becoming a responsibility. Real estate matters move slowly but eventually resolve. A strong sense of duty toward home and family is felt. Building property or career from home through disciplined effort is favoured over the long run."),
        5:  ("Creative Discipline & Children",
             "Saturn in the 5th brings delays and discipline to children, romance, and creative expression. Speculation requires extreme caution — impulsive losses are possible. However, creative work undertaken with patience produces enduring, respected results. Children's education requires sustained investment. Romance deepens meaningfully with genuine commitment."),
        6:  ("Overcoming Through Perseverance",
             "Saturn in the 6th — a natural strength — brings eventual and decisive victory over enemies, chronic debts, and long-standing health issues through sheer persistence. Technical work in healthcare, engineering, or industry is highly favoured. Discipline transforms what were chronic challenges into long-term professional and personal strengths."),
        7:  ("Partnership Tests & Long-Term Commitment",
             "Saturn in the 7th tests partnerships, marriages, and legal matters with delay, obligation, and karmic weight. Partnerships formed here are built on duty and mutual respect rather than passion, but prove enduring. Legal battles require sustained patience and professional guidance. Long-term service-based partnerships are common and ultimately rewarding."),
        8:  ("Longevity Through Caution",
             "Saturn in the 8th protects longevity through caution, discipline, and careful health management. However, chronic conditions, hidden obligations, and karmic burdens from the past surface for gradual resolution. Research, insurance, mining, or occult fields requiring patience and persistence are rewarded over the long term."),
        9:  ("Dharma Through Duty & Discipline",
             "Saturn in the 9th brings philosophical and religious discipline — following a structured spiritual path, fulfilling duties to father or teacher, and undertaking purposeful long journeys. Luck arrives slowly but surely through earnest effort. A mature, disciplined approach to dharma eventually brings lasting fortune and deep wisdom."),
        10: ("Career Built Through Sustained Toil",
             "Saturn in the 10th — one of its strongest career placements — during Saturn dasa builds career through unrelenting effort, technical mastery, and disciplined performance. Promotions are delayed but solid and highly respected. Social status rises incrementally but permanently. Authority over systems or large numbers of people rewards consistent effort."),
        11: ("Delayed but Steady Gains",
             "Saturn in the 11th brings financial gains and goal fulfillment through long-term strategy rather than quick wins. Elder siblings may face challenges. Social networks are serious, professional, and service-oriented. Income from traditional industries, real estate, or technical service sectors grows steadily and reliably over the full period."),
        12: ("Spiritual Austerities & Long-Term Service",
             "Saturn in the 12th during its own dasa calls for deep spiritual austerities, long-term service in foreign or institutional settings, and systematic management of expenditure. Periods of productive isolation. The path of liberation through disciplined service and considered renunciation becomes genuinely attractive and philosophically satisfying."),
    },
    'Rahu': {
        1:  ("Ambitious Reinvention & Foreign Influence",
             "Rahu in the 1st during Rahu dasa brings powerful ambition, unconventional self-reinvention, and foreign or technological influences that transform identity. You are drawn into unfamiliar territories that ultimately define you. Unusual career paths or lifestyle changes bring both disorientation and sudden, significant advancement."),
        2:  ("Foreign Income & Unconventional Wealth",
             "Rahu in the 2nd activates foreign income sources, unconventional financial ventures, and unusual family dynamics. Sudden gains from unexpected channels are possible. Speech may become extraordinarily persuasive — or deceptive. Caution with food, speculation, and financial promises from strangers is strongly advised."),
        3:  ("Technology, Media & Unconventional Paths",
             "Rahu in the 3rd brings success through media, technology, digital communication, and foreign networks. Siblings play unusual or unexpected roles. Short journeys take you to unfamiliar or foreign environments. Technological skills and digital communication platforms bring significant and sometimes surprising gains."),
        4:  ("Unconventional Residence & Foreign Home",
             "Rahu in the 4th brings a foreign or unconventional home environment, unusual mother relationship, and disruption in domestic life followed by a completely new domestic order. Technology in the home, unusual properties, or non-traditional living arrangements define this phase. Foreign residence is strongly possible."),
        5:  ("Speculative Fortune & Unconventional Creativity",
             "Rahu in the 5th brings unconventional approaches to romance, unusual child-related events, and speculative gains through technology, foreign markets, or innovative thinking. Creative intellect thrives in unconventional, cutting-edge domains. Intelligence is sharp but must be directed with ethical discernment."),
        6:  ("Victory Through Cunning & Strategy",
             "Rahu in the 6th brings decisive victory over enemies through strategic cunning, technological advantage, or unconventional methods. Foreign service or multicultural work environments thrive. Health issues from unusual or hard-to-diagnose causes require specialist attention. Legal battles involve unexpected, complex twists that ultimately resolve."),
        7:  ("Foreign Partners & International Business",
             "Rahu in the 7th brings partnerships with foreign nationals, unconventional business deals, and international dealings. The spouse or partner may be from a markedly different background or culture. Travel for partnerships is frequent and productive. Unconventional relationship arrangements may challenge traditional expectations."),
        8:  ("Hidden Power, Occult & Sudden Changes",
             "Rahu in the 8th activates hidden power, occult research, sudden transformative events, and unusual inheritance. Dramatic life changes — sudden gains or losses — are likely. Research in technology, psychology, or metaphysics can yield significant breakthroughs. Health issues may be unusual in nature or slow to diagnose accurately."),
        9:  ("Foreign Dharma & Unconventional Learning",
             "Rahu in the 9th brings exposure to foreign religions, unconventional philosophical systems, and overseas educational opportunities. Long journeys to foreign lands bring transformative and life-changing experiences. Unusual teachers from different cultural backgrounds guide this period. Immigration or long-term relocation abroad is strongly possible."),
        10: ("Technological Career & Unconventional Fame",
             "Rahu in the 10th brings career success through foreign connections, technology, media, or cutting-edge industries. Sudden rises to prominence are possible. Work in international organisations, cross-cultural settings, or innovative technology is highlighted. Career disruptions eventually lead to higher-level, unconventional success."),
        11: ("Foreign Gains & Technological Profits",
             "Rahu in the 11th brings gains through foreign markets, technology, unconventional social circles, and unexpected windfalls. Networking with foreign or non-traditional figures opens significant doors. Financial gains come through indirect or innovative channels. Elder connections from different backgrounds become important allies."),
        12: ("Foreign Residence & Spiritual Confusion",
             "Rahu in the 12th brings a strong pull toward foreign residence, hidden pleasures, and a tension between spiritual confusion and genuine mystical experiences. Long-term residence abroad is very possible. Expenses from unknown sources require management. The conflict between worldly desire and spiritual liberation is keenly and constantly felt."),
    },
    'Ketu': {
        1:  ("Detachment & Spiritual Identity",
             "Ketu in the 1st during Ketu dasa brings detachment from physical identity, unusual health experiences, and a deep pull toward spiritual self-understanding. Past-life skills and karmic patterns resurface. Physical energy is erratic. Psychic sensitivity heightens. The outer world feels less compelling than the inner world of meaning and spirit."),
        2:  ("Spiritual Speech & Detachment from Wealth",
             "Ketu in the 2nd brings detachment from material accumulation, a psychic or spiritually charged quality to speech, and a loosening of family attachments. Hidden or past-life resources may emerge unexpectedly. The natural tendency is to give rather than accumulate. Mantra practice, spiritual discourse, and simplicity are powerfully supported."),
        3:  ("Psychic Communication & Solitary Journeys",
             "Ketu in the 3rd brings intuitive or psychic communication, solitary purposeful journeys, and a withdrawal from superficial social interaction. Siblings may be absent or take unusual paths. Writing or communication with metaphysical or spiritual themes is deeply rewarding. Inner silence is genuinely more valued than external noise."),
        4:  ("Ancestral Themes & Spiritual Roots",
             "Ketu in the 4th brings themes of ancestral property, withdrawal from ordinary domestic life, and a search for spiritual roots. The home environment takes on a meditative quality. Mother's spiritual path influences yours. Past-life impressions connected to land, property, or the concept of 'home' surface for conscious resolution."),
        5:  ("Spiritual Children & Past-Life Intelligence",
             "Ketu in the 5th brings spiritually gifted or unusual children, a past-life quality to intellectual pursuits, and a natural detachment from romantic outcomes. Speculation is generally unfavourable — conservatism is strongly advisable. Mantra practice, past-life exploration, and occult study are naturally and deeply supported."),
        6:  ("Karmic Healing & Release from Old Burdens",
             "Ketu in the 6th brings release from old enemies, karmic debts, and chronic health patterns. Spiritual healing, energy medicine, or psychic approaches to wellbeing are highlighted. Service to those in genuine need — particularly in healing or spiritual contexts — brings deep fulfillment and the resolution of past-life service debts."),
        7:  ("Karmic Relationships & Spiritual Partnership",
             "Ketu in the 7th brings past-life connections to surface in partnerships — a sense of deep, inexplicable familiarity with the partner. Separation or spiritual detachment in relationships is possible. The partner may be spiritually inclined or otherworldly. Legal matters may dissolve or resolve in unexpected ways."),
        8:  ("Deep Occult Knowledge & Transformation",
             "Ketu in the 8th is one of its most powerful placements for occult research, mystical transformation, and deep psychic investigation. Past-life skills in metaphysical sciences emerge naturally. Longevity is generally protected. Sudden, inexplicable changes transform life in ways that prove ultimately and profoundly spiritually liberating."),
        9:  ("Mystical Dharma & Saintly Teachers",
             "Ketu in the 9th brings mystical dharma, encounters with saintly or unusual teachers, and a deep connection to past-life religious traditions. Journeys to spiritually significant places. Father may have an unusual or deeply spiritual life. Orthodox religion is questioned in favour of direct, unmediated spiritual experience."),
        10: ("Spiritual Vocation & Karmic Resolution",
             "Ketu in the 10th brings a spiritualisation of career — often a turn away from conventional success toward service, healing, or teaching. Past-life professional karma completes during this period. Public recognition may come through unusual or spiritual work. Worldly ambition diminishes naturally in favour of meaningful, purpose-driven contribution."),
        11: ("Release of Old Ambitions",
             "Ketu in the 11th brings a natural release of old ambitions, material desires, and attachment to social status. Gains may arrive from unexpected, past-life-connected sources. The social circle shifts toward metaphysical, healing, or spiritually oriented communities. Elder connections fade as new, more meaningful ones emerge."),
        12: ("Liberation & Spiritual Retreat",
             "Ketu in the 12th — approaching its exaltation territory — during Ketu dasa is among the most powerfully spiritual combinations. Liberation, deep meditation, purposeful retreat from the world, and direct spiritual experience are the hallmarks. Foreign spiritual residence is strongly possible. The individual self and the divine feel genuinely, deeply close."),
    },
}


# ─────────────────────────────────────────────────────────────
#  Yogakaraka
# ─────────────────────────────────────────────────────────────
def get_yogakaraka(asc_sign: str) -> list:
    YOGAKARAKAS = {
        'Aries':       ['Sun'],
        'Taurus':      ['Saturn'],
        'Gemini':      ['Venus'],
        'Cancer':      ['Mars'],
        'Leo':         ['Mars'],
        'Virgo':       ['Venus'],
        'Libra':       ['Saturn'],
        'Scorpio':     ['Moon'],
        'Sagittarius': ['Sun'],
        'Capricorn':   ['Venus'],
        'Aquarius':    ['Venus'],
        'Pisces':      ['Mars', 'Moon'],
    }
    return YOGAKARAKAS.get(asc_sign, [])


# ─────────────────────────────────────────────────────────────
#  Badhak
# ─────────────────────────────────────────────────────────────
BADHAK_SIGNS = {
    'Aries': ('Aquarius', 'Saturn'), 'Taurus': ('Capricorn', 'Saturn'),
    'Gemini': ('Sagittarius', 'Jupiter'), 'Cancer': ('Taurus', 'Venus'),
    'Leo': ('Aries', 'Mars'), 'Virgo': ('Pisces', 'Jupiter'),
    'Libra': ('Leo', 'Sun'), 'Scorpio': ('Cancer', 'Moon'),
    'Sagittarius': ('Gemini', 'Mercury'), 'Capricorn': ('Scorpio', 'Mars'),
    'Aquarius': ('Libra', 'Venus'), 'Pisces': ('Virgo', 'Mercury'),
}


# ─────────────────────────────────────────────────────────────
#  Functional role of planets for a given lagna
# ─────────────────────────────────────────────────────────────
def get_functional_role(planet: str, asc_sign: str) -> dict:
    """
    Determine which houses a planet rules for the given ascendant,
    and whether it acts as a functional benefic or malefic.
    """
    asc_idx = SIGNS.index(asc_sign)
    ruled_houses = []
    for i, sign in enumerate(SIGNS):
        if SIGN_LORDS[sign] == planet:
            house_num = (i - asc_idx) % 12 + 1
            ruled_houses.append(house_num)

    if not ruled_houses:
        return {'houses': [], 'quality': 'Karmic', 'label': 'Karmic influence only', 'notes': ''}

    trikona = {1, 5, 9}
    kendra = {1, 4, 7, 10}
    dusthana = {3, 6, 8, 12}

    trikona_count = sum(1 for h in ruled_houses if h in trikona)
    kendra_count  = sum(1 for h in ruled_houses if h in kendra)
    dusthana_count = sum(1 for h in ruled_houses if h in dusthana)

    notes = []
    if 1 in ruled_houses:
        notes.append('Lagnesh — chart ruler, very powerful')
    for h in ruled_houses:
        if h in {5, 9}:
            notes.append(f'Trikona lord (H{h}) — bestows fortune and merit')
    if 8 in ruled_houses and 1 not in ruled_houses:
        notes.append('8th lord — brings obstacles and transformations')
    if 6 in ruled_houses:
        notes.append('6th lord — activates health and conflict themes')
    if 12 in ruled_houses and 1 not in ruled_houses:
        notes.append('12th lord — brings expenditure and foreign themes')
    if 10 in ruled_houses:
        notes.append('Karmesha (10th lord) — career and status signifier')

    if trikona_count > 0 or (kendra_count > 0 and dusthana_count == 0):
        quality, label = 'Auspicious', 'Functional Benefic'
    elif dusthana_count > 1 or (8 in ruled_houses and 1 not in ruled_houses and trikona_count == 0):
        quality, label = 'Inauspicious', 'Functional Malefic'
    else:
        quality, label = 'Mixed', 'Mixed Functional Role'

    return {
        'houses': ruled_houses,
        'quality': quality,
        'label': label,
        'notes': '; '.join(notes),
    }


# ─────────────────────────────────────────────────────────────
#  Antardasa quality assessment
# ─────────────────────────────────────────────────────────────
def get_antardasa_quality(maha_planet: str, antar_planet: str,
                           chart: dict, asc_sign: str) -> dict:
    """
    Assess the quality of the Mahadasa-Antardasa combination.
    Combines: natural friendship, functional role, and placement.
    """
    relationship = get_planet_relationship(maha_planet, antar_planet)
    antar_data = chart.get(antar_planet, {})
    antar_house = antar_data.get('house', 1)
    antar_strength = antar_data.get('strength', 'Neutral')
    antar_role = get_functional_role(antar_planet, asc_sign)
    maha_role  = get_functional_role(maha_planet, asc_sign)

    score = 0
    if relationship == 'Friend':    score += 2
    elif relationship == 'Enemy':   score -= 2

    if antar_role['quality'] == 'Auspicious':   score += 1
    elif antar_role['quality'] == 'Inauspicious': score -= 1

    if antar_strength in ('Exalted', 'Own Sign', 'Moolatrikona'): score += 1
    elif antar_strength == 'Debilitated': score -= 1

    if antar_house in [1, 4, 5, 9, 10]: score += 1
    elif antar_house in [6, 8, 12]: score -= 1

    # Both lords are functional benefics — yoga potential
    both_auspicious = (maha_role['quality'] == 'Auspicious' and
                       antar_role['quality'] == 'Auspicious')
    if both_auspicious: score += 1

    if score >= 4:
        quality = 'Highly Favourable'
        colour  = '#2A6A3A'
    elif score >= 2:
        quality = 'Favourable'
        colour  = '#4A7A5A'
    elif score >= 0:
        quality = 'Mixed'
        colour  = '#7A5A18'
    elif score >= -2:
        quality = 'Challenging'
        colour  = '#8B5030'
    else:
        quality = 'Difficult'
        colour  = '#8B2121'

    rel_text = {
        'Friend': (f'{antar_planet} is a natural ally of {maha_planet} — the two energies work in concert, '
                   f'amplifying the positive themes of this period.'),
        'Enemy':  (f'{antar_planet} is in natural tension with {maha_planet} — this creates an internal '
                   f'friction that requires conscious management and careful decision-making.'),
        'Neutral':(f'{antar_planet} maintains a neutral relationship with {maha_planet} — results '
                   f'depend primarily on the individual strength and placement of the sub-period lord.'),
        'Same':   (f'{antar_planet} sub-period within {maha_planet} Mahadasa intensifies all themes of this '
                   f'planet — a period of concentrated single-planet energy, for better and worse.'),
    }.get(relationship, '')

    house_text = {
        1: f'{antar_planet} in the 1st directly supports personal development, health, and self-expression.',
        2: f'{antar_planet} in the 2nd activates family, accumulated wealth, and the power of speech.',
        3: f'{antar_planet} in the 3rd activates courage, communication, siblings, and short journeys.',
        4: f'{antar_planet} in the 4th activates home, mother, property, vehicles, and inner happiness.',
        5: f'{antar_planet} in the 5th activates intelligence, children, creativity, and romance.',
        6: f'{antar_planet} in the 6th may bring health or conflict themes, but also victory over obstacles.',
        7: f'{antar_planet} in the 7th activates partnership, marriage, travel, and public dealings.',
        8: f'{antar_planet} in the 8th activates transformation, longevity, hidden matters, and the occult.',
        9: f'{antar_planet} in the 9th activates fortune, dharma, father, and spiritual development.',
        10: f'{antar_planet} in the 10th activates career, professional status, and public recognition.',
        11: f'{antar_planet} in the 11th activates income gains, social network, and fulfillment of desires.',
        12: f'{antar_planet} in the 12th activates foreign matters, spiritual retreat, or expenditure.',
    }.get(antar_house, '')

    description = f"{rel_text} {house_text}"
    if both_auspicious:
        description += (f' Both {maha_planet} and {antar_planet} act as functional benefics for your '
                        f'ascendant — a raja yoga-like combination that amplifies auspicious outcomes.')

    return {
        'relationship': relationship,
        'quality': quality,
        'quality_score': score,
        'colour': colour,
        'description': description,
        'antar_house': antar_house,
        'antar_strength': antar_strength,
        'antar_role': antar_role,
        'maha_role': maha_role,
        'both_auspicious': both_auspicious,
    }


# ─────────────────────────────────────────────────────────────
#  Specific life event indicators
# ─────────────────────────────────────────────────────────────
def identify_activated_events(maha_planet: str, antar_planet: str,
                               chart: dict, asc_sign: str) -> list:
    """
    Identifies which life event domains are activated by the current dasa period.
    Returns list of {event, icon, likelihood, reason, house}.
    """
    asc_idx = SIGNS.index(asc_sign)
    active  = {maha_planet, antar_planet}

    def hl(h):
        return SIGN_LORDS[SIGNS[(asc_idx + h - 1) % 12]]

    def ph(p):
        return chart.get(p, {}).get('house', 0)

    def add(event, icon, h, *conditions):
        reasons = [r for r in conditions if r]
        if reasons:
            events.append({'event': event, 'icon': icon, 'house': h,
                           'likelihood': 'Indicated', 'reason': '; '.join(reasons)})

    events = []

    # ── Marriage / Partnership ──
    add('Marriage / Partnership', '💍', 7,
        'Venus is active as Dasa lord' if 'Venus' in active else '',
        f'7th lord ({hl(7)}) is active as Dasa lord' if hl(7) in active else '',
        f'{maha_planet} is placed in the 7th house' if ph(maha_planet) == 7 else '',
        f'{antar_planet} is placed in the 7th house' if ph(antar_planet) == 7 else '',
    )

    # ── Career / Promotion ──
    add('Career / Professional Advancement', '📈', 10,
        'Sun (authority) is active' if 'Sun' in active else '',
        'Saturn (discipline, career) is active' if 'Saturn' in active else '',
        f'10th lord ({hl(10)}) is active' if hl(10) in active else '',
        f'{maha_planet} is in the 10th house' if ph(maha_planet) == 10 else '',
        f'{antar_planet} is in the 10th house' if ph(antar_planet) == 10 else '',
    )

    # ── Children / Creativity ──
    add('Children / Creativity / Education', '🌱', 5,
        'Jupiter (children, wisdom) is active' if 'Jupiter' in active else '',
        f'5th lord ({hl(5)}) is active' if hl(5) in active else '',
        f'{maha_planet} is in the 5th house' if ph(maha_planet) == 5 else '',
        f'{antar_planet} is in the 5th house' if ph(antar_planet) == 5 else '',
    )

    # ── Property / Home ──
    add('Property / Real Estate / Home', '🏠', 4,
        'Mars (property, land) is active' if 'Mars' in active else '',
        f'4th lord ({hl(4)}) is active' if hl(4) in active else '',
        f'{maha_planet} is in the 4th house' if ph(maha_planet) == 4 else '',
        f'{antar_planet} is in the 4th house' if ph(antar_planet) == 4 else '',
    )

    # ── Financial Gains ──
    add('Financial Gains / Wealth Accumulation', '💰', 11,
        f'2nd lord ({hl(2)}, wealth) is active' if hl(2) in active else '',
        f'11th lord ({hl(11)}, gains) is active' if hl(11) in active else '',
        'Venus (prosperity) is active' if 'Venus' in active else '',
        'Jupiter (abundance) is active' if 'Jupiter' in active else '',
        f'{maha_planet} is placed in House {ph(maha_planet)} (wealth zone)' if ph(maha_planet) in [2, 11] else '',
        f'{antar_planet} is placed in House {ph(antar_planet)} (gains zone)' if ph(antar_planet) in [2, 11] else '',
    )

    # ── Foreign Travel / Higher Learning ──
    add('Foreign Travel / Higher Learning / Relocation', '✈️', 9,
        'Rahu (foreign, technology) is active' if 'Rahu' in active else '',
        f'9th lord ({hl(9)}) is active' if hl(9) in active else '',
        f'12th lord ({hl(12)}) is active' if hl(12) in active else '',
        f'{maha_planet} is placed in House {ph(maha_planet)}' if ph(maha_planet) in [9, 12] else '',
        f'{antar_planet} is placed in House {ph(antar_planet)}' if ph(antar_planet) in [9, 12] else '',
    )

    # ── Health Attention ──
    add('Health / Medical Attention Required', '🏥', 6,
        f'6th lord ({hl(6)}) is active' if hl(6) in active else '',
        f'8th lord ({hl(8)}) is active' if hl(8) in active else '',
        f'{maha_planet} is in House {ph(maha_planet)} (dusthana)' if ph(maha_planet) in [6, 8] else '',
        f'{antar_planet} is in House {ph(antar_planet)} (dusthana)' if ph(antar_planet) in [6, 8] else '',
    )

    # ── Spirituality / Transformation ──
    add('Spiritual Development / Inner Transformation', '🕉️', 12,
        'Ketu (liberation, past life) is active' if 'Ketu' in active else '',
        f'12th lord ({hl(12)}) is active' if hl(12) in active else '',
        f'{maha_planet} is placed in the 12th house' if ph(maha_planet) == 12 else '',
        f'{antar_planet} is placed in the 12th house' if ph(antar_planet) == 12 else '',
    )

    # ── Father / Authority Figures ──
    add('Father / Authority Figures / Government', '👑', 9,
        'Sun (father, authority) is active' if 'Sun' in active else '',
        f'9th lord ({hl(9)}) is active' if hl(9) in active else '',
        f'{maha_planet} is placed in the 9th house' if ph(maha_planet) == 9 else '',
    )

    # Remove duplicates by event name
    seen = set()
    unique = []
    for e in events:
        if e['event'] not in seen:
            seen.add(e['event'])
            unique.append(e)

    return unique


# ─────────────────────────────────────────────────────────────
#  Transit analysis (Gochara)
# ─────────────────────────────────────────────────────────────
def calculate_current_transits(natal_chart: dict, natal_asc_sign: str,
                                query_dt: datetime = None) -> dict:
    """
    Calculate current planetary transits and their effects on the natal chart.
    """
    import swisseph as swe

    if query_dt is None:
        query_dt = datetime.now()

    # Convert to Julian Day
    yr, mo, dy = query_dt.year, query_dt.month, query_dt.day
    hr = query_dt.hour + query_dt.minute / 60.0
    jd = swe.julday(yr, mo, dy, hr)

    swe.set_sid_mode(swe.SIDM_LAHIRI)

    PLANET_IDS = {
        'Sun': swe.SUN, 'Moon': swe.MOON, 'Mars': swe.MARS,
        'Mercury': swe.MERCURY, 'Jupiter': swe.JUPITER, 'Venus': swe.VENUS,
        'Saturn': swe.SATURN, 'Rahu': swe.MEAN_NODE,
    }
    FLAGS = swe.FLG_SIDEREAL | swe.FLG_SPEED

    transits = {}
    for name, pid in PLANET_IDS.items():
        r = swe.calc_ut(jd, pid, FLAGS)
        lon = r[0][0]
        sign_idx = int(lon / 30)
        transits[name] = {
            'longitude': lon, 'sign': SIGNS[sign_idx],
            'sign_index': sign_idx, 'degree': lon % 30,
        }

    ketu_lon = (transits['Rahu']['longitude'] + 180) % 360
    transits['Ketu'] = {
        'longitude': ketu_lon,
        'sign': SIGNS[int(ketu_lon / 30)],
        'sign_index': int(ketu_lon / 30),
        'degree': ketu_lon % 30,
    }

    natal_moon_sign = natal_chart.get('Moon', {}).get('sign', '')
    natal_moon_idx  = SIGNS.index(natal_moon_sign) if natal_moon_sign in SIGNS else 0
    natal_asc_idx   = SIGNS.index(natal_asc_sign)  if natal_asc_sign  in SIGNS else 0

    analysis = []

    # ── Saturn (Sade Sati) ──────────────────────────────────
    sat_idx = transits['Saturn']['sign_index']
    sat_from_moon = (sat_idx - natal_moon_idx) % 12 + 1

    if sat_from_moon in [12, 1, 2]:
        phases = {
            12: ("Sade Sati — Rising Phase (7½-year Saturn cycle beginning)",
                 "Saturn has entered the sign just before your natal Moon, marking the start of the 7½-year Sade Sati. Responsibilities deepen, discipline is called for, and life begins a significant restructuring. Use this time to build solid foundations; avoid impulsive decisions. The seeds planted now determine the harvest of the next decade."),
            1:  ("Sade Sati — Peak Phase (Saturn on Natal Moon)",
                 "Saturn is directly transiting your natal Moon sign — the most intense phase of Sade Sati. This period demands patience and brings karmic lessons through the domains of mind, emotion, and public life. Major life restructuring is underway. Health, mental peace, and long-term commitments are the key focus. This too shall pass — and great strength is built."),
            2:  ("Sade Sati — Setting Phase (Final phase)",
                 "Saturn is in the sign just after your natal Moon — the 'setting phase' of Sade Sati. The heaviest pressures are easing and hard-won lessons are being integrated. Gradual recovery, renewed forward motion, and the beginning of a more stable cycle are indicated. The discipline developed over the past years becomes a permanent asset."),
        }
        title, desc = phases[sat_from_moon]
        analysis.append({
            'planet': 'Saturn', 'type': title,
            'transit_sign': transits['Saturn']['sign'],
            'quality': 'Cautionary', 'description': desc,
        })

    # ── Jupiter (Guruchanda Yoga) ───────────────────────────
    jup_idx = transits['Jupiter']['sign_index']
    jup_from_moon = (jup_idx - natal_moon_idx) % 12 + 1

    if jup_from_moon in [1, 5, 9]:
        analysis.append({
            'planet': 'Jupiter',
            'type': f'Jupiter Trine from Moon — House {jup_from_moon} (Guruchanda Yoga)',
            'transit_sign': transits['Jupiter']['sign'],
            'quality': 'Auspicious',
            'description': (f"Jupiter is transiting the {jup_from_moon}th house from your natal Moon — one of the most auspicious transit positions in Vedic astrology. "
                            "This is a period of expansion, wisdom, improved health, and genuine good fortune. Jupiter's protective influence amplifies all positive dasa themes. "
                            "Opportunities for marriage, children, education, financial growth, and spiritual development are significantly heightened. Act on opportunities now."),
        })
    elif jup_from_moon == 4:
        analysis.append({
            'planet': 'Jupiter',
            'type': f'Jupiter in 4th from Moon — Transitional',
            'transit_sign': transits['Jupiter']['sign'],
            'quality': 'Mixed',
            'description': "Jupiter transiting the 4th house from natal Moon — mixed results. Home and emotional life may undergo expansion or change. Financial matters need care. Not Jupiter's strongest position but still protective and generally benevolent.",
        })

    # ── Rahu on natal Moon axis ─────────────────────────────
    rahu_idx = transits['Rahu']['sign_index']
    rahu_from_moon = (rahu_idx - natal_moon_idx) % 12 + 1
    if rahu_from_moon in [1, 7]:
        analysis.append({
            'planet': 'Rahu',
            'type': 'Rahu Transiting Natal Moon Axis',
            'transit_sign': transits['Rahu']['sign'],
            'quality': 'Transformative',
            'description': ("Rahu is currently transiting through or opposite your natal Moon sign. This is a period of intense mental activity, unconventional changes, and foreign or technological influences on your personal life. "
                            "A significant shift in your emotional landscape and life direction is actively underway. Be mindful of impulsive decisions and information from unreliable sources."),
        })

    # ── Key transit of Jupiter over natal planets ───────────
    for nat_planet in ['Sun', 'Moon', 'Jupiter', 'Venus', 'Ascendant']:
        if nat_planet not in natal_chart:
            continue
        nat_lon = natal_chart[nat_planet]['longitude']
        nat_sign_idx = int(nat_lon / 30)
        if transits['Jupiter']['sign_index'] == nat_sign_idx:
            analysis.append({
                'planet': 'Jupiter',
                'type': f'Jupiter Transiting Natal {nat_planet}',
                'transit_sign': transits['Jupiter']['sign'],
                'quality': 'Auspicious',
                'description': (f"Jupiter is currently transiting through the same sign as your natal {nat_planet} ({transits['Jupiter']['sign']}). "
                                f"This amplifies {nat_planet}'s natural significations and brings {nat_planet.lower()}-related opportunities and blessings. "
                                "A generally fortunate influence that supports growth in this area of life."),
            })
            break  # One Jupiter transit is enough

    # ── Saturn aspecting natal Moon (if not already in Sade Sati) ──
    if sat_from_moon not in [12, 1, 2]:
        sat_aspects_on_moon = [
            ((sat_idx + 2) % 12, '3rd'),
            ((sat_idx + 6) % 12, '7th'),
            ((sat_idx + 9) % 12, '10th'),
        ]
        for asp_idx, asp_name in sat_aspects_on_moon:
            if asp_idx == natal_moon_idx:
                analysis.append({
                    'planet': 'Saturn',
                    'type': f'Saturn {asp_name} Aspect on Natal Moon',
                    'transit_sign': transits['Saturn']['sign'],
                    'quality': 'Cautionary',
                    'description': (f"Saturn is casting its {asp_name} aspect onto your natal Moon from {transits['Saturn']['sign']}. "
                                    "This brings increased responsibilities, mental discipline requirements, and a need for patient, methodical action. "
                                    "Emotional fluctuations are common; grounding practices, regular routine, and avoiding hasty emotional decisions are beneficial."),
                })
                break

    # Return only the most relevant (up to 4)
    return {
        'current_positions': transits,
        'analysis': analysis[:4],
        'query_date': query_dt,
    }


# ─────────────────────────────────────────────────────────────
#  Yoga detection
# ─────────────────────────────────────────────────────────────
def detect_yogas(chart: dict, asc_sign: str) -> list:
    yogas = []
    asc_sign_idx = SIGNS.index(asc_sign)

    def house_of(planet):
        return chart.get(planet, {}).get('house')

    def sign_of(planet):
        return chart.get(planet, {}).get('sign')

    def is_in_same_house(p1, p2):
        h1, h2 = house_of(p1), house_of(p2)
        return h1 is not None and h1 == h2

    def is_in_kendra(planet):
        return house_of(planet) in [1, 4, 7, 10]

    def aspects_house(planet, target_house):
        h = house_of(planet)
        if h is None:
            return False
        if (h - 1 + 6) % 12 + 1 == target_house:
            return True
        if planet == 'Mars' and (h - 1 + 3) % 12 + 1 == target_house:
            return True
        if planet == 'Mars' and (h - 1 + 7) % 12 + 1 == target_house:
            return True
        if planet == 'Jupiter' and (h - 1 + 4) % 12 + 1 == target_house:
            return True
        if planet == 'Jupiter' and (h - 1 + 8) % 12 + 1 == target_house:
            return True
        if planet == 'Saturn' and (h - 1 + 2) % 12 + 1 == target_house:
            return True
        if planet == 'Saturn' and (h - 1 + 9) % 12 + 1 == target_house:
            return True
        return False

    # Gajakesari
    if 'Jupiter' in chart and 'Moon' in chart:
        moon_house, jup_house = house_of('Moon'), house_of('Jupiter')
        if moon_house and jup_house:
            diff = abs(jup_house - moon_house)
            if diff in [0, 3, 6, 9]:
                yogas.append({
                    'name': 'Gajakesari Yoga',
                    'planets': ['Jupiter', 'Moon'],
                    'description': 'Jupiter is in a quadrant (kendra) from the Moon.',
                    'effect': ('Bestows intelligence, fame, prosperity and a distinguished life. '
                               'The native commands respect and is known for wisdom and leadership.'),
                    'strength': 'Powerful' if is_in_kendra('Jupiter') else 'Moderate',
                })

    # Budha-Aditya
    if is_in_same_house('Sun', 'Mercury'):
        yogas.append({
            'name': 'Budha-Aditya Yoga', 'planets': ['Sun', 'Mercury'],
            'description': 'Sun and Mercury are conjunct.',
            'effect': ('Sharpens intellect, communication skills, and analytical ability. '
                       'Favours writing, teaching, administration and intellectual pursuits.'),
            'strength': 'Moderate',
        })

    # Chandra-Mangala
    if is_in_same_house('Moon', 'Mars'):
        yogas.append({
            'name': 'Chandra-Mangala Yoga', 'planets': ['Moon', 'Mars'],
            'description': 'Moon and Mars are conjunct.',
            'effect': ('Gives financial gains through bold action, real estate, and maternal connections. '
                       'The native is courageous but may be impulsive in emotional matters.'),
            'strength': 'Moderate',
        })

    # Dharma-Karmadhipati
    ninth_lord  = SIGN_LORDS[get_house_sign(asc_sign_idx, 9)]
    tenth_lord  = SIGN_LORDS[get_house_sign(asc_sign_idx, 10)]
    if ninth_lord in chart and tenth_lord in chart and ninth_lord != tenth_lord:
        if is_in_same_house(ninth_lord, tenth_lord) or aspects_house(ninth_lord, house_of(tenth_lord)):
            yogas.append({
                'name': 'Dharma-Karmadhipati Yoga',
                'planets': [ninth_lord, tenth_lord],
                'description': f'The 9th lord ({ninth_lord}) and 10th lord ({tenth_lord}) are in association.',
                'effect': ('One of the highest Rajyogas. Brings power, fame, career success and spiritual fulfilment. '
                           'The native rises to positions of authority and command.'),
                'strength': 'Very Powerful',
            })

    # Pancha Mahapurusha
    MAHAPURUSHA = {
        'Mars':    ('Ruchaka Yoga',  ['Aries', 'Scorpio', 'Capricorn'], 'Warrior spirit, leadership, physical strength and authority.'),
        'Mercury': ('Bhadra Yoga',   ['Gemini', 'Virgo'],               'Sharp intellect, eloquence, business acumen and longevity.'),
        'Jupiter': ('Hamsa Yoga',    ['Cancer', 'Sagittarius', 'Pisces'],'Wisdom, piety, prosperity, good character and spiritual inclination.'),
        'Venus':   ('Malavya Yoga',  ['Taurus', 'Libra', 'Pisces'],     'Beauty, artistic talent, luxury, romantic success and charisma.'),
        'Saturn':  ('Sasa Yoga',     ['Capricorn', 'Aquarius', 'Libra'],'Discipline, endurance, authority over masses, strategic mind.'),
    }
    for planet, (yoga_name, exalt_own_signs, effect) in MAHAPURUSHA.items():
        if planet in chart:
            p_sign, p_house = sign_of(planet), house_of(planet)
            if p_sign in exalt_own_signs and p_house in [1, 4, 7, 10]:
                yogas.append({
                    'name': yoga_name, 'planets': [planet],
                    'description': f'{planet} is in {p_sign} in house {p_house} (own/exaltation sign in a kendra).',
                    'effect': effect, 'strength': 'Powerful',
                })

    # Vipareeta Rajyoga
    dusthana_lords = [
        SIGN_LORDS[get_house_sign(asc_sign_idx, 6)],
        SIGN_LORDS[get_house_sign(asc_sign_idx, 8)],
        SIGN_LORDS[get_house_sign(asc_sign_idx, 12)],
    ]
    for dl in dusthana_lords:
        if dl in chart and house_of(dl) in [6, 8, 12]:
            yogas.append({
                'name': 'Vipareeta Rajyoga', 'planets': [dl],
                'description': f'Lord of a dusthana ({dl}) is placed in another dusthana.',
                'effect': ('Unexpected rise after setbacks. The native overcomes adversity and gains through apparent losses. '
                           'Success comes in an unusual or unexpected way.'),
                'strength': 'Moderate',
            })
            break

    # Neecha Bhanga Rajyoga
    for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
        if planet in chart and chart[planet]['strength'] == 'Debilitated':
            deb_sign  = DEBILITATION[planet]
            deb_lord  = SIGN_LORDS[deb_sign]
            if deb_lord in chart and (is_in_kendra(deb_lord) or
               (chart['Moon']['house'] and is_in_kendra('Moon') and
                ((chart[deb_lord]['house'] - chart['Moon']['house']) % 12) in [0, 3, 6, 9])):
                yogas.append({
                    'name': f'Neecha Bhanga Rajyoga ({planet})',
                    'planets': [planet, deb_lord],
                    'description': f'{planet} is debilitated in {deb_sign} but its dispositor {deb_lord} is well-placed.',
                    'effect': ('Cancellation of debility transforms weakness into strength. '
                               'The native rises above humble beginnings and gains recognition through perseverance.'),
                    'strength': 'Moderate',
                })

    # Kemadruma
    moon_house = house_of('Moon')
    if moon_house:
        adj_houses = [(moon_house - 2) % 12 + 1, moon_house % 12 + 1]
        planets_in_adj = [p for p in ['Sun','Mars','Mercury','Jupiter','Venus','Saturn']
                          if p in chart and house_of(p) in adj_houses]
        if not planets_in_adj and 'Jupiter' not in [
            p for p, d in chart.items() if d.get('house') == moon_house
        ]:
            yogas.append({
                'name': 'Kemadruma Yoga', 'planets': ['Moon'],
                'description': 'No planets in adjacent houses to Moon, and no Jupiter conjunct.',
                'effect': ('Can bring loneliness, lack of support, struggles with mental peace and social standing. '
                           'However strong dasa lords can mitigate this effect considerably.'),
                'strength': 'Challenging',
            })

    # Lagnesh in Kendra / Trikona
    lagna_lord = SIGN_LORDS[asc_sign]
    if lagna_lord in chart:
        lagna_lord_house = house_of(lagna_lord)
        if lagna_lord_house in [1, 4, 7, 10]:
            yogas.append({
                'name': 'Lagnesh in Kendra', 'planets': [lagna_lord],
                'description': f'Lagna lord {lagna_lord} is placed in house {lagna_lord_house} (a kendra).',
                'effect': 'Strengthens the overall chart. The native is self-reliant and achieves goals through effort.',
                'strength': 'Supportive',
            })
        elif lagna_lord_house in [5, 9]:
            yogas.append({
                'name': 'Lagnesh in Trikona', 'planets': [lagna_lord],
                'description': f'Lagna lord {lagna_lord} is placed in house {lagna_lord_house} (a trikona).',
                'effect': 'Brings good fortune, past-life merits bear fruit. Intelligence and dharmic inclination are blessed.',
                'strength': 'Supportive',
            })

    return yogas


# ─────────────────────────────────────────────────────────────
#  Dasa-based predictions (original text, kept for general themes)
# ─────────────────────────────────────────────────────────────
DASA_PREDICTIONS = {
    'Sun':     {'general': 'The Sun Mahadasa brings focus on career, authority, ego development, and leadership. Government connections, recognition, and positions of power are highlighted throughout.',
                'favorable': "Rise in status, father's blessings, government favour, improved health, confidence and clarity of purpose.",
                'challenges': 'Overconfidence, conflicts with authority figures, eye trouble, heart health concerns, father-related events.',
                'areas': 'Career, government, politics, health (heart/eyes), father, authority'},
    'Moon':    {'general': 'The Moon Mahadasa governs emotions, public life, and the mind. Fluctuations are common; travel, changes in residence, and emotional events mark this period.',
                'favorable': "Maternal blessings, public popularity, emotional fulfillment, prosperity, artistic and nurturing pursuits.",
                'challenges': 'Mental restlessness, health issues especially digestive or fluid-related, mother\'s health.',
                'areas': 'Mind, mother, home, travel, public life, emotional relationships'},
    'Mars':    {'general': 'The Mars Mahadasa is energetic and action-oriented. Property matters, siblings, courage, and physical activities come sharply to the fore.',
                'favorable': 'Property acquisition, physical achievements, victory over enemies, bold career moves.',
                'challenges': 'Accidents, surgery, conflicts, temperamental issues, blood-related ailments.',
                'areas': 'Property, siblings, courage, competition, surgery, sports'},
    'Rahu':    {'general': 'The Rahu Mahadasa is transformative and often brings unconventional experiences. Foreign connections, material ambitions, and sudden changes characterize this period.',
                'favorable': 'Material gains, foreign connections, technological pursuits, breaking conventional boundaries.',
                'challenges': 'Deception, confusion, illusions, health issues, unstable relationships.',
                'areas': 'Foreign matters, technology, unconventional paths, material desires'},
    'Jupiter': {'general': 'The Jupiter Mahadasa is traditionally the most auspicious. Expansion, wisdom, children, and spiritual growth are highlighted.',
                'favorable': 'Financial expansion, children, wisdom, spiritual growth, higher education, legal success, marriage.',
                'challenges': 'Over-expansion, weight gain, liver issues, financial overextension, complacency.',
                'areas': 'Wealth, children, wisdom, religion, law, teachers, higher education'},
    'Saturn':  {'general': 'The Saturn Mahadasa demands discipline and karmic reckoning. Hard work, perseverance, and facing responsibilities define this long period.',
                'favorable': 'Career stability through hard work, land/property, long-term gains, spiritual growth through discipline.',
                'challenges': 'Delays, heavy responsibilities, health issues (bones, teeth), isolation.',
                'areas': 'Career, discipline, karma, real estate, chronic health, elderly relatives'},
    'Mercury': {'general': 'The Mercury Mahadasa sharpens the intellect and enhances communication. Business, education, travel, and analytical pursuits are favoured.',
                'favorable': 'Business success, educational achievements, writing, communication skills, trade profits.',
                'challenges': 'Nervousness, indecision, skin issues, digestive problems, over-intellectualising.',
                'areas': 'Business, communication, education, travel, writing, trade'},
    'Ketu':    {'general': 'The Ketu Mahadasa brings spiritual introspection and detachment. Past-life themes surface; material life may feel uncertain but inner wisdom grows.',
                'favorable': 'Spiritual advancement, occult knowledge, liberation from past patterns, psychic development.',
                'challenges': 'Confusion, unexpected losses, health issues, social withdrawal, accidents.',
                'areas': 'Spirituality, occult, detachment, past karma, psychic matters'},
    'Venus':   {'general': 'The Venus Mahadasa is the longest and most pleasure-oriented. Love, beauty, arts, relationships, and material comforts are emphasized throughout.',
                'favorable': 'Marriage, romantic fulfillment, artistic success, financial gains, luxury, creative expression.',
                'challenges': 'Over-indulgence, relationship complications, reproductive health, excessive desires.',
                'areas': 'Marriage, arts, beauty, luxury, relationships, creative pursuits'},
}


def get_dasa_prediction(maha_planet: str, antar_planet: str, chart: dict, asc_sign: str) -> dict:
    """Generate a comprehensive, chart-specific prediction for the current dasa period."""
    maha_info = DASA_PREDICTIONS.get(maha_planet, {})

    maha_data   = chart.get(maha_planet, {})
    antar_data  = chart.get(antar_planet, {})
    maha_house  = maha_data.get('house', '?')
    antar_house = antar_data.get('house', '?')
    maha_sign   = maha_data.get('sign', '?')
    antar_sign  = antar_data.get('sign', '?')
    maha_strength  = maha_data.get('strength', 'Neutral')
    antar_strength = antar_data.get('strength', 'Neutral')

    # House-specific result for mahadasa lord
    house_result_tuple = None
    if isinstance(maha_house, int):
        house_result_tuple = PLANET_IN_HOUSE_DASA.get(maha_planet, {}).get(maha_house)

    # House modifier (fallback)
    house_modifier = ''
    if isinstance(maha_house, int):
        h_title, h_desc = HOUSE_SIGNIFICATIONS.get(maha_house, ('', ''))
        house_modifier = f"{maha_planet} in house {maha_house} ({h_title}) focuses this dasa on {h_desc.lower()}."

    # Strength note
    strength_note = ''
    if maha_strength == 'Exalted':
        strength_note = f"✨ {maha_planet} is EXALTED in {maha_sign} — this significantly amplifies all positive results of this dasa."
    elif maha_strength == 'Debilitated':
        strength_note = f"⚠️ {maha_planet} is DEBILITATED in {maha_sign} — challenges may be more prominent; look for Neecha Bhanga cancellation."
    elif maha_strength == 'Own Sign':
        strength_note = f"🌟 {maha_planet} is in its OWN SIGN {maha_sign} — strong and steady results throughout this period."
    elif maha_strength == 'Moolatrikona':
        strength_note = f"⭐ {maha_planet} is in MOOLATRIKONA in {maha_sign} — excellent results, especially in the first half of the dasa."

    # Antardasa quality
    antar_quality = get_antardasa_quality(maha_planet, antar_planet, chart, asc_sign)

    # Functional roles
    maha_role  = get_functional_role(maha_planet, asc_sign)
    antar_role = get_functional_role(antar_planet, asc_sign)

    # Activated life events
    activated_events = identify_activated_events(maha_planet, antar_planet, chart, asc_sign)

    return {
        'maha_planet':    maha_planet,
        'antar_planet':   antar_planet,
        'general':        maha_info.get('general', ''),
        'favorable':      maha_info.get('favorable', ''),
        'challenges':     maha_info.get('challenges', ''),
        'areas':          maha_info.get('areas', ''),
        'house_modifier': house_modifier,
        'house_result':   house_result_tuple,
        'strength_note':  strength_note,
        'maha_house':     maha_house,
        'maha_sign':      maha_sign,
        'antar_house':    antar_house,
        'antar_sign':     antar_sign,
        'maha_strength':  maha_strength,
        'antar_strength': antar_strength,
        'antar_quality':  antar_quality,
        'maha_role':      maha_role,
        'antar_role':     antar_role,
        'activated_events': activated_events,
    }


# ─────────────────────────────────────────────────────────────
#  Lagna analysis
# ─────────────────────────────────────────────────────────────
LAGNA_DESCRIPTIONS = {
    'Aries':       ('♈ Aries Lagna (Mesha)', 'Mars', 'Fire', 'Movable',
                    'You are born with an Aries ascendant ruled by Mars. You are naturally energetic, pioneering and courageous. '
                    'You approach life with initiative and enthusiasm, often taking the lead. '
                    'Physical vitality is strong, but you must guard against impulsiveness. '
                    'Your sharp instincts and competitive spirit drive you to accomplish much.'),
    'Taurus':      ('♉ Taurus Lagna (Vrishabha)', 'Venus', 'Earth', 'Fixed',
                    'You are born with a Taurus ascendant ruled by Venus. You are stable, patient and sensual. '
                    'You value beauty, comfort and material security. '
                    'Your persistence and determination allow you to build lasting foundations. '
                    'Guard against stubbornness and over-attachment to possessions.'),
    'Gemini':      ('♊ Gemini Lagna (Mithuna)', 'Mercury', 'Air', 'Dual',
                    'You are born with a Gemini ascendant ruled by Mercury. You are witty, communicative and versatile. '
                    'Your mind is quick and curious, always seeking new information. '
                    'You excel in communication, trade, and intellectual pursuits. '
                    'Guard against restlessness and superficiality.'),
    'Cancer':      ('♋ Cancer Lagna (Karka)', 'Moon', 'Water', 'Movable',
                    'You are born with a Cancer ascendant ruled by the Moon. You are sensitive, nurturing and intuitive. '
                    'Your emotional intelligence and empathy are profound gifts. '
                    'Home, family and security are central to your happiness. '
                    'Mars is your yogakaraka, linking courage with status and success.'),
    'Leo':         ('♌ Leo Lagna (Simha)', 'Sun', 'Fire', 'Fixed',
                    'You are born with a Leo ascendant ruled by the Sun. You are dignified, generous and naturally commanding. '
                    'Leadership comes naturally to you; you shine in positions of authority. '
                    'Your vitality and creative self-expression are your greatest assets. '
                    'Guard against pride and the need for constant recognition.'),
    'Virgo':       ('♍ Virgo Lagna (Kanya)', 'Mercury', 'Earth', 'Dual',
                    'You are born with a Virgo ascendant ruled by Mercury. You are analytical, detail-oriented and service-minded. '
                    'Your discriminating intellect makes you excellent at problem-solving. '
                    'You thrive in work requiring precision and careful analysis. '
                    'Guard against over-criticism of self and others.'),
    'Libra':       ('♎ Libra Lagna (Tula)', 'Venus', 'Air', 'Movable',
                    'You are born with a Libra ascendant ruled by Venus. You are diplomatic, artistic and relationship-oriented. '
                    'You seek balance, fairness and harmony in all areas of life. '
                    'Saturn is your yogakaraka, linking discipline with fortune and success. '
                    'Guard against indecision and people-pleasing.'),
    'Scorpio':     ('♏ Scorpio Lagna (Vrishchika)', 'Mars', 'Water', 'Fixed',
                    'You are born with a Scorpio ascendant ruled by Mars. You are intense, penetrating and transformative. '
                    'You have natural research abilities and uncover hidden truths. '
                    'Your depth of emotion and determination are formidable. '
                    'Guard against jealousy and secretiveness.'),
    'Sagittarius': ('♐ Sagittarius Lagna (Dhanus)', 'Jupiter', 'Fire', 'Dual',
                    'You are born with a Sagittarius ascendant ruled by Jupiter. You are philosophical, optimistic and freedom-loving. '
                    'Higher wisdom, travel, and spiritual exploration call to you. '
                    'You are honest, generous and have a natural gift for teaching. '
                    'Guard against exaggeration and over-optimism.'),
    'Capricorn':   ('♑ Capricorn Lagna (Makara)', 'Saturn', 'Earth', 'Movable',
                    'You are born with a Capricorn ascendant ruled by Saturn. You are disciplined, ambitious and practical. '
                    'You build success slowly but solidly, through perseverance. '
                    'Venus is your yogakaraka, connecting beauty and relationships with career and fortune. '
                    'Guard against cold detachment and excessive materiality.'),
    'Aquarius':    ('♒ Aquarius Lagna (Kumbha)', 'Saturn', 'Air', 'Fixed',
                    'You are born with an Aquarius ascendant ruled by Saturn. You are humanitarian, innovative and independent. '
                    'You see systems and patterns others miss, making you visionary. '
                    'You work best for social causes and collective benefit. '
                    'Guard against detachment from personal relationships.'),
    'Pisces':      ('♓ Pisces Lagna (Meena)', 'Jupiter', 'Water', 'Dual',
                    'You are born with a Pisces ascendant ruled by Jupiter. You are compassionate, intuitive and spiritually inclined. '
                    'Your imagination and empathy are exceptional gifts. '
                    'The boundary between the material and spiritual worlds is thin for you. '
                    'Guard against escapism and over-idealism.'),
}


def get_lagna_analysis(asc_sign: str, chart: dict) -> dict:
    title, lord, element, nature, desc = LAGNA_DESCRIPTIONS.get(
        asc_sign, (asc_sign, '?', '?', '?', ''))
    lagna_lord = SIGN_LORDS[asc_sign]
    ll_data    = chart.get(lagna_lord, {})
    return {
        'title': title, 'sign': asc_sign, 'lord': lord,
        'element': element, 'nature': nature, 'description': desc,
        'lagna_lord_house': ll_data.get('house', '?'),
        'lagna_lord_sign': ll_data.get('sign', '?'),
        'lagna_lord_strength': ll_data.get('strength', '?'),
        'yogakarakas': get_yogakaraka(asc_sign),
        'badhak_sign': BADHAK_SIGNS.get(asc_sign, ('?', '?'))[0],
        'badhak_lord': BADHAK_SIGNS.get(asc_sign, ('?', '?'))[1],
    }


# ─────────────────────────────────────────────────────────────
#  House-by-house analysis
# ─────────────────────────────────────────────────────────────
def analyse_houses(chart: dict, asc_sign: str) -> list:
    asc_idx = SIGNS.index(asc_sign)
    results = []
    for house_num in range(1, 13):
        house_sign  = get_house_sign(asc_idx, house_num)
        house_lord  = SIGN_LORDS[house_sign]
        h_title, h_desc = HOUSE_SIGNIFICATIONS[house_num]
        occupants   = [p for p, d in chart.items()
                       if d.get('house') == house_num and p != 'Ascendant']
        lord_data   = chart.get(house_lord, {})
        lord_house  = lord_data.get('house', '?')
        lord_sign   = lord_data.get('sign', '?')
        lord_strength = lord_data.get('strength', 'Neutral')

        strength = 'Neutral'
        if occupants:
            bc = sum(1 for p in occupants if p in NATURAL_BENEFICS)
            mc = sum(1 for p in occupants if p in NATURAL_MALEFICS)
            if bc > mc:
                strength = 'Strengthened'
            elif mc > bc:
                strength = 'Strengthened' if house_num in [3, 6, 11] else 'Afflicted'
        if lord_strength in ['Exalted', 'Own Sign', 'Moolatrikona']:
            strength = 'Strong'
        elif lord_strength == 'Debilitated' and strength != 'Afflicted':
            strength = 'Weakened'

        results.append({
            'house': house_num, 'sign': house_sign, 'lord': house_lord,
            'lord_house': lord_house, 'lord_sign': lord_sign,
            'lord_strength': lord_strength, 'occupants': occupants,
            'title': h_title, 'description': h_desc, 'strength': strength,
        })
    return results


# ─────────────────────────────────────────────────────────────
#  Life summary
# ─────────────────────────────────────────────────────────────
def generate_life_summary(chart: dict, asc_sign: str, yogas: list, current_dasa: dict) -> str:
    lagna_lord  = SIGN_LORDS[asc_sign]
    ll_strength = chart.get(lagna_lord, {}).get('strength', 'Neutral')
    ll_house    = chart.get(lagna_lord, {}).get('house', '?')
    yoga_names  = [y['name'] for y in yogas if y['strength'] in ['Powerful', 'Very Powerful']]
    current_planet = current_dasa.get('planet', '?') if current_dasa else '?'

    summary = (
        f"Your birth chart has {asc_sign} rising, making {lagna_lord} your chart ruler. "
        f"Your lagna lord {lagna_lord} is {ll_strength.lower()} and placed in house {ll_house}, "
        f"shaping your personality and life path accordingly. "
    )
    if yoga_names:
        summary += f"Your chart carries {', '.join(yoga_names)} — powerful combinations that can bring distinction. "
    if current_planet != '?':
        summary += (
            f"You are currently in the {current_planet} Mahadasa. "
            f"{DASA_PREDICTIONS.get(current_planet, {}).get('general', '')} "
        )
    return summary


# ─────────────────────────────────────────────────────────────
#  Saham (Arabic Parts / Sensitive Points) Engine
# ─────────────────────────────────────────────────────────────
SAHAM_DEFINITIONS = [
    ('Punya',    'Fortune',        ('Moon','Sun','Asc'),       ('Sun','Moon','Asc'),        [1, 5, 9],
     'Overall fortune, happiness, and accumulated merit from past lives. Shows where blessings flow most naturally.'),
    ('Vidya',    'Education',      ('Sun','Moon','Asc'),       ('Moon','Sun','Asc'),         [4, 5],
     'Formal education, learning ability, and intellectual development.'),
    ('Vivaha',   'Marriage',       ('Venus','Saturn','Asc'),   ('Saturn','Venus','Asc'),    [7],
     'Timing and nature of marriage or committed partnerships.'),
    ('Putra',    'Children',       ('Jupiter','Moon','Asc'),   ('Moon','Jupiter','Asc'),    [5],
     'Progeny, children, and creative self-expression. Shows fertility and the relationship with children.'),
    ('Karma',    'Career & Work',  ('Mars','Mercury','Asc'),   ('Mercury','Mars','Asc'),    [10],
     'Profession, career direction, and the nature of your life\'s work.'),
    ('Artha',    'Wealth',         ('2nd House','2nd Lord','Asc'), ('2nd Lord','2nd House','Asc'), [2, 11],
     'Accumulated wealth, financial resources, and material prosperity.'),
    ('Pitru',    'Father',         ('Saturn','Sun','Asc'),     ('Sun','Saturn','Asc'),      [9],
     'Father, authority figures, and paternal lineage.'),
    ('Matru',    'Mother',         ('Moon','Venus','Asc'),     ('Venus','Moon','Asc'),      [4],
     'Mother, nurturing, emotional roots, and domestic happiness.'),
    ('Mrityu',   'Longevity',      ('8th House','Moon','Asc'), ('8th House','Moon','Asc'), [8],
     'Longevity, major life transformations, and the nature of endings.'),
    ('Bandhu',   'Relatives',      ('Mercury','Moon','Asc'),   ('Moon','Mercury','Asc'),    [4, 11],
     'Extended family, cousins, and social network.'),
    ('Bhratru',  'Siblings',       ('Jupiter','Saturn','Asc'), ('Jupiter','Saturn','Asc'), [3],
     'Siblings, close companions, and short journeys.'),
    ('Paradesa', 'Foreign Lands',  ('9th House','9th Lord','Asc'),('9th Lord','9th House','Asc'), [9, 12],
     'Foreign residence, travel abroad, and life in distant places.'),
]

SAHAM_WHAT_IS = (
    "A Saham (also called an Arabic Part) is a sensitive mathematical point in the birth chart "
    "calculated from three positions — typically two planets and the Ascendant. "
    "Each Saham focuses on one specific life theme: marriage, children, career, wealth, etc.\n\n"
    "Unlike a house (which covers many topics), a Saham is a laser-focused indicator. "
    "The sign it falls in, its lord, and any planets conjunct or aspecting it describe the "
    "nature and timing of that specific area of life.\n\n"
    "From Sanjay Rath: \"Planets/signs conjoining the Saham or its Lord shall indicate the event "
    "signified by the Saham. Planets/signs having unobstructed Argala shall support the event "
    "while planets/signs obstructing the Argala shall hinder it.\""
)


def _saham_calc(lon_a, lon_b, lon_c):
    return (lon_a - lon_b + lon_c) % 360


def _get_lon(key, chart, asc_sign_idx):
    if key == 'Asc':
        return chart['Ascendant']['longitude']
    if key == '2nd House':
        return (asc_sign_idx + 1) % 12 * 30.0
    if key == '2nd Lord':
        lord_2 = SIGN_LORDS[SIGNS[(asc_sign_idx + 1) % 12]]
        return chart.get(lord_2, {}).get('longitude', 0.0)
    if key == '8th House':
        return (asc_sign_idx + 7) % 12 * 30.0
    if key == '9th House':
        return (asc_sign_idx + 8) % 12 * 30.0
    if key == '9th Lord':
        lord_9 = SIGN_LORDS[SIGNS[(asc_sign_idx + 8) % 12]]
        return chart.get(lord_9, {}).get('longitude', 0.0)
    return chart.get(key, {}).get('longitude', 0.0)


def calculate_sahams(chart: dict, asc_sign: str, is_day: bool) -> list:
    asc_sign_idx = SIGNS.index(asc_sign)
    results = []

    for (name, meaning, day_f, night_f, rel_houses, description) in SAHAM_DEFINITIONS:
        formula = day_f if is_day else night_f
        a, b, c = formula
        lon_a = _get_lon(a, chart, asc_sign_idx)
        lon_b = _get_lon(b, chart, asc_sign_idx)
        lon_c = _get_lon(c, chart, asc_sign_idx)

        saham_lon = _saham_calc(lon_a, lon_b, lon_c)
        sign_idx  = int(saham_lon / 30)
        sign      = SIGNS[sign_idx]
        degree    = saham_lon % 30
        house     = (sign_idx - asc_sign_idx) % 12 + 1
        lord      = SIGN_LORDS[sign]

        # Conjunct (within 8°) and same-sign planets
        conjunct  = []
        same_sign = []
        for pname, pdata in chart.items():
            if pname == 'Ascendant':
                continue
            diff = abs(pdata['longitude'] - saham_lon)
            if diff > 180:
                diff = 360 - diff
            if diff <= 8:
                conjunct.append(pname)
            elif pdata['sign'] == sign:
                same_sign.append(pname)

        lord_data     = chart.get(lord, {})
        lord_house    = lord_data.get('house', '?')
        lord_sign     = lord_data.get('sign', '?')
        lord_strength = lord_data.get('strength', 'Neutral')

        # ── Improved scoring (beyond just lord dignity) ────
        score = 0
        # Lord dignity
        if lord_strength == 'Exalted':                           score += 3
        elif lord_strength in ('Own Sign', 'Moolatrikona'):      score += 2
        elif lord_strength == 'Debilitated':                     score -= 2

        # Lord's house placement
        if isinstance(lord_house, int):
            if lord_house in [1, 4, 5, 9, 10]:                  score += 1
            elif lord_house in [6, 8, 12]:                       score -= 1

        # Saham in its natural/related house
        if house in rel_houses:                                  score += 1

        # Benefic/malefic influence
        all_influences = conjunct + same_sign
        benefic_inf = sum(1 for p in all_influences if p in NATURAL_BENEFICS)
        malefic_inf = sum(1 for p in all_influences if p in NATURAL_MALEFICS)
        score += benefic_inf - malefic_inf

        # Lord is yogakaraka for lagna
        yogakarakas = get_yogakaraka(asc_sign)
        if lord in yogakarakas:                                  score += 1

        if score >= 3:    assessment = 'Favourable'
        elif score >= 1:  assessment = 'Promising'
        elif score >= -1: assessment = 'Mixed'
        elif score >= -2: assessment = 'Challenging'
        else:             assessment = 'Difficult'

        interp = _interpret_saham(name, sign, house, lord, lord_house,
                                   conjunct, same_sign, lord_strength,
                                   assessment, description, is_day)
        results.append({
            'name': name, 'meaning': meaning,
            'longitude': saham_lon, 'sign': sign, 'degree': degree,
            'house': house, 'lord': lord,
            'lord_house': lord_house, 'lord_sign': lord_sign,
            'lord_strength': lord_strength,
            'conjunct': conjunct, 'same_sign': same_sign,
            'assessment': assessment, 'score': score,
            'description': description, 'interpretation': interp,
            'related_houses': rel_houses,
            'formula_day': day_f, 'formula_night': night_f, 'is_day': is_day,
        })

    return results


def _interpret_saham(name, sign, house, lord, lord_house,
                      conjunct, same_sign, lord_strength,
                      assessment, base_desc, is_day):
    lines = []
    lines.append(
        f"The {name} Saham falls in {sign} (House {house}). "
        f"{sign} is a {SIGN_NATURE[sign]}, {SIGN_ELEMENT[sign]} sign, "
        f"bringing {_sign_quality(sign)} qualities to this life area."
    )
    if lord_strength == 'Exalted':
        lines.append(
            f"Its lord {lord} is exalted (in House {lord_house}) — an exceptionally strong indicator "
            f"that this area of life is highly favoured and will manifest prominently.")
    elif lord_strength in ('Own Sign', 'Moolatrikona'):
        lines.append(
            f"Its lord {lord} is strong in House {lord_house} ({lord_strength}), "
            f"providing reliable support and clear expression in this life area.")
    elif lord_strength == 'Debilitated':
        lines.append(
            f"Its lord {lord} is debilitated (House {lord_house}) — this area may face delays or "
            f"unconventional outcomes. Look for Neecha Bhanga cancellation factors.")
    else:
        lines.append(
            f"Its lord {lord} is placed in House {lord_house}, from where it influences this Saham's themes.")

    if conjunct:
        bens = [p for p in conjunct if p in NATURAL_BENEFICS]
        mals = [p for p in conjunct if p in NATURAL_MALEFICS]
        if bens:
            lines.append(
                f"{', '.join(bens)} conjoin this Saham — a direct benefic influence "
                f"that elevates the prospects for {name.lower()}.")
        if mals:
            lines.append(
                f"{', '.join(mals)} conjoin this Saham — adding complexity, delay, or "
                f"karmic lessons to this life area before fulfilment arrives.")

    if same_sign:
        lines.append(
            f"Planets in the same sign ({', '.join(same_sign)}) cast their influence "
            f"on this Saham through sign occupancy, shaping how this theme unfolds.")

    assess_map = {
        'Favourable': 'Overall, this Saham is well-supported — the indications for this life area are positive and strong.',
        'Promising':  'This Saham shows more support than resistance. The life area it governs is in a generally favourable condition.',
        'Mixed':      'This Saham shows mixed influences — some support and some resistance. Effort and timing matter considerably.',
        'Challenging':'This Saham faces challenges. The area of life it governs requires patience and sustained perseverance.',
        'Difficult':  'This Saham is under significant stress. This life area carries karmic weight and demands conscious effort.',
    }
    lines.append(assess_map.get(assessment, ''))
    return ' '.join(lines)


def _sign_quality(sign: str) -> str:
    qualities = {
        'Aries': 'bold, initiating', 'Taurus': 'stable, material',
        'Gemini': 'versatile, communicative', 'Cancer': 'nurturing, emotional',
        'Leo': 'radiant, regal', 'Virgo': 'precise, discriminating',
        'Libra': 'balanced, relational', 'Scorpio': 'intense, transformative',
        'Sagittarius': 'expansive, philosophical', 'Capricorn': 'disciplined, ambitious',
        'Aquarius': 'innovative, humanitarian', 'Pisces': 'intuitive, spiritual',
    }
    return qualities.get(sign, 'unique')


def is_day_birth(chart: dict) -> bool:
    """Day birth = Sun is above the horizon (houses 7-12)."""
    sun_house = chart.get('Sun', {}).get('house', 1)
    return sun_house in [7, 8, 9, 10, 11, 12]
