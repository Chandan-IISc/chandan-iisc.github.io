# -*- coding: utf-8 -*-
"""
Taxonomy rules for the GIPA Live Events lecture index.

Every lecture series is matched (in order, first match wins) against RULES to get:
    cat   - Topic area            (top-level filter)
    sub   - Sub-topic             (second-level filter)
    work  - the text / kavya / theme the lecture is about (optional)
    about - persons the lecture is about: kavi, author, saint, scholar (optional)
    tags  - free "theme" tags, e.g. Ramayana, Mahabharata (optional)

Patterns are regular expressions matched against a *squashed* lowercase version of the
title (letters+digits only, no spaces or punctuation), so "Srimad Valmiki Ramayana" and
"Srimadvalmiki Ramayana" both match r"valmiki". Use mode 'w' for word-boundary patterns
that are matched against the spaced lowercase title instead.

To add a new series: add a line to RULES (put specific rules ABOVE general ones), then re-run
`python3 tools/build_index.py`. Anything unmatched is listed in tools/out/unclassified.txt.
"""

C_EPIC = "Epics & Puranas"
C_VED = "Vedanta & Philosophy"
C_STO = "Stotra & Devotion"
C_SAN = "Sanskrit Sahitya"
C_KAN = "Kannada Sahitya"
C_POE = "Poetics, Grammar & Shastra"
C_MUS = "Music"
C_PER = "Dance, Theatre & Performance"
C_AVA = "Avadhana"
C_HIS = "History & Freedom Movement"
C_CUL = "Culture, Dharma & Values"
C_SAI = "Saints & Spiritual Teachers"
C_PEO = "Personalities & Tributes"
C_POL = "Public Affairs, Polity & Economy"
C_SCI = "Science, Health & Wellbeing"
C_WOR = "World & Comparative Literature"
C_EVT = "Books, Events & Felicitations"
C_OTH = "Other Talks"

CATEGORY_ORDER = [C_SAN, C_KAN, C_EPIC, C_VED, C_STO, C_POE, C_MUS, C_PER, C_AVA, C_HIS,
                  C_CUL, C_SAI, C_PEO, C_POL, C_SCI, C_WOR, C_EVT, C_OTH]


def R(pattern, cat, sub, work=None, about=(), tags=(), mode="s", fmt=None):
    return dict(pattern=pattern, cat=cat, sub=sub, work=work, about=tuple(about),
                tags=tuple(tags), mode=mode, fmt=fmt)


# --------------------------------------------------------------------------------------
# Canonical names of people (used in the 'about' facet).  Value = display name.
# --------------------------------------------------------------------------------------
PERSONS = [
    # (regex on squashed title, display name)
    (r"kuvempu", "Kuvempu"),
    (r"bendre", "D. R. Bendre"),
    (r"dvg|gundappa|jnapaka|jeevanadharmayoga|mankuthimma|mankutimma|marulamuniya|marulamuni|"
     r"antahpura|antapura|geetashankula|umarana?osage|ketakivana|sahityashakti|"
     r"baligondunambike|bharatabhoovandanam|srikrishnaparikshanam|shrungaramangalam", "D. V. Gundappa (DVG)"),
    (r"kailasam|tavrekere|polikitti", "T. P. Kailasam"),
    (r"masti|kakanakote", "Masti Venkatesha Iyengar"),
    (r"k\.?s\.?narasimhaswamy|ksnavara|ksnkavya|ksnsandhya|ksnondu|^ksn|kavisn|ksn", "K. S. Narasimhaswamy"),
    (r"gopalakrishnaadiga", "Gopalakrishna Adiga"),
    (r"putina|pu\.?ti\.?na", "Pu. Ti. Narasimhachar"),
    (r"sediyapu", "Sediyapu Krishna Bhat"),
    (r"bhyrappa", "S. L. Bhyrappa"),
    (r"sivaramakarant|shivaramakarant|karantarabettada", "K. Shivarama Karanth"),
    (r"govindapai|rashtrakavigovinda", "Govinda Pai"),
    (r"narasimhacharya", "R. Narasimhacharya"),
    (r"chavasudevaiah", "Cha. Vasudevaiah"),
    (r"belagerekrishna", "Belagere Krishna Sastry"),
    (r"chennappauttangi", "Chennappa Uttangi"),
    (r"srinivasamurthy", "A. N. Murthy Rao / Srinivasamurthy"),
    (r"kumaravyasa", "Kumaravyasa"),
    (r"pampa", "Adikavi Pampa"),
    (r"rannana|ranna", "Ranna"),
    (r"jannana", "Janna"),
    (r"raghavanka", "Raghavanka"),
    (r"nagavarma|nagavermana", "Nagavarma"),
    (r"muddana", "Muddana"),
    (r"naraharikavi|torave", "Naraharikavi (Kumara Valmiki)"),
    (r"jaimini", "Lakshmisha (Jaimini Bharata)"),
    (r"basavanna|basavannanavara", "Basavanna"),
    (r"akkamahadevi", "Akkamahadevi"),
    (r"allamaprabhu", "Allamaprabhu"),
    (r"chennabasavanna|chennabasavnnanavara", "Chennabasavanna"),
    (r"nijagunar?a|nijaguna", "Nijaguna Shivayogi"),
    (r"siddharama", "Siddharama"),
    (r"shishunala|shishunal", "Shishunala Sharif"),
    (r"purandaradasa", "Purandaradasa"),
    (r"kanakadasa|kanakajanaki", "Kanakadasa"),
    (r"vadiraja", "Vadirajaru"),
    (r"sarvajna", "Sarvajna"),
    (r"kalidasa|kalidasan", "Kalidasa"),
    (r"bhasa(?!ntha)|bhasanataka|bhasanataka", "Bhasa"),
    (r"bhavabhuti", "Bhavabhuti"),
    (r"shudraka|shudrakana|sudraka", "Shudraka"),
    (r"vishakadatta", "Vishakhadatta"),
    (r"sriharsha", "Sriharsha"),
    (r"batruhari|bhatruhari|bartruhari|bhartrhari|bhartruhari|vakyapadiya", "Bhartrihari"),
    (r"amaruka", "Amaruka"),
    (r"jayadeva|geetagovinda", "Jayadeva"),
    (r"banabhatta|banabhattana", "Banabhatta"),
    (r"kshemendra", "Kshemendra"),
    (r"abhinavagupta", "Abhinavagupta"),
    (r"anandavardhana", "Anandavardhana"),
    (r"rajashekhara|rajashekarana", "Rajashekhara"),
    (r"bhojarajana|bhojaprabandha", "Bhoja"),
    (r"nageshabhatta", "Nageshabhatta"),
    (r"mallinatha|mallinaatha", "Mallinatha"),
    (r"jagannatha|jagannathana", "Panditaraja Jagannatha"),
    (r"appaiahd?e?e?kshita|appayyadikshita|appaiahdikshita|ayyannadikshita", "Appayya Dikshita"),
    (r"neelakantadikshita|neelakantha", "Neelakantha Dikshita"),
    (r"venkatadwariya|venkatadhvari", "Venkatadhvari"),
    (r"kumaradasa", "Kumaradasa"),
    (r"chakrakavi", "Chakrakavi"),
    (r"rudrabhatta", "Rudrabhatta"),
    (r"varahamihira", "Varahamihira"),
    (r"koutilya|koutilyana|kautilya|chankya|chanakya", "Kautilya (Chanakya)"),
    (r"yagnavalkya|yajnavalkya", "Yajnavalkya"),
    (r"patanjali|patanjala", "Patanjali"),
    (r"gowdapada|gaudapada", "Gaudapada"),
    (r"mandanamishra", "Mandana Mishra"),
    (r"sureshwaracharya|sureshwara", "Sureshwaracharya"),
    (r"shankarabhagavat|shankaracharya|shankaravedanta|shankara(?=bhagavad)|sankaracharya|shankarabhagavad|"
     r"shatashlokee|upadeshasaahasri|upadeshasahasri|vivekachudamani|bhajagovindam|annapoornashtaka|"
     r"dakshinamurthy", "Adi Shankaracharya"),
    (r"ramanujacharya|bhagavdramanujara|sriramanuja|ramanujacharyaru|sriramanujacharya", "Ramanujacharya"),
    (r"madhwa|madhva", "Madhvacharya"),
    (r"vidyaranya|vidhyaranya", "Vidyaranya"),
    (r"sacchidanandendra|sachhidanandendra|sachidanandendra|satchidanandendra", "Sri Sacchidanandendra Saraswati"),
    (r"ramakrishna|ramakrishnara|ramakrishnaru", "Sri Ramakrishna Paramahamsa"),
    (r"vivekananda|vivekanada|vivekanadara|nivedita", "Swami Vivekananda"),
    (r"ramana(?!nuja|tha)|ramanara", "Ramana Maharshi"),
    (r"ramateerth|ramatirth", "Swami Ramatirtha"),
    (r"samarthaeven|samarthramadas|samarthaaramadas|ramadasara|samartharamadas", "Samartha Ramadas"),
    (r"sridharaswami|sridharaswamigala|sreedhara", "Sridhara Swami"),
    (r"buddha|buddhana", "Gautama Buddha"),
    (r"thyagaraja|tyagaraja|thyagarajara", "Thyagaraja"),
    (r"shyamashastry", "Shyama Shastri"),
    (r"sadashivabrahmendra|sadasivabrahmendra", "Sadashiva Brahmendra"),
    (r"annamacharya", "Annamacharya"),
    (r"narayanatheertha", "Narayana Tirtha"),
    (r"vraghavan|v\.raghavan|vraghavan", "Dr. V. Raghavan"),
    (r"hiriyanna", "M. Hiriyanna"),
    (r"srikantas?astri|srikanthasastri|ssrikantha", "S. Srikantha Sastri"),
    (r"rcmaj|majumdar|majumadar", "R. C. Majumdar"),
    (r"jadunathsarkar", "Jadunath Sarkar"),
    (r"sitaramgoel|sitaramgoyal", "Sita Ram Goel"),
    (r"savarkar|savarker", "V. D. Savarkar"),
    (r"netaji|subhashchandrabose|subhaschandra", "Subhas Chandra Bose"),
    (r"gandhi|gandhiji", "Mahatma Gandhi"),
    (r"ambedkar", "Dr. B. R. Ambedkar"),
    (r"tilak", "Bal Gangadhar Tilak"),
    (r"bhagath|bhagat|bhagatsingh", "Bhagat Singh"),
    (r"tagore|thakura", "Rabindranath Tagore"),
    (r"vishweshwaraiah|visvesvaraya|vishveswaraiah|vishveshwaraiah|visveswaraya|vishweswaraiah", "Sir M. Visvesvaraya"),
    (r"nanip?halkiwala|naniphalkiwala|phalkiwala|palkhivala", "Nani Palkhivala"),
    (r"hrkhanna|justicehrkhanna", "Justice H. R. Khanna"),
    (r"mcchawgla|chawgla|chagla", "Justice M. C. Chagla"),
    (r"ramanathagoyenka|ramanathgoenka", "Ramnath Goenka"),
    (r"shakespear|shakespeare|hamlet|macbeth", "William Shakespeare"),
    (r"mobydick|hermanmelville|melville", "Herman Melville"),
    (r"anandakoomaraswamy|anandakumaraswamy", "Ananda Coomaraswamy"),
    (r"narada", "Narada"),
    (r"vyasa|vedavyasa", "Veda Vyasa"),
    (r"valmiki|aadikavi", "Valmiki"),
    (r"ashtaavakra|astaavakra|ashtavakra|astavakra", "Ashtavakra"),
    (r"sriharshana", "Sriharsha"),
    (r"swamijapanand|japananda|japasiddhananda", "Swami Japananda"),
    (r"sangolli|sangollirayanna", "Sangolli Rayanna"),
    (r"krishnarajawodeyar|nalvadi", "Nalvadi Krishnaraja Wodeyar"),
    (r"vasudevaphad", "Vasudeva Balwant Phadke"),
    (r"chittaranjan", "Chittaranjan Das"),
    (r"tejabahaddur|tegbahadur|tegh", "Guru Tegh Bahadur"),
    (r"srsrao|sranupadhye|ranupadhye", "S. R. Rao"),
    (r"ranganathasharma|ranganatha?sharma|nranganatha", "N. Ranganatha Sharma"),
    (r"tvvenkatachala|venkatachalashastry", "T. V. Venkatachala Shastry"),
    (r"hvnagaraj", "H. V. Nagaraja Rao"),
    (r"sksramachandra|skramachandra", "S. K. Ramachandra Rao"),
    (r"nakasturi", "Na. Kasturi"),
    (r"prahladacharitre", "Prahlada"),
    (r"chutukubrahma|dinakaradesai", "Dinakara Desai (Chutuka Brahma)"),
    (r"tsvenkannaiah", "T. S. Venkannaiah"),
    (r"mvseetharamaiah", "M. V. Seetharamaiah"),
    (r"lssheshagiri", "L. S. Sheshagiri Rao"),
    (r"sheshanavaratna|sheshanavaratna", "Shesha Navaratna"),
    (r"bpradhakrishna|bpradhakrishna|radhakrishna.*bhuvijnani", "B. P. Radhakrishna"),
    (r"sanjadevana|shanjadevana|sharngadeva", "Sharngadeva"),
    (r"sriayyannadikshita|ayyannadikshita", "Appayya Dikshita"),
    (r"vidwamsa|vraghavanavara", "Dr. V. Raghavan"),
    (r"gururajakarajagi", "Gururaja Karajagi"),
    (r"basavappashastri", "Basavappa Shastri"),
    (r"kalidasana", "Kalidasa"),
]

# --------------------------------------------------------------------------------------
# Series / topic rules.  ORDER MATTERS: first match wins.
# --------------------------------------------------------------------------------------
RULES = [
    # ============ Performance (before generic rules: titles of talamaddale prasangas) ============
    R(r"talamaddale|talamaddala|ekavyakti|yakshagana|ahalyoddarana|karnabedhana|ravanavadhe|"
      r"akshyapatra|gandivanindane|koushikacharitre|sudarshanagrahana|panchavati|sharasetubandha|ashukale", C_PER, "Yakshagana & Talamaddale"),
    R(r"bombeyata", C_PER, "Puppetry & Folk Theatre"),
    R(r"natyashastra|dr?vraghavan.*(sangita|nritya)|bharatamuni", C_PER, "Natya Shastra & Theory",
      "Natya Shastra", ("Bharata Muni",), ("Natya Shastra",)),
    R(r"bharatanr[iu]tya|bharatanruthya|nrutya|nritya|krishnanubhooti|naatya|natakarangapraveshi", C_PER, "Bharatanatyam & Dance"),
    R(r"worldtheatreday|yegdagallaeite|play", C_PER, "Theatre & Plays"),
    R(r"avadhana|avadhanas|avadhanashr|rasaaraadhanam", C_AVA, "Ashtavadhana & Shatavadhana"),

    # ============ Music ============
    R(r"jugalbandi", C_MUS, "Instrumental, Jugalbandi & Other Concerts"),
    R(r"karn[a-z]*takashastriya|karn[a-z]*takalaghu|karanatakashastriya|karn[a-z]*sastriya", C_MUS, "Karnatak Classical"),
    R(r"hindustani|hindusthani|hindustanilaghu|hindustaniklassical|hindustanishastriya|shstriyasangeeta", C_MUS, "Hindustani Classical"),
    R(r"carnaticclassical", C_MUS, "Karnatak Classical"),
    R(r"talavadya", C_MUS, "Instrumental, Jugalbandi & Other Concerts"),
    R(r"bhavageet|bhaktigeet|deshabhaktigeet|desabhaktigeet|rangageet|^sugama|dasavani|geetegalagayana|"
      r"gaanachitra|^bhajans?$|omnamahshivaya|sangeetaroopaka|geetegalagayanamattuvyakhyana|horatada", C_MUS, "Light & Devotional Music"),
    R(r"raganuraga|ragadarshana", C_MUS, "Raga Appreciation"),
    R(r"thyagaraja|tyagaraja|thyagarajara|shyamashastry|vaggeyakara|sangeetaratnakara|shanjadevana|sangeet|sangita", C_MUS, "Music Personalities & Theory"),

    # ============ Epics & Puranas: Kannada retellings & specific works first ============
    R(r"kuvempu\w*ramayana|sriramayanadarshanam|ramayanadarshanam|kuvemu\w*ramayana", C_KAN, "Modern Kannada Poetry",
      "Sri Ramayana Darshanam", ("Kuvempu",), ("Ramayana",)),
    R(r"torave|naraharikavi", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Torave Ramayana",
      ("Naraharikavi (Kumara Valmiki)",), ("Ramayana",)),
    R(r"champuramayana", C_SAN, "Kavya, Champu & Prose", "Bhoja's Champu Ramayana", ("Bhoja",), ("Ramayana",)),
    R(r"moukikaramayana", C_KAN, "Kannada Language & Literature (general)", "Oral Ramayana traditions", (), ("Ramayana",)),
    R(r"holahugalu", C_KAN, "Essays & Thought", "Holahugalu (Ramayana, Mahabharata)", ("D. V. Gundappa (DVG)",), ("Ramayana", "Mahabharata")),
    R(r"vraghavan.*ramayana|dr?vraghavan.*ramayana", C_EPIC, "Ramayana", "Ramayana (Dr. V. Raghavan)", ("Dr. V. Raghavan",), ("Ramayana",)),
    R(r"kumaravyasa", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Kumaravyasa Bharata",
      ("Kumaravyasa",), ("Mahabharata",)),
    R(r"jaimini", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Jaimini Bharata", ("Lakshmisha (Jaimini Bharata)",), ("Mahabharata",)),
    R(r"pampabharata|vikramarjuna", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Pampa Bharata",
      ("Adikavi Pampa",), ("Mahabharata",)),
    R(r"mastiyavarakavitraya|kavitrayadarshana", C_KAN, "Essays & Thought", "Kavitraya Darshana (Valmiki, Vyasa, Kalidasa)",
      ("Masti Venkatesha Iyengar", "Valmiki", "Veda Vyasa", "Kalidasa"), ()),
    R(r"rannana|ranna", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Gadayuddha (Sahasabheema Vijaya)", ("Ranna",), ("Mahabharata",)),
    R(r"raghavanka", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Harishchandra Kavya (Raghavanka)", ("Raghavanka",)),
    R(r"muddana", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Sri Rama Pattabhisheka (Muddana)", ("Muddana",), ("Ramayana",)),
    R(r"nagavermana|nagavarma", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Kadambari (Nagavarma)", ("Nagavarma",)),
    R(r"jannana", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Yashodhara Charite", ("Janna",)),
    R(r"hal[ae]gannada|nadugannada", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Halegannada Sahitya"),
    R(r"basavappashastrigal|damayantiswayamvara", C_KAN, "Modern Prose, Drama & Novel", "Damayanti Swayamvara", ("Basavappa Shastri",)),
    R(r"droupadiswayamvara", C_EPIC, "Mahabharata", "Draupadi Swayamvara", (), ("Mahabharata",)),

    R(r"vedavyasa|mahabharata|vidura|shantiparva|yakshaprashne", C_EPIC, "Mahabharata", "Mahabharata", ("Veda Vyasa",), ("Mahabharata",)),
    R(r"srimadbhagavata(?!d)|bhagavatasaptaha|bhagavatadarshana|srimadbhagavatadalii|bhikshugeet|puranjanopakhyana|"
      r"kannadabhagavatadinda|bhagavatadallina|saptaha|^srimadbhagavata", C_EPIC, "Bhagavata Purana", "Srimad Bhagavata",
      ("Veda Vyasa",), ("Bhagavata",)),
    R(r"durgasaptashati|devimahatmya", C_EPIC, "Puranas", "Durga Saptashati (Devi Mahatmya)", (), ("Devi",)),
    R(r"astadashapurana|puranas?$|purana", C_EPIC, "Puranas", "The Eighteen Puranas"),
    R(r"dashavatara|vamanavatara|parashuramavatara|ramayanapradurbhava|bhagavadavatara", C_EPIC, "Puranas", "Dashavatara & Avataras", (), ("Avatara",)),
    R(r"valmiki|srimadramayana|madvalmiki|sundarakanda|ayodhyakanda|aranyakanda|kishkindakanda|yuddhakanda|"
      r"balakanda|uttarakanda|ramayana|aadikavi", C_EPIC, "Ramayana", "Valmiki Ramayana", ("Valmiki",), ("Ramayana",)),
    R(r"mahabharatada|upakhyana", C_EPIC, "Mahabharata", "Mahabharata", ("Veda Vyasa",), ("Mahabharata",)),
    R(r"sitakalyana|putrakameshti", C_EPIC, "Ramayana", "Valmiki Ramayana", ("Valmiki",), ("Ramayana",)),

    # ============ Bhagavad Gita and Upanishads ============
    R(r"mankuthimma|mankutimma|mankkutimma|mankutimana", C_KAN, "Modern Kannada Poetry", "Mankutimmana Kagga", ("D. V. Gundappa (DVG)",), ()),
    R(r"bhagavad\w*geet|bhagavad\w*git|bhagavdageet|srimadbhagavadgeet|geetashastropadesha|geeteya|"
      r"bhagavadgeeta|lostversesofthebhagavadgita|gitaasara|bhagavadgite", C_VED, "Bhagavad Gita", "Bhagavad Gita", ("Veda Vyasa",), ("Bhagavad Gita",)),
    R(r"ishavasy|isavasy|ishavsy", C_VED, "Upanishads", "Ishavasya Upanishad", (), ("Upanishads",)),
    R(r"katopanish|kathopanish", C_VED, "Upanishads", "Katha Upanishad", (), ("Upanishads",)),
    R(r"prashnopanish|shatprashnopanish", C_VED, "Upanishads", "Prashna Upanishad", (), ("Upanishads",)),
    R(r"mundakopanish", C_VED, "Upanishads", "Mundaka Upanishad", (), ("Upanishads",)),
    R(r"manduk[yu]o?|mandukyakarika|karikasahitamandukya", C_VED, "Upanishads", "Mandukya Upanishad & Karika", ("Gaudapada",), ("Upanishads",)),
    R(r"itereyopanish|aitareya", C_VED, "Upanishads", "Aitareya Upanishad", (), ("Upanishads",)),
    R(r"chandogyopanish|chandogya", C_VED, "Upanishads", "Chandogya Upanishad", (), ("Upanishads",)),
    R(r"brihadaranyak|bruhadaranyak|brihadaranyk|brihadaranykopanish", C_VED, "Upanishads", "Brihadaranyaka Upanishad", (), ("Upanishads",)),
    R(r"shwetashwatar|shvetashvatar", C_VED, "Upanishads", "Shvetashvatara Upanishad", (), ("Upanishads",)),
    R(r"mahanarayanopanish", C_VED, "Upanishads", "Mahanarayana Upanishad", (), ("Upanishads",)),
    R(r"mandalabrahman", C_VED, "Upanishads", "Mandala Brahmana Upanishad", (), ("Upanishads",)),
    R(r"kelavuapo+rvaupanish|upanishat|upanishad|upanishatt", C_VED, "Upanishads", "Upanishads (miscellaneous)", (), ("Upanishads",)),
    R(r"vivekachudamani", C_VED, "Advaita Vedanta", "Vivekachudamani", ("Adi Shankaracharya",), ("Advaita",)),
    R(r"shankara.*(shatashlok|upadesha|sarvasammata)|shatashlokee|upadeshasaahasri|upadeshasahasri", C_VED, "Advaita Vedanta",
      "Works of Adi Shankaracharya", ("Adi Shankaracharya",), ("Advaita",)),
    R(r"yogavasist|yogavsist|yaogavasista|yogavasishtha", C_VED, "Yoga & Practice", "Yoga Vasishtha", (), ("Yoga", "Advaita")),
    R(r"patanjala|yogasutra|yogavidyege", C_VED, "Yoga & Practice", "Patanjala Yoga Sutras", ("Patanjali",), ("Yoga",)),
    R(r"yogavidye|ayengaryoga|iyengaryoga|adhunikabharatayoga|samajikabadalavane.*yoga", C_VED, "Yoga & Practice", None, (), ("Yoga",)),
    R(r"ashtaavakra|astaavakra|ashtavakra|astavakra", C_VED, "Advaita Vedanta", "Ashtavakra Gita", ("Ashtavakra",), ("Advaita",)),
    R(r"avadhutageet|avadutageet|avadhutagit|avadhuta", C_VED, "Advaita Vedanta", "Avadhuta Gita", (), ("Advaita",)),
    R(r"uddavageet|uddhavageet", C_VED, "Bhakti & Gita Traditions", "Uddhava Gita", (), ("Bhagavata", "Bhakti")),
    R(r"kapilageet|kapilopadesha", C_VED, "Bhakti & Gita Traditions", "Kapila Gita", (), ("Bhagavata",)),
    R(r"pingalageet", C_VED, "Bhakti & Gita Traditions", "Pingala Gita", (), ("Bhagavata",)),
    R(r"shrutigeet", C_VED, "Bhakti & Gita Traditions", "Shruti Gita", (), ("Bhagavata",)),
    R(r"narada.*bhakti|naradabhakti", C_VED, "Bhakti & Gita Traditions", "Narada Bhakti Sutra", ("Narada",), ("Bhakti",)),
    R(r"navavidhabhakti|alwarara|bhaktimarga", C_VED, "Bhakti & Gita Traditions", None, (), ("Bhakti",)),
    R(r"panchakosha", C_VED, "Advaita Vedanta", "Panchakosha Viveka", ("Vidyaranya",), ("Advaita",)),
    R(r"drigdrushya|drigdrishya|drikdrishya", C_VED, "Advaita Vedanta", "Drigdrishya Viveka", ("Vidyaranya",), ("Advaita",)),
    R(r"anubhootiprakasha|jeevanmuktiviveka|vidyaranyaranu|vidyaranyara", C_VED, "Advaita Vedanta", "Works of Vidyaranya", ("Vidyaranya",), ("Advaita",)),
    R(r"vidhyaranyarannu", C_KAN, "Essays & Thought", "Vidyaranya (DVG's research essays)", ("Vidyaranya", "D. V. Gundappa (DVG)")),
    R(r"vedantasara|shankaravedantasara|parishuddhavedantasara", C_VED, "Advaita Vedanta", "Vedanta Sara", (), ("Advaita",)),
    R(r"naishkarmya", C_VED, "Advaita Vedanta", "Naishkarmyasiddhi", ("Sureshwaracharya",), ("Advaita",)),
    R(r"brahmasiddhi", C_VED, "Advaita Vedanta", "Brahmasiddhi", ("Mandana Mishra",), ("Advaita",)),
    R(r"gowdapadahrudaya|gaudapada", C_VED, "Advaita Vedanta", "Gaudapada Hridaya", ("Gaudapada", "Sri Sacchidanandendra Saraswati"), ("Advaita",)),
    R(r"avasthatrayachandrike|vedantavicharadaithihasa|vedantavangmaya", C_VED, "Advaita Vedanta", None,
      ("Sri Sacchidanandendra Saraswati",), ("Advaita",)),
    R(r"vyasatatparya", C_VED, "Advaita Vedanta", "Vyasatatparya Nirnaya", ("Appayya Dikshita",), ("Advaita",)),
    R(r"advaita", C_VED, "Advaita Vedanta", None, (), ("Advaita",)),
    R(r"vedanta|jeevanta|vedant", C_VED, "Advaita Vedanta", None, (), ("Vedanta",)),
    R(r"shaddarshana|bharatiyadarshana|bharatiyadarshanakke|darshana", C_VED, "Indian Philosophy (Darshana)", None, (), ()),
    R(r"karmasiddhanta|moulyagalu,?yoga|manaviyamoulyagalu|anandamaya", C_CUL, "Values & Life", None, (), ()),
    R(r"vedmantra|vedasukta|vedasuktagalu|purushasukta|vedamantra", C_VED, "Vedic Literature", None, (), ("Veda",)),
    R(r"buddhamattujen|bhagavanbuddhana", C_VED, "Indian Philosophy (Darshana)", None, ("Gautama Buddha",), ("Buddhism",)),
    R(r"srikrishna(?!leela)|srikrishnana|srikrishnaleela|krishnamrita|gangamrita|devaruavara|devaru|devudu|"
      r"vasudevamananam|vadirajarukanda|bhagavadgeet", C_VED, "Bhakti & Gita Traditions", None, (), ("Krishna",)),

    # ============ Stotra & devotion ============
    R(r"lalitha|lalita|lalitaa|lalithaa|srilalit", C_STO, "Lalita Sahasranama & Devi", "Lalita Sahasranama", (), ("Devi",)),
    R(r"soundaryalahari|saundaryalahari|soundaryalahariyalli", C_STO, "Stotra Kavya", "Soundarya Lahari", ("Adi Shankaracharya",), ("Devi",)),
    R(r"shivanandalahari", C_STO, "Stotra Kavya", "Shivananda Lahari", ("Adi Shankaracharya",), ("Shiva",)),
    R(r"hanumanchalisa|hanumannataka", C_STO, "Stotra Kavya", "Hanuman Chalisa"),
    R(r"adityahrudaya|tiruppavai|narayaneeyam|madhurashtaka|gangalahari|mookapanchashati|devistuti|dakshinamurthy|"
      r"shivaparadha|bhajagovindam|annapoornashtaka|krishnakarnamruta|bhavanistotra|stotra|stotrakavya|sthotra", C_STO, "Stotra Kavya"),
    R(r"homa|kunkumarchane|shodashasamskara|yajna|yajnarakshana|ganapathi", C_CUL, "Ritual & Samskara", None, (), ()),

    # ============ Sanskrit literature ============
    R(r"samskrutapancha|panchamahakavya|naishadiya|naishadeeya|nyshadeeya|kiratarjuniya|shishupalavadha", C_SAN, "Mahakavya", "Samskruta Panchamahakavya", (), ()),
    R(r"raghuvamsa|raghuvamsha", C_SAN, "Mahakavya", "Raghuvamsha", ("Kalidasa",), ()),
    R(r"kumarasambhava", C_SAN, "Mahakavya", "Kumarasambhava", ("Kalidasa",), ()),
    R(r"meghaduta|megaduta", C_SAN, "Khandakavya & Sandesha Kavya", "Meghaduta", ("Kalidasa",), ()),
    R(r"abhijnanashakuntala|shakuntala|abhijnana", C_SAN, "Drama (Nataka)", "Abhijnana Shakuntala", ("Kalidasa",), ()),
    R(r"malavikagnimitra", C_SAN, "Drama (Nataka)", "Malavikagnimitra", ("Kalidasa",), ()),
    R(r"vikramorvashiya|vikramorvarshiya", C_SAN, "Drama (Nataka)", "Vikramorvashiya", ("Kalidasa",), ()),
    R(r"kalidasana|kalidasa", C_SAN, "Mahakavya", "Kalidasa's works", ("Kalidasa",), ()),
    R(r"swapnavasavadatta|uttararamacharita|bhavabhuti", C_SAN, "Drama (Nataka)", "Swapnavasavadatta & Uttararamacharita", ("Bhasa", "Bhavabhuti"), ()),
    R(r"bhasanataka|bhasanatakachakra|madhyamavyayoga|bhasa", C_SAN, "Drama (Nataka)", "Bhasa Nataka Chakra", ("Bhasa",), ()),
    R(r"mr[iu]c?h+akatika", C_SAN, "Drama (Nataka)", "Mrichchhakatika", ("Shudraka",), ()),
    R(r"mudrarakshasa", C_SAN, "Drama (Nataka)", "Mudrarakshasa", ("Vishakhadatta",), ()),
    R(r"sriharshana|naishadha", C_SAN, "Drama (Nataka)", "Plays of Sriharsha", ("Sriharsha",), ()),
    R(r"kelavusamskrutaapoorvanataka|samskrutanataka|apoorvanatakagalu|nataka", C_SAN, "Drama (Nataka)", None, (), ()),
    R(r"kadambari", C_SAN, "Kavya, Champu & Prose", "Kadambari", ("Banabhatta",), ()),
    R(r"janakiparinaya", C_SAN, "Kavya, Champu & Prose", "Janakiparinaya", ("Chakrakavi",), ("Ramayana",)),
    R(r"janakiharana", C_SAN, "Mahakavya", "Janakiharana", ("Kumaradasa",), ("Ramayana",)),
    R(r"venkatadwariya|vishwagunadarsha", C_SAN, "Kavya, Champu & Prose", "Vishvagunadarsha Champu", ("Venkatadhvari",)),
    R(r"neelakantadeekshita|neelakantavijaya", C_SAN, "Kavya, Champu & Prose", "Neelakantha Vijaya Champu", ("Neelakantha Dikshita",)),
    R(r"bhojaprabandha", C_SAN, "Kavya, Champu & Prose", "Bhoja Prabandha", ("Bhoja",)),
    R(r"gathasaptashati|bihariSattasai|bihari", C_SAN, "Muktaka & Subhashita", "Gatha Saptashati / Satsai"),
    R(r"amaruka|sundarapandyana|neetidwishashtika", C_SAN, "Muktaka & Subhashita", "Amaruka Shataka", ("Amaruka",)),
    R(r"shatakatraya|neetishataka|vyragyashataka|vairagyashataka|batruhari|bhatruhari|bartruhari", C_SAN, "Muktaka & Subhashita", "Shatakatraya", ("Bhartrihari",)),
    R(r"sumatishataka", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Sumati Shataka"),
    R(r"subhashita", C_SAN, "Muktaka & Subhashita", "Subhashitas"),
    R(r"kshemendra", C_SAN, "Kavya, Champu & Prose", "Works of Kshemendra", ("Kshemendra",)),
    R(r"panchatantra|kathahandara|kathavachana", C_SAN, "Katha & Story Literature", "Panchatantra & Katha"),
    R(r"samskrutakavigala|samskrutasahitya|samskrutabashe|samskrutashasana|samskrutadalli|samskrutakavya|samskrutakavita|"
      r"ranganathasharma.*samskruta|samakaleena|ganakayantra|samskruta", C_SAN, "Sanskrit Literature (general)"),
    R(r"vyakhyatrushiromani|mallinaatha", C_SAN, "Commentators & Scholars", None, ("Mallinatha",)),
    R(r"mahavaiyakarana|nageshabhatta", C_POE, "Grammar (Vyakarana)", "Nageshabhatta's works", ("Nageshabhatta",)),
    R(r"patanjalamahabhashya|mahabhashya|vakyapadiya", C_POE, "Grammar (Vyakarana)", "Vakyapadiya / Mahabhashya", ("Bhartrihari", "Patanjali")),

    # ============ Poetics, grammar, shastra ============
    R(r"dhwanyaloka|anandavardhana", C_POE, "Alankara Shastra (Poetics)", "Dhvanyaloka", ("Anandavardhana",)),
    R(r"kavyameemase|kavyameemse|kavyameemamsa|rajashekhara|rajashekarana|alankarashastra|kavyashastra|"
      r"vachanagalallikayameemase|rasagangadhara|panditaraja", C_POE, "Alankara Shastra (Poetics)", None, ()),
    R(r"abhinavagupta", C_POE, "Alankara Shastra (Poetics)", None, ("Abhinavagupta",)),
    R(r"jyothishastra|jyotishastra|panchangada|varahamihira|bruhatsamhita|brihatsamhita", C_POE, "Jyotisha & Vastu", None, ()),
    R(r"vaastushastra|vastushastra|vaastu", C_POE, "Jyotisha & Vastu"),
    R(r"chandomitra|chandas", C_POE, "Prosody (Chandas)"),
    R(r"nyayagalu", C_POE, "Proverbs & Maxims (Nyaya)"),
    R(r"durghata", C_POE, "Grammar (Vyakarana)", "Durghata Vritti"),
    R(r"koutilyanu|koutilyana|arthashastra|koutilya|chankya|chanakya|rajadharma", C_POL, "Statecraft (Arthashastra)", "Arthashastra", ("Kautilya (Chanakya)",), ()),
    R(r"yagnavalkyasmriti|yagnavalkya|manusmriti|smriti", C_CUL, "Dharmashastra & Smriti", None, (), ()),

    # ============ Kannada literature ============
    R(r"dvg|gundappa|jnapaka|jeevanadharmayoga|marulamuni|antahpura|antapura|geetashankula|umarana|ketakivana|"
      r"sahityashakti|baligondu|bharatabhoo|krishnaparikshanam|shrungaramangalam|patragala|dr?vg", C_KAN, "D. V. Gundappa (DVG)", None, ("D. V. Gundappa (DVG)",)),
    R(r"kuvempu|kuvemu", C_KAN, "Modern Kannada Poetry", None, ("Kuvempu",)),
    R(r"bendre", C_KAN, "Modern Kannada Poetry", None, ("D. R. Bendre",)),
    R(r"k\.?s\.?narasimha|ksnavara|ksnkavya|ksnsandhya|ksnondu|^ksn", C_KAN, "Modern Kannada Poetry", None, ("K. S. Narasimhaswamy",)),
    R(r"gopalakrishnaadiga", C_KAN, "Modern Kannada Poetry", None, ("Gopalakrishna Adiga",)),
    R(r"kannadakavite|navodaya|navya|adhunikakannada|aadhunika|hosagannada|kannadakrishnamurtada|kannadadasanettu|sanettu|"
      r"kailasam|tavrekere|polikitti", C_KAN, "Modern Kannada Poetry"),
    R(r"masti", C_KAN, "Modern Prose, Drama & Novel", None, ("Masti Venkatesha Iyengar",)),
    R(r"bhyrappa", C_KAN, "Modern Prose, Drama & Novel", None, ("S. L. Bhyrappa",)),
    R(r"putina|pu\.?ti\.?na|gokulanirgamana", C_KAN, "Modern Prose, Drama & Novel", None, ("Pu. Ti. Narasimhachar",)),
    R(r"sediyapu", C_KAN, "Modern Prose, Drama & Novel", None, ("Sediyapu Krishna Bhat",)),
    R(r"karant|shivaramakarant", C_KAN, "Modern Prose, Drama & Novel", None, ("K. Shivarama Karanth",)),
    R(r"govindapai|rashtrakavigovinda", C_KAN, "Modern Kannada Poetry", None, ("Govinda Pai",)),
    R(r"vachana|akkamahadevi|allamaprabhu|basavanna|chennabasavanna|nijagunara|siddharamara|sharanara|sharana|"
      r"halavaruvachana", C_KAN, "Vachana & Sharana Sahitya"),
    R(r"shishunala|tatvapada", C_KAN, "Vachana & Sharana Sahitya", None, ("Shishunala Sharif",)),
    R(r"purandaradasa|kanakadasa|kanakajanaki|dasasahit|haridasasahit|vadiraja|haridasara|dasavani|haridasa(?!ra)", C_KAN, "Dasa Sahitya"),
    R(r"\bv ?si\b", C_KAN, "Modern Kannada Poetry", None, ("V. Sitaramaiah (V. Si.)",), mode="w"),
    R(r"haasya|hasya|haasyasahitya|hasyotsava", C_KAN, "Humour (Haasya) Literature"),
    R(r"kannadanavodaya|ranarasimhacharya|ra\.narasimhacharya|narasimhacharya", C_KAN, "Kannada Language & Literature (general)", None, ("R. Narasimhacharya",)),
    R(r"shasanapadya", C_KAN, "Kannada Language & Literature (general)", None, ("R. Narasimhacharya",)),
    R(r"chavasudevaiah|cha\.?vasudevaiah", C_KAN, "Kannada Language & Literature (general)", None, ("Cha. Vasudevaiah",)),
    R(r"belagerekrishna|chennappa", C_KAN, "Modern Prose, Drama & Novel"),
    R(r"pustaka(?!samsk)|krutiparichaya|krutilokarpane|kritiparichaya", C_EVT, "Book Launches, Seminars & Felicitations"),
    R(r"kannada|kannadada", C_KAN, "Kannada Language & Literature (general)"),
    R(r"telugusahitya|kannadatelugu", C_WOR, "Telugu Literature", "Telugu Sahitya Vihara"),
    R(r"annamacharya", C_KAN, "Dasa Sahitya", None, ("Annamacharya",)),

    # ============ Saints, teachers, personalities ============
    R(r"ramakrishna|bhavasagara|divyabhava|ramakrishnara|sarala.*vedanta", C_SAI, "Sri Ramakrishna & Sri Sarada Devi", None, ("Sri Ramakrishna Paramahamsa",)),
    R(r"vivekanand|vivekanad|nivedita|yugalirmapaka|yuganirmapaka|rashtrapunarutthana", C_SAI, "Swami Vivekananda", None, ("Swami Vivekananda",)),
    R(r"ramana(?!tha|nuja)|saddarshana", C_SAI, "Ramana Maharshi", None, ("Ramana Maharshi",)),
    R(r"ramateerth|ramatirth|samarthramadas|ramadasara|sridharaswami|sreedhara|varadapurada|japananda|japanandaji|ramanujacharya|"
      r"madhwara|vidyaranya|shankaracharya|rangapriya|sadguru|swami", C_SAI, "Saints & Acharyas"),
    R(r"satpurush|mahaneeya|mareyalagada|santaparampare|mahatmara|mahatmaru|badukuvahaadi|badukuvahadi", C_SAI, "Lives of Saints & Great Souls"),
    R(r"bhagavanbuddha|buddha", C_SAI, "Saints & Acharyas", None, ("Gautama Buddha",)),
    R(r"visvesvaraya|vishveswaraiah|vishweshwaraiah|vishveshwaraiah|nadapragatiya|mysoorinadivanaru|vishweswaraiah", C_PEO, "Statesmen & Builders", None, ("Sir M. Visvesvaraya",)),
    R(r"nani|phalki|justice|khanna|chawgla|goyenka|goenka|ramanatha", C_PEO, "Jurists & Public Figures"),
    R(r"sheshanavaratna|sheshagiri|prof|srinivasamurthy|jeevanamattusadhane|jeevanamattusadhana|baduku|badukumattubaraha|"
      r"jeevanamatttusadhane|shraddhanjali|smarane|punyasmarane|janmashatabda|janmavarshacharane|janmashatabdi", C_PEO, "Life & Legacy of Scholars"),

    # ============ History, freedom movement, culture ============
    R(r"swatantr|swatanrottra|savarker|savarkar|netaji|subhash|subhas|bhagath|bhagat|jaliyanvalabag|vangavibhajane|"
      r"chittaranjan|gandhi|ambedkar|tilak|guru?tej|tegh|sangolli|sangramadalli|vasudevaphadake|vasudevaphad|"
      r"horatada|hindresistance|hindswaraj|ramarajya|karmodadanchina", C_HIS, "Freedom Movement & Modern India"),
    R(r"vijayanagara|jadunath|majumdar|majumadar|itihasa|itihasada|historic|history|kshatraparampare|swarnayuga|"
      r"hampiya|kashmira|bengaluru|krishnarajawodeyar|nalvadi|aitihasika|saletore|rao&a\.?n\.?upadhye|srrao|itihas", C_HIS, "History of India & Karnataka"),
    R(r"bharatiyasamskriti|bharatiyasamskruti|foundationsofindianculture|samskruti|samskriti|culture|devalaya|devalayasamskruti|"
      r"theertha|kshetra|habba|haridinagalu|dharma|hindudharma|devaruvdharma|sanatanadharma|yajnadana|duraprachya", C_CUL, "Indian Culture & Dharma"),
    R(r"moulya|values|jeevanamoulya|manavasambandha|santosha|santosavagiru|jeevanakale|jeevanada|jeevanonnati", C_CUL, "Values & Life"),

    # ============ Polity, economy, law ============
    R(r"unionbud|budget|budjet", C_POL, "Economy & Finance"),
    R(r"samvidhana|constitution|samvidhanika|judiciary|nyayanga|kanoon|lokapala|ekaroopa|panchayat|maranashasana|"
      r"bhoomalikatva|dakhale|religionandlaw|lawin|reservation|bureau|videshanganeeti|foreignpolicy|vidyamanavis", C_POL, "Law, Judiciary & Governance"),
    R(r"bank|banking|tax|arthika|khajane|economy|economic|financial|consumer|budget|energyposition|russia|ukraine|jagatika|jagatikasankramika", C_POL, "Economy & Finance"),
    R(r"ethical|integrity|publicservice|publiclife|sarvajanika", C_POL, "Public Life & Ethics"),
    R(r"patrika|patrikodyama|patrikaranga|vruttapatrike", C_POL, "Society, Education & Ideas"),

    # ============ Science, health, wellbeing ============
    R(r"jeevanashaili|jeevanashyli|jeevanashili|jeevanasaili|arogya|aroghya|swasthya|chikitse|cancer|hernia|appendix|"
      r"piles|fistula|fissure|thyroid|varicose|trauma|bojju|obesity|jaundice|gallbladder|madhumeha|hrudayaghata|"
      r"mulavyadhi|muthravisarjane|diabetic|vaidyak|aushadha|ayurved|firstaid|prathamachikitse|apaghata|paramparadharitha|"
      r"vaidya|spiritualhealing", C_SCI, "Health & Medicine"),
    R(r"vijnana|science|spacetech|tantrajnana|ganakayantra|bhautashastra|bhautasatya|einstein|krishnakaya|blackhole|"
      r"mahititantrajnana|vaidyakiyasamshodhane|energy|paschimaghatta|mannina|neerina|hasirumoola|roopadarshi|"
      r"aidutappugala|vijnanadasamajikarana|machine|networked|mindofthe", C_SCI, "Science, Environment & Technology"),
    R(r"yoga|iyengar|adhunikabharata", C_SCI, "Yoga & Wellbeing"),

    # ============ World literature ============
    R(r"shakespear|hamlet|macbeth|mobydick|melville|paschatya|paschatyasahitya|greek|westernliterature|paschima", C_WOR, "Western Literature & Comparative", None, (), ()),

    # ============ Events ============
    R(r"booklaunch|pustakalokarpane|pustakabidugade|lokarpane|bidugade|vimochana|samarambha|samaramba|abhinandana|"
      r"sammana|shraddhanjali|janmashatabda|janmavarsha|birthday|seminar|felicitation|upanyasa|prashasti|smarana|"
      r"prekshaapratishtana|prekshaa", C_EVT, "Book Launches, Seminars & Felicitations"),
    R(r"sampradayika|sangramadalli|bandookina|dooradristi", C_HIS, "Freedom Movement & Modern India"),
]


# ---- additional specific rules (added after first review pass) ----
EXTRA_FIRST = [
    R(r"abhijatakalegalu", C_CUL, "Indian Culture & Dharma"),
    R(r"^shatavadhanidrrganesh$", C_AVA, "Ashtavadhana & Shatavadhana", None, ("Shatavadhani Dr. R. Ganesh",)),
    R(r"pustakada?lokarpana|pustakalokarpana", C_EVT, "Book Launches, Seminars & Felicitations"),
    R(r"gipa|inauguration|platinumjubilee|memoriallecture|birthcentenary", C_EVT, "Book Launches, Seminars & Felicitations"),
    R(r"divyasmarane|sharadamath|amalaprana", C_SAI, "Sri Ramakrishna & Sri Sarada Devi", None, ("Sri Ramakrishna Paramahamsa",)),
    R(r"ayodhy", C_CUL, "Indian Culture & Dharma"),
    R(r"\bv ?si\b", C_KAN, "Modern Kannada Poetry", None, ("V. Sitaramaiah (V. Si.)",), mode="w"),
    R(r"rganeshavara|ganeshavaravyaktitva", C_PEO, "Life & Legacy of Scholars", None, ("Shatavadhani Dr. R. Ganesh",)),
    R(r"drkkrishnamurthy", C_PEO, "Scholars, Thinkers & Writers"),
    R(r"shankarabh?agavatpadara|shankarabagavatpadara", C_SAI, "Saints & Acharyas", "Shankara Vijaya (life of Shankara)", ("Adi Shankaracharya",)),
    R(r"nammahrudaya|ootaballavanige|rogavilla", C_SCI, "Health & Medicine"),
    R(r"anabhishikta|arasiagnikanye|koushikasatvika|vasuvara+ngi|mangalanatta|daityajigita", C_PER, "Yakshagana & Talamaddale"),
    R(r"muktimarga", C_CUL, "Indian Culture & Dharma"),
    R(r"karunaluba", C_KAN, "Modern Kannada Poetry"),
    R(r"aghanashini|nadijodane", C_SCI, "Science, Environment & Technology"),
    R(r"jayadevitayi|ligade", C_KAN, "Modern Prose, Drama & Novel", None, ("Jayadevi Tayi Ligade",)),
    R(r"madhusudanasaraswati", C_VED, "Bhakti & Gita Traditions", "Bhagavadbhaktirasayana", ("Madhusudana Saraswati",), ("Bhakti",)),
    R(r"ramapattabhisheka", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Sri Rama Pattabhisheka (Muddana)", ("Muddana",), ("Ramayana",)),
    R(r"vaddaradhane", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Vaddaradhane", ("Shivakotyacharya",)),
    R(r"adalitaritinitigalu|samsadiya|rastesurakshate", C_POL, "Society, Education & Ideas"),
    R(r"saddarshana|ramanamaharshi|bhagavanramana|ramanara", C_SAI, "Ramana Maharshi", "Sad-darshana", ("Ramana Maharshi",)),
    R(r"ramakrishna(?!hegade|pejat)", C_SAI, "Sri Ramakrishna & Sri Sarada Devi", None, ("Sri Ramakrishna Paramahamsa",)),
    R(r"vachanaveda|ramakrishnavachana", C_SAI, "Sri Ramakrishna & Sri Sarada Devi", "Sri Ramakrishna Vachanaveda", ("Sri Ramakrishna Paramahamsa",)),
    R(r"einstein|bohr|blackhole|krishnakaya|bhautashastra|bhautasastra|bhautasatya", C_SCI, "Science, Environment & Technology"),
    R(r"subbulakhmi|subbulakshmi|subbalakshmi|balamuralikrishna|swarasamrajn", C_MUS, "Music Personalities & Theory"),
    R(r"devuduavara|devudunarasimha", C_KAN, "Modern Prose, Drama & Novel", None, ("Devudu Narasimha Shastri",)),
    R(r"geetagovinda", C_SAN, "Kavya, Champu & Prose", "Gita Govinda", ("Jayadeva",)),
    R(r"cauvery|waterdispute", C_POL, "Society, Education & Ideas"),
    R(r"informationtechnologyandgood|goodgovernance", C_POL, "Law, Judiciary & Governance"),
    R(r"bhavyabharata|hattuvarsha|bharatadaadhara|bharatadaadharastambha", C_POL, "Society, Education & Ideas"),
    R(r"belakinadeepagalu", C_SAI, "Lives of Saints & Great Souls", "Belakina Deepagalu", ()),
    R(r"atmarpanastuti|varadarajastava|anandasagarastava", C_STO, "Stotra Kavya", None, ("Appayya Dikshita",)),
    R(r"ramanujara|bhagavadramanuja|ramanujacharya|sriramanuja", C_SAI, "Saints & Acharyas", None, ("Ramanujacharya",)),
    R(r"madhuravijaya|gangadevi", C_SAN, "Mahakavya", "Madhuravijaya", ("Gangadevi",)),
    R(r"sadashivabrahmendra|sadasivabrahmendra|adyatmaparampare", C_SAI, "Saints & Acharyas", None, ("Sadashiva Brahmendra",)),
    R(r"heegiddarunammabapu|hindswaraj|ramarajya", C_HIS, "Freedom Movement & Modern India", None, ("Mahatma Gandhi",)),
    R(r"sudhama|rukminikalyana|srinivasakalyana|sathyakamar", C_PER, "Storytelling & Other Performance"),
    R(r"nityachara|ahalyoddhara", C_CUL, "Ritual & Samskara"),
    R(r"gagananouke|co2|neeru|neerina|parisara|environment|water|plants|animals|nature|space|physics|cosmos|climate|"
      r"soura|vidyut|energy|sasyashastra|roganirodhaka|jeevakama|aharapaddati|aaharapaddati|namma?ahara|ghanathyajya|ganakayantra|sanchari|dooravaniya|"
      r"technology|globalisation", C_SCI, "Science, Environment & Technology"),
    R(r"sitaramgoel|sitaramgoyal|talmeyindagedda|nouka.*1946|kadanakali|rashtravaadi|rashtravadi|hinduresistance|"
      r"islamicinvaders|vanishedraj|neglectedmemories|untoldhistories|kolarchinnada|ganigalu|britishprabhutva|bengalurina|"
      r"londonmattubangaloru|nagaragala", C_HIS, "History of India & Karnataka"),
    R(r"sharadadevi|saradadevi|sharadapeetada|amalapran|divyasmarane|sharadamath|sharadamatha|paramahamsapoojite", C_SAI, "Sri Ramakrishna & Sri Sarada Devi"),
    R(r"anandakoomaraswamy|anandakumaraswamy|ranganatharamachandra|chutuka|dinakaradesai|betageri|panditmadanamohana|malaviya|"
      r"acharyaprapulla|prapullachandra|krishnashastry|gopalakrishnarayara|belegerekrishna|hiriyanna|srikantasastri|srikantha|"
      r"ramachandrarao|sksramachandra", C_PEO, "Scholars, Thinkers & Writers"),
    R(r"rudrabhatta|jagannathavijaya", C_KAN, "Medieval Kannada Kavya (Halegannada–Nadugannada)", "Jagannatha Vijaya", ("Rudrabhatta",)),
    R(r"bharavatarastava|hanumadvilasa", C_STO, "Stotra Kavya"),
    R(r"gokhale|gopalkrishnagokhale", C_HIS, "Gokhale & Public Life", None, ("Gopal Krishna Gokhale",)),
    R(r"justice|court|supremecourt|judicial|judiciary|litigation|humanrights|rightstoinformation|righttoinformation|"
      r"democra|parliament|parlimen|legislature|constitution|lawinachanging|literatureandlaw|corruption|combating|"
      r"criminality|kayide|nagarika|hakku|samvidhana|kendrarajya|presidentsaddress|legalstudies|disposalofcases|"
      r"ethicaldilemmas|integrityin|rightsandduties", C_POL, "Law, Judiciary & Governance"),
    R(r"arthavyavasthe|arthika|economic|economy|taxation|tax|finance|globalisation|banking|bank|budget|businesses|"
      r"paryayaarthavyavasthe", C_POL, "Economy & Finance"),
    R(r"shikshana|education|makkala|bhashekalikeye|bhashe|mahitihakku|mahileyara|sabalikarana|samajikasamasyegalu|"
      r"indinasamajika|abhivruddhi|rashtriyate|hindusamaja|rajakarana|sarvajanika|jnanasampattina|suddimadhyama|"
      r"patrikodhyama|vaicharika|mahitimattujnana|kaggadamayajala|palliative|compassionate|loneliness|melting|"
      r"happiness|addlife|letgo|lifeandconsciousness", C_POL, "Society, Education & Ideas"),
]
RULES = EXTRA_FIRST + RULES

# Generic fallback keywords applied on playlist titles / descriptions if the stem matched nothing.
FALLBACKS = [
    (r"sangeet|sangita|gayana|carnatic|hindustani|violin|veena|vocal|concert", C_MUS, "Instrumental, Jugalbandi & Other Concerts"),
    (r"ramayana", C_EPIC, "Ramayana"),
    (r"mahabharata", C_EPIC, "Mahabharata"),
    (r"upanishat|upanishad|vedanta|geeta|gita", C_VED, "Vedanta (general)"),
    (r"kavya|kavi|kannada|sahitya", C_KAN, "Kannada Language & Literature (general)"),
    (r"samskruta|sanskrit", C_SAN, "Sanskrit Literature (general)"),
    (r"book|pustaka|launch|lokarpane", C_EVT, "Book Launches, Seminars & Felicitations"),
]
